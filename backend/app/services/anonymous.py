from __future__ import annotations

from datetime import timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.exceptions import AppError, ForbiddenError, NotFoundError, RateLimitError
from app.core.redis import rate_limit
from app.core.security import hash_token, new_token, utcnow
from app.models.enums import (
    AnonymousSessionStatus,
    ConnectionRequestStatus,
    NotificationType,
    RevealStatus,
)
from app.models.identity import User
from app.models.social import (
    AnonymousLink,
    AnonymousMessage,
    AnonymousSession,
    IdentityRevealRequest,
)
from app.services.common import notify
from app.services.connections import send_request
from app.services.identity import user_age
from app.services.media import signed_url
from app.models.social import ProfileMedia
from app.services.realtime import publish_event


def public_link(raw_token: str) -> str:
    return f"{get_settings().public_base_url.rstrip('/')}/a/{raw_token}"


def build_anonymous_link(user_id: str, raw: str | None = None) -> tuple[AnonymousLink, str]:
    token = raw or new_token()
    return (
        AnonymousLink(
            user_id=user_id,
            public_token=token,
            token_hash=hash_token(token),
            is_active=True,
        ),
        token,
    )


async def current_link(db: AsyncSession, user: User) -> AnonymousLink:
    link, _ = await get_or_create_link(db, user)
    return link


async def get_or_create_link(db: AsyncSession, user: User) -> tuple[AnonymousLink, str]:
    result = await db.execute(
        select(AnonymousLink)
        .where(AnonymousLink.user_id == user.id, AnonymousLink.is_active.is_(True))
        .order_by(AnonymousLink.created_at.asc())
    )
    links = list(result.scalars())
    link = links[0] if links else None
    for extra in links[1:]:
        extra.is_active = False
    if link and link.public_token:
        if links[1:]:
            await db.commit()
        return link, link.public_token
    raw = new_token()
    if link:
        link.public_token = raw
        link.token_hash = hash_token(raw)
        await db.commit()
        await db.refresh(link)
        return link, raw
    link, raw = build_anonymous_link(user.id, raw)
    db.add(link)
    await db.commit()
    await db.refresh(link)
    return link, raw


async def issue_link_token_if_needed(db: AsyncSession, user: User) -> str:
    _, raw = await get_or_create_link(db, user)
    return raw


async def resolve_public_link(db: AsyncSession, raw_token: str) -> dict:
    result = await db.execute(
        select(AnonymousLink).where(
            AnonymousLink.is_active.is_(True),
            or_(AnonymousLink.public_token == raw_token, AnonymousLink.token_hash == hash_token(raw_token)),
        )
    )
    link = result.scalar_one_or_none()
    if not link:
        raise NotFoundError("This anonymous link is not available")
    user = await db.execute(
        select(User)
        .options(selectinload(User.settings))
        .where(User.id == link.user_id, User.deleted_at.is_(None))
    )
    recipient = user.scalar_one_or_none()
    settings = recipient.settings if recipient else None
    if not recipient or not settings or not settings.anonymous_enabled:
        raise NotFoundError("Anonymous inbox is disabled")
    photo = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == recipient.id).order_by(ProfileMedia.is_primary.desc())
    )
    avatar = photo.scalars().first()
    return {
        "recipient_name": recipient.public_name,
        "headline": recipient.headline,
        "intro_message": link.intro_message
        or f"Send {recipient.public_name or 'this person'} an anonymous message.",
        "photo_url": signed_url(avatar.thumb_key) if avatar else None,
    }


async def start_or_continue_session(
    db: AsyncSession,
    raw_link_token: str,
    body: str,
    existing_session_token: str | None,
    visitor_ip_hash: str | None,
) -> tuple[AnonymousSession, str]:
    if not await rate_limit(f"anon:{visitor_ip_hash or 'unknown'}", get_settings().rate_limit_anon_per_minute):
        raise RateLimitError("Please wait before sending more messages")
    if not body or not body.strip() or len(body) > 2000:
        raise AppError("Message must be between 1 and 2000 characters")

    link_res = await db.execute(
        select(AnonymousLink).where(
            AnonymousLink.is_active.is_(True),
            or_(AnonymousLink.public_token == raw_link_token, AnonymousLink.token_hash == hash_token(raw_link_token)),
        )
    )
    link = link_res.scalar_one_or_none()
    if not link:
        raise NotFoundError("This anonymous link is not available")

    session = None
    raw_session = existing_session_token
    if existing_session_token:
        sres = await db.execute(
            select(AnonymousSession).where(AnonymousSession.token_hash == hash_token(existing_session_token))
        )
        session = sres.scalar_one_or_none()
        if session and (session.recipient_id != link.user_id or session.status != AnonymousSessionStatus.ACTIVE):
            raise ForbiddenError("This anonymous session is no longer active")
    if not session:
        raw_session = new_token()
        session = AnonymousSession(
            recipient_id=link.user_id,
            token_hash=hash_token(raw_session),
            visitor_meta_hash=visitor_ip_hash,
        )
        db.add(session)
        await db.flush()
    session.last_activity_at = utcnow()
    db.add(AnonymousMessage(session_id=session.id, from_visitor=True, body=body.strip()))
    await notify(
        db,
        link.user_id,
        NotificationType.ANONYMOUS_MESSAGE,
        "Anonymous message",
        "Someone sent you an anonymous message.",
        payload=session.id,
    )
    await db.commit()
    await db.refresh(session)
    await publish_event(link.user_id, {"type": "anonymous_message", "session_id": session.id})
    return session, raw_session  # type: ignore[return-value]


async def visitor_messages(db: AsyncSession, session_token: str) -> dict:
    result = await db.execute(select(AnonymousSession).where(AnonymousSession.token_hash == hash_token(session_token)))
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Session not found")
    msgs = await db.execute(
        select(AnonymousMessage).where(AnonymousMessage.session_id == session.id).order_by(AnonymousMessage.created_at)
    )
    return {
        "session_id": session.id,
        "status": session.status,
        "messages": [
            {
                "id": m.id,
                "from_visitor": m.from_visitor,
                "body": m.body,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs.scalars()
        ],
    }


async def visitor_reply(db: AsyncSession, session_token: str, body: str, visitor_ip_hash: str | None) -> None:
    if not await rate_limit(f"anon:{visitor_ip_hash or 'unknown'}", get_settings().rate_limit_anon_per_minute):
        raise RateLimitError()
    result = await db.execute(select(AnonymousSession).where(AnonymousSession.token_hash == hash_token(session_token)))
    session = result.scalar_one_or_none()
    if not session or session.status != AnonymousSessionStatus.ACTIVE:
        raise ForbiddenError("This conversation is closed")
    db.add(AnonymousMessage(session_id=session.id, from_visitor=True, body=body.strip()))
    session.last_activity_at = utcnow()
    await notify(
        db,
        session.recipient_id,
        NotificationType.ANONYMOUS_MESSAGE,
        "Anonymous reply",
        "You have a new anonymous message.",
        payload=session.id,
    )
    await db.commit()
    await publish_event(session.recipient_id, {"type": "anonymous_message", "session_id": session.id})


async def inbox(db: AsyncSession, user: User) -> list[dict]:
    result = await db.execute(
        select(AnonymousSession)
        .where(AnonymousSession.recipient_id == user.id)
        .order_by(AnonymousSession.last_activity_at.desc())
    )
    items = []
    for session in result.scalars():
        last = await db.execute(
            select(AnonymousMessage)
            .where(AnonymousMessage.session_id == session.id)
            .order_by(AnonymousMessage.created_at.desc())
            .limit(1)
        )
        last_msg = last.scalar_one_or_none()
        unread = await db.execute(
            select(func.count(AnonymousMessage.id)).where(
                AnonymousMessage.session_id == session.id,
                AnonymousMessage.from_visitor.is_(True),
                AnonymousMessage.read_at.is_(None),
            )
        )
        items.append(
            {
                "id": session.id,
                "status": session.status,
                "last_message": last_msg.body if last_msg else None,
                "from_visitor": last_msg.from_visitor if last_msg else None,
                "last_activity_at": session.last_activity_at.isoformat(),
                "unread_count": unread.scalar() or 0,
                "claimed": bool(session.claimed_user_id),
            }
        )
    return items


async def recipient_session(db: AsyncSession, user: User, session_id: str) -> dict:
    result = await db.execute(
        select(AnonymousSession).where(AnonymousSession.id == session_id, AnonymousSession.recipient_id == user.id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Conversation not found")
    msgs = await db.execute(
        select(AnonymousMessage).where(AnonymousMessage.session_id == session.id).order_by(AnonymousMessage.created_at)
    )
    messages = list(msgs.scalars())
    for m in messages:
        if m.from_visitor and not m.read_at:
            m.read_at = utcnow()
    await db.commit()
    reveal = await db.execute(
        select(IdentityRevealRequest)
        .where(IdentityRevealRequest.session_id == session.id)
        .order_by(IdentityRevealRequest.created_at.desc())
        .limit(1)
    )
    latest = reveal.scalar_one_or_none()
    return {
        "id": session.id,
        "status": session.status,
        "reveal": {
            "id": latest.id if latest else None,
            "status": latest.status if latest else RevealStatus.NONE,
            "requester_is_visitor": latest.requester_is_visitor if latest else None,
        },
        "messages": [
            {
                "id": m.id,
                "from_visitor": m.from_visitor,
                "body": m.body,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
    }


async def recipient_reply(db: AsyncSession, user: User, session_id: str, body: str) -> None:
    result = await db.execute(
        select(AnonymousSession).where(AnonymousSession.id == session_id, AnonymousSession.recipient_id == user.id)
    )
    session = result.scalar_one_or_none()
    if not session or session.status != AnonymousSessionStatus.ACTIVE:
        raise ForbiddenError("This conversation is closed")
    db.add(AnonymousMessage(session_id=session.id, from_visitor=False, body=body.strip()))
    session.last_activity_at = utcnow()
    if session.claimed_user_id:
        await notify(
            db,
            session.claimed_user_id,
            NotificationType.ANONYMOUS_REPLY,
            "Anonymous reply",
            "You have a new reply in your anonymous chat.",
            payload=session.id,
        )
    await db.commit()


async def block_session(db: AsyncSession, user: User, session_id: str) -> None:
    result = await db.execute(
        select(AnonymousSession).where(AnonymousSession.id == session_id, AnonymousSession.recipient_id == user.id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Conversation not found")
    session.status = AnonymousSessionStatus.BLOCKED
    await db.commit()


async def request_reveal(db: AsyncSession, *, user: User | None, session_token: str | None, session_id: str | None, as_visitor: bool) -> IdentityRevealRequest:
    session = await _session_for_actor(db, user, session_token, session_id, as_visitor)
    if session.status != AnonymousSessionStatus.ACTIVE:
        raise ForbiddenError("This session cannot reveal identity")
    if as_visitor and user is None:
        raise ForbiddenError("Authenticate with Telegram before requesting a reveal")
    if as_visitor and user:
        session.claimed_user_id = user.id
    existing = await db.execute(
        select(IdentityRevealRequest).where(
            IdentityRevealRequest.session_id == session.id,
            IdentityRevealRequest.status == RevealStatus.REQUESTED,
        )
    )
    if existing.scalar_one_or_none():
        raise AppError("A reveal request is already pending")
    req = IdentityRevealRequest(
        session_id=session.id,
        requester_is_visitor=as_visitor,
        status=RevealStatus.REQUESTED,
        expires_at=utcnow() + timedelta(days=7),
    )
    db.add(req)
    target = session.recipient_id if as_visitor else session.claimed_user_id
    if target:
        await notify(
            db,
            target,
            NotificationType.REVEAL_REQUEST,
            "Identity reveal request",
            "The other person wants to reveal identities.",
            payload=session.id,
        )
    await db.commit()
    await db.refresh(req)
    return req


async def respond_reveal(db: AsyncSession, *, user: User, request_id: str, accept: bool) -> dict:
    result = await db.execute(select(IdentityRevealRequest).where(IdentityRevealRequest.id == request_id))
    req = result.scalar_one_or_none()
    if not req:
        raise NotFoundError("Reveal request not found")
    if req.status != RevealStatus.REQUESTED:
        raise AppError("This reveal request is no longer active")
    if req.expires_at < utcnow():
        req.status = RevealStatus.EXPIRED
        await db.commit()
        raise AppError("This reveal request has expired")

    session = await db.get(AnonymousSession, req.session_id)
    if not session:
        raise NotFoundError("Session not found")
    if session.status != AnonymousSessionStatus.ACTIVE:
        raise ForbiddenError("This session cannot reveal identity")

    is_recipient = session.recipient_id == user.id
    is_claimed_visitor = session.claimed_user_id == user.id
    if req.requester_is_visitor and not is_recipient:
        raise ForbiddenError("Only the recipient can answer this reveal")
    if not req.requester_is_visitor and not is_claimed_visitor:
        # visitor must claim first
        if not session.claimed_user_id:
            session.claimed_user_id = user.id
            is_claimed_visitor = True
        if not is_claimed_visitor:
            raise ForbiddenError("Only the visitor can answer this reveal")

    if not accept:
        req.status = RevealStatus.REJECTED
        req.responded_at = utcnow()
        await db.commit()
        return {"status": "REJECTED"}

    if not session.claimed_user_id:
        raise ForbiddenError("The visitor must sign in with Telegram before identities can be revealed")

    req.status = RevealStatus.ACCEPTED
    req.responded_at = utcnow()
    visitor = await db.get(User, session.claimed_user_id)
    recipient = await db.get(User, session.recipient_id)
    connection_request = None
    try:
        connection_request = await send_request(db, visitor, recipient.id)
        req.connection_request_id = connection_request.id
    except Exception:
        from app.models.social import ConnectionRequest

        existing = await db.execute(
            select(ConnectionRequest).where(
                ConnectionRequest.status == ConnectionRequestStatus.PENDING,
                ConnectionRequest.sender_id.in_([visitor.id, recipient.id]),
                ConnectionRequest.receiver_id.in_([visitor.id, recipient.id]),
            )
        )
        found = existing.scalars().first()
        if found:
            req.connection_request_id = found.id
    await notify(
        db,
        session.recipient_id,
        NotificationType.REVEAL_ACCEPTED,
        "Identities revealed",
        "You can now send a connection request if you are not already connected.",
        payload=session.id,
    )
    await db.commit()
    return {
        "status": "ACCEPTED",
        "visitor": {
            "id": visitor.id,
            "public_name": visitor.public_name,
            "age": user_age(visitor),
        },
        "recipient": {
            "id": recipient.id,
            "public_name": recipient.public_name,
            "age": user_age(recipient),
        },
        "connection_request_id": req.connection_request_id,
    }


async def _session_for_actor(
    db: AsyncSession, user: User | None, session_token: str | None, session_id: str | None, as_visitor: bool
) -> AnonymousSession:
    if as_visitor:
        if not session_token:
            raise ForbiddenError("Anonymous session credential is required")
        result = await db.execute(select(AnonymousSession).where(AnonymousSession.token_hash == hash_token(session_token)))
        session = result.scalar_one_or_none()
    else:
        if not user or not session_id:
            raise ForbiddenError("Session not found")
        result = await db.execute(
            select(AnonymousSession).where(AnonymousSession.id == session_id, AnonymousSession.recipient_id == user.id)
        )
        session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Session not found")
    return session
