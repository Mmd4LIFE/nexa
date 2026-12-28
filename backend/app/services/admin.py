from __future__ import annotations

from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import hash_token, new_token, utcnow
from app.models.enums import AccountStatus, AdminRole, ReportStatus
from app.models.identity import User
from app.models.social import (
    AdminSession,
    AdminUser,
    AnonymousMessage,
    Connection,
    Message,
    ModerationAction,
    Report,
)
from app.services.identity import hash_password, verify_password, write_audit


async def bootstrap_admin(db: AsyncSession) -> None:
    settings = get_settings()
    result = await db.execute(select(AdminUser).limit(1))
    if result.scalar_one_or_none():
        return
    db.add(
        AdminUser(
            email=settings.admin_email.lower(),
            password_hash=hash_password(settings.admin_password),
            role=AdminRole.SUPER_ADMIN,
        )
    )
    await db.commit()


async def admin_login(db: AsyncSession, email: str, password: str) -> str:
    result = await db.execute(select(AdminUser).where(AdminUser.email == email.lower()))
    admin = result.scalar_one_or_none()
    if not admin or not admin.is_active or not verify_password(password, admin.password_hash):
        raise UnauthorizedError("Invalid admin credentials")
    raw = new_token()
    db.add(
        AdminSession(
            admin_id=admin.id,
            token_hash=hash_token(raw),
            expires_at=utcnow() + timedelta(hours=12),
        )
    )
    await write_audit(db, admin.id, "admin_login", "admin", admin.id)
    await db.commit()
    return raw


async def get_admin_by_token(db: AsyncSession, raw: str | None) -> AdminUser | None:
    if not raw:
        return None
    result = await db.execute(
        select(AdminSession).where(
            AdminSession.token_hash == hash_token(raw),
            AdminSession.revoked_at.is_(None),
            AdminSession.expires_at > utcnow(),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        return None
    admin = await db.get(AdminUser, session.admin_id)
    if not admin or not admin.is_active:
        return None
    return admin


async def stats(db: AsyncSession) -> dict:
    now = utcnow()
    day = now - timedelta(days=1)
    month = now - timedelta(days=30)
    total_users = (await db.execute(select(func.count(User.id)).where(User.deleted_at.is_(None)))).scalar() or 0
    dau = (await db.execute(select(func.count(User.id)).where(User.last_active_at >= day))).scalar() or 0
    mau = (await db.execute(select(func.count(User.id)).where(User.last_active_at >= month))).scalar() or 0
    new_regs = (await db.execute(select(func.count(User.id)).where(User.created_at >= day))).scalar() or 0
    connections = (await db.execute(select(func.count(Connection.id)))).scalar() or 0
    messages = (await db.execute(select(func.count(Message.id)))).scalar() or 0
    anon = (await db.execute(select(func.count(AnonymousMessage.id)))).scalar() or 0
    reports = (await db.execute(select(func.count(Report.id)).where(Report.status == ReportStatus.OPEN))).scalar() or 0
    return {
        "total_users": total_users,
        "dau": dau,
        "mau": mau,
        "new_registrations_24h": new_regs,
        "connections": connections,
        "messages": messages,
        "anonymous_messages": anon,
        "open_reports": reports,
    }


async def search_users(db: AsyncSession, q: str) -> list[dict]:
    stmt = select(User).where(User.deleted_at.is_(None)).order_by(User.created_at.desc()).limit(50)
    if q:
        stmt = select(User).where(
            User.deleted_at.is_(None),
            (User.public_name.ilike(f"%{q}%")) | (User.city.ilike(f"%{q}%")),
        ).limit(50)
    result = await db.execute(stmt)
    return [
        {
            "id": u.id,
            "public_name": u.public_name,
            "city": u.city,
            "account_status": u.account_status,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in result.scalars()
    ]


async def set_user_status(db: AsyncSession, admin: AdminUser, user_id: str, status: AccountStatus, notes: str | None) -> None:
    if admin.role not in {AdminRole.SUPER_ADMIN, AdminRole.MODERATOR}:
        raise ForbiddenError("Insufficient admin role")
    user = await db.get(User, user_id)
    if not user:
        raise UnauthorizedError("User not found")
    user.account_status = status
    db.add(ModerationAction(admin_id=admin.id, action=f"set_status:{status}", target_user_id=user_id, notes=notes))
    await write_audit(db, admin.id, f"set_status:{status}", "user", user_id, notes)
    await db.commit()


async def list_reports(db: AsyncSession) -> list[dict]:
    result = await db.execute(select(Report).order_by(Report.created_at.desc()).limit(100))
    return [
        {
            "id": r.id,
            "target_type": r.target_type,
            "target_id": r.target_id,
            "reason": r.reason,
            "details": r.details,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
        }
        for r in result.scalars()
    ]


async def resolve_report(db: AsyncSession, admin: AdminUser, report_id: str, status: ReportStatus, notes: str | None) -> None:
    report = await db.get(Report, report_id)
    if not report:
        raise UnauthorizedError("Report not found")
    report.status = status
    report.moderator_notes = notes
    report.resolved_at = utcnow()
    db.add(ModerationAction(admin_id=admin.id, report_id=report_id, action=f"report:{status}", notes=notes))
    await write_audit(db, admin.id, f"report:{status}", "report", report_id, notes)
    await db.commit()
