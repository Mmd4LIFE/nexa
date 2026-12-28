from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_onboarded
from app.db.session import get_db
from app.models.identity import User
from app.services.connections import (
    accept_request,
    cancel_request,
    list_connections,
    list_requests,
    reject_request,
    remove_connection,
    send_request,
)

router = APIRouter()


class RequestIn(BaseModel):
    user_id: str


@router.post("/requests")
async def create_request(
    payload: RequestIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    req = await send_request(db, user, payload.user_id)
    return {"id": req.id, "status": req.status}


@router.get("/requests/incoming")
async def incoming(db: AsyncSession = Depends(get_db), user: User = Depends(require_onboarded)):
    return {"requests": await list_requests(db, user, incoming=True)}


@router.get("/requests/outgoing")
async def outgoing(db: AsyncSession = Depends(get_db), user: User = Depends(require_onboarded)):
    return {"requests": await list_requests(db, user, incoming=False)}


@router.post("/requests/{request_id}/accept")
async def accept(
    request_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    conn = await accept_request(db, user, request_id)
    return {"connection_id": conn.id}


@router.post("/requests/{request_id}/reject")
async def reject(
    request_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await reject_request(db, user, request_id)
    return {"ok": True}


@router.post("/requests/{request_id}/cancel")
async def cancel(
    request_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await cancel_request(db, user, request_id)
    return {"ok": True}


@router.get("/")
async def connections(
    q: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return {"connections": await list_connections(db, user, q)}


@router.delete("/{user_id}")
async def remove(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await remove_connection(db, user, user_id)
    return {"ok": True}
