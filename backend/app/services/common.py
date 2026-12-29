from __future__ import annotations

from datetime import timedelta

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import canonical_pair, utcnow
from app.models.enums import AccountStatus, NotificationType
from app.models.identity import User
from app.models.social import Block, Connection, Notification


async def is_blocked(db: AsyncSession, a: str, b: str) -> bool:
    result = await db.execute(
        select(Block.id).where(
            or_(
                and_(Block.blocker_id == a, Block.blocked_id == b),
                and_(Block.blocker_id == b, Block.blocked_id == a),
            )
        )
    )
    return result.scalar_one_or_none() is not None


async def are_connected(db: AsyncSession, a: str, b: str) -> bool:
    ua, ub = canonical_pair_str(a, b)
    result = await db.execute(
        select(Connection.id).where(Connection.user_a_id == ua, Connection.user_b_id == ub)
    )
    return result.scalar_one_or_none() is not None


def canonical_pair_str(a: str, b: str) -> tuple[str, str]:
    from uuid import UUID

    left, right = canonical_pair(UUID(a), UUID(b))
    return str(left), str(right)


async def get_active_user(db: AsyncSession, user_id: str) -> User | None:
    result = await db.execute(
        select(User)
        .options(selectinload(User.settings), selectinload(User.preferences))
        .where(User.id == user_id, User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if not user or user.account_status in {AccountStatus.BANNED, AccountStatus.DELETED}:
        return None
    return user


async def notify(
    db: AsyncSession,
    user_id: str,
    ntype: NotificationType,
    title: str,
    body: str,
    payload: str | None = None,
) -> Notification:
    preview = " ".join((body or "").split())
    if len(preview) > 48:
        preview = preview[:48].rstrip() + "…"
    item = Notification(user_id=user_id, type=ntype, title=title[:80], body=preview, payload=payload)
    db.add(item)
    from app.services.realtime import publish_event
    from app.services.telegram import schedule_telegram_notice

    schedule_telegram_notice(user_id, ntype, title, preview, payload)
    href = notice_path(ntype, payload)
    await publish_event(
        user_id,
        {
            "type": "notice",
            "notice_type": ntype.value,
            "title": title,
            "body": preview,
            "payload": payload,
            "href": href,
        },
    )
    return item


def notice_path(ntype: NotificationType, payload: str | None) -> str | None:
    if ntype == NotificationType.NORMAL_MESSAGE and payload:
        return f"/app/chats/{payload}"
    if ntype in {
        NotificationType.ANONYMOUS_MESSAGE,
        NotificationType.ANONYMOUS_REPLY,
        NotificationType.REVEAL_REQUEST,
        NotificationType.REVEAL_ACCEPTED,
    } and payload:
        return f"/app/anonymous/{payload}"
    if ntype in {NotificationType.CONNECTION_REQUEST, NotificationType.CONNECTION_ACCEPTED}:
        return "/app/network"
    return None


def skip_cutoff(hours: int):
    return utcnow() - timedelta(hours=hours)
