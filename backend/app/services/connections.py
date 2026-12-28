from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError
from app.core.security import utcnow
from app.models.enums import ConnectionRequestStatus, NotificationType
from app.models.identity import User
from app.models.social import Connection, ConnectionRequest, Conversation, ConversationParticipant
from app.services.common import are_connected, canonical_pair_str, is_blocked, notify
from app.services.identity import user_age
from app.services.media import signed_url
from app.models.social import ProfileMedia


async def send_request(db: AsyncSession, sender: User, receiver_id: str) -> ConnectionRequest:
    if sender.id == receiver_id:
        raise AppError("You cannot connect with yourself")
    if await is_blocked(db, sender.id, receiver_id):
        raise ForbiddenError("You cannot connect with this person")
    if await are_connected(db, sender.id, receiver_id):
        raise ConflictError("You are already connected")

    existing = await db.execute(
        select(ConnectionRequest).where(
            ConnectionRequest.status == ConnectionRequestStatus.PENDING,
            or_(
                (ConnectionRequest.sender_id == sender.id) & (ConnectionRequest.receiver_id == receiver_id),
                (ConnectionRequest.sender_id == receiver_id) & (ConnectionRequest.receiver_id == sender.id),
            ),
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError("A connection request already exists")

    receiver = await db.get(User, receiver_id)
    if not receiver or receiver.deleted_at is not None:
        raise NotFoundError("Person not found")
    if receiver.is_test_bot and not sender.is_admin:
        raise NotFoundError("Person not found")

    req = ConnectionRequest(sender_id=sender.id, receiver_id=receiver_id, status=ConnectionRequestStatus.PENDING)
    db.add(req)
    await notify(
        db,
        receiver_id,
        NotificationType.CONNECTION_REQUEST,
        "New connection request",
        f"{sender.public_name or 'Someone'} wants to connect with you.",
        payload=sender.id,
    )
    await db.commit()
    await db.refresh(req)
    if receiver.is_test_bot and sender.is_admin:
        await accept_request(db, receiver, req.id)
        await db.refresh(req)
    return req


async def _get_owned_request(db: AsyncSession, request_id: str) -> ConnectionRequest:
    result = await db.execute(select(ConnectionRequest).where(ConnectionRequest.id == request_id))
    req = result.scalar_one_or_none()
    if not req:
        raise NotFoundError("Request not found")
    return req


async def accept_request(db: AsyncSession, user: User, request_id: str) -> Connection:
    req = await _get_owned_request(db, request_id)
    if req.receiver_id != user.id:
        raise ForbiddenError("Only the recipient can accept")
    if req.status != ConnectionRequestStatus.PENDING:
        raise ConflictError("Request is no longer pending")
    if await is_blocked(db, req.sender_id, req.receiver_id):
        raise ForbiddenError("This relationship is blocked")

    ua, ub = canonical_pair_str(req.sender_id, req.receiver_id)
    existing = await db.execute(select(Connection).where(Connection.user_a_id == ua, Connection.user_b_id == ub))
    conn = existing.scalar_one_or_none()
    if not conn:
        conn = Connection(user_a_id=ua, user_b_id=ub)
        db.add(conn)
        await db.flush()
        conversation = Conversation()
        db.add(conversation)
        await db.flush()
        db.add(ConversationParticipant(conversation_id=conversation.id, user_id=ua))
        db.add(ConversationParticipant(conversation_id=conversation.id, user_id=ub))

    req.status = ConnectionRequestStatus.ACCEPTED
    req.responded_at = utcnow()
    await notify(
        db,
        req.sender_id,
        NotificationType.CONNECTION_ACCEPTED,
        "Request accepted",
        f"{user.public_name or 'Someone'} accepted your connection request.",
        payload=user.id,
    )
    await db.commit()
    await db.refresh(conn)
    return conn


async def reject_request(db: AsyncSession, user: User, request_id: str) -> None:
    req = await _get_owned_request(db, request_id)
    if req.receiver_id != user.id:
        raise ForbiddenError("Only the recipient can reject")
    if req.status != ConnectionRequestStatus.PENDING:
        raise ConflictError("Request is no longer pending")
    req.status = ConnectionRequestStatus.REJECTED
    req.responded_at = utcnow()
    await db.commit()


async def cancel_request(db: AsyncSession, user: User, request_id: str) -> None:
    req = await _get_owned_request(db, request_id)
    if req.sender_id != user.id:
        raise ForbiddenError("Only the sender can cancel")
    if req.status != ConnectionRequestStatus.PENDING:
        raise ConflictError("Request is no longer pending")
    req.status = ConnectionRequestStatus.CANCELLED
    req.responded_at = utcnow()
    await db.commit()


async def remove_connection(db: AsyncSession, user: User, other_id: str) -> None:
    ua, ub = canonical_pair_str(user.id, other_id)
    result = await db.execute(select(Connection).where(Connection.user_a_id == ua, Connection.user_b_id == ub))
    conn = result.scalar_one_or_none()
    if not conn:
        raise NotFoundError("Connection not found")
    await db.delete(conn)
    await db.commit()


async def _card(db: AsyncSession, user_id: str) -> dict:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    photo = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == user_id).order_by(ProfileMedia.is_primary.desc())
    )
    media = photo.scalars().first()
    return {
        "id": user.id,
        "public_name": user.public_name,
        "age": user_age(user),
        "headline": user.headline,
        "city": user.city,
        "photo_url": signed_url(media.thumb_key or media.storage_key) if media else None,
    }


async def list_connections(db: AsyncSession, user: User, q: str | None = None) -> list[dict]:
    result = await db.execute(
        select(Connection).where(or_(Connection.user_a_id == user.id, Connection.user_b_id == user.id))
    )
    items = []
    for conn in result.scalars():
        other_id = conn.user_b_id if conn.user_a_id == user.id else conn.user_a_id
        card = await _card(db, other_id)
        if q and q.lower() not in (card.get("public_name") or "").lower():
            continue
        card["connected_at"] = conn.created_at.isoformat()
        items.append(card)
    return items


async def list_requests(db: AsyncSession, user: User, incoming: bool) -> list[dict]:
    if incoming:
        stmt = select(ConnectionRequest).where(
            ConnectionRequest.receiver_id == user.id, ConnectionRequest.status == ConnectionRequestStatus.PENDING
        )
    else:
        stmt = select(ConnectionRequest).where(
            ConnectionRequest.sender_id == user.id, ConnectionRequest.status == ConnectionRequestStatus.PENDING
        )
    result = await db.execute(stmt)
    items = []
    for req in result.scalars():
        other_id = req.sender_id if incoming else req.receiver_id
        card = await _card(db, other_id)
        card["request_id"] = req.id
        card["created_at"] = req.created_at.isoformat()
        items.append(card)
    return items
