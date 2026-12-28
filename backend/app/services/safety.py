from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.security import utcnow
from app.models.enums import ReportReason, ReportStatus, ReportTargetType
from app.models.identity import User
from app.models.social import Block, Report
from app.services.common import canonical_pair_str
from app.models.social import Connection, ConnectionRequest
from app.models.enums import ConnectionRequestStatus


async def block_user(db: AsyncSession, user: User, target_id: str) -> None:
    if user.id == target_id:
        raise AppError("You cannot block yourself")
    existing = await db.execute(
        select(Block).where(Block.blocker_id == user.id, Block.blocked_id == target_id)
    )
    if existing.scalar_one_or_none():
        return
    db.add(Block(blocker_id=user.id, blocked_id=target_id))
    ua, ub = canonical_pair_str(user.id, target_id)
    conn = await db.execute(select(Connection).where(Connection.user_a_id == ua, Connection.user_b_id == ub))
    found = conn.scalar_one_or_none()
    if found:
        await db.delete(found)
    pending = await db.execute(
        select(ConnectionRequest).where(
            ConnectionRequest.status == ConnectionRequestStatus.PENDING,
            ConnectionRequest.sender_id.in_([user.id, target_id]),
            ConnectionRequest.receiver_id.in_([user.id, target_id]),
        )
    )
    for req in pending.scalars():
        req.status = ConnectionRequestStatus.CANCELLED
        req.responded_at = utcnow()
    await db.commit()


async def report_item(
    db: AsyncSession,
    reporter: User | None,
    target_type: ReportTargetType,
    target_id: str,
    reason: ReportReason,
    details: str | None,
) -> Report:
    item = Report(
        reporter_id=reporter.id if reporter else None,
        target_type=target_type,
        target_id=target_id,
        reason=reason,
        details=details,
        status=ReportStatus.OPEN,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item
