from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_optional_user, require_onboarded
from app.core.limits import MAX_REPORT_DETAILS
from app.db.session import get_db
from app.models.enums import ReportReason, ReportTargetType
from app.models.identity import User
from app.services.safety import block_user, report_item

router = APIRouter()


class BlockIn(BaseModel):
    user_id: str


class ReportIn(BaseModel):
    target_type: ReportTargetType
    target_id: str = Field(max_length=64)
    reason: ReportReason
    details: str | None = Field(default=None, max_length=MAX_REPORT_DETAILS)


@router.post("/block")
async def block(
    payload: BlockIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await block_user(db, user, payload.user_id)
    return {"ok": True}


@router.post("/report")
async def report(
    payload: ReportIn,
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    item = await report_item(db, user, payload.target_type, payload.target_id, payload.reason, payload.details)
    return {"id": item.id, "status": item.status}
