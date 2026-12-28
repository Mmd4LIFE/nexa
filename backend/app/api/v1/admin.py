from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_admin
from app.db.session import get_db
from app.models.enums import AccountStatus, ReportStatus
from app.models.social import AdminUser
from app.services.admin import admin_login, list_reports, resolve_report, search_users, set_user_status, stats

router = APIRouter()


class AdminLoginIn(BaseModel):
    email: EmailStr
    password: str


class StatusIn(BaseModel):
    status: AccountStatus
    notes: str | None = None


class ResolveIn(BaseModel):
    status: ReportStatus
    notes: str | None = None


@router.post("/login")
async def login(payload: AdminLoginIn, db: AsyncSession = Depends(get_db)):
    token = await admin_login(db, payload.email, payload.password)
    return {"token": token}


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    return await stats(db)


@router.get("/users")
async def users(q: str = "", db: AsyncSession = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    return {"users": await search_users(db, q)}


@router.post("/users/{user_id}/status")
async def user_status(
    user_id: str,
    payload: StatusIn,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    await set_user_status(db, admin, user_id, payload.status, payload.notes)
    return {"ok": True}


@router.get("/reports")
async def reports(db: AsyncSession = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    return {"reports": await list_reports(db)}


@router.post("/reports/{report_id}/resolve")
async def resolve(
    report_id: str,
    payload: ResolveIn,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    await resolve_report(db, admin, report_id, payload.status, payload.notes)
    return {"ok": True}
