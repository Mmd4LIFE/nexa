from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_onboarded
from app.core.limits import MAX_CLIENT_ID, MAX_MESSAGE
from app.db.session import get_db
from app.models.identity import User
from app.services.messaging import (
    get_conversation,
    list_conversations,
    list_messages,
    mark_read,
    open_conversation,
    send_message,
    serialize_message,
)
from app.services.realtime import typing
from app.services.messaging import other_participant_id

router = APIRouter()


class OpenIn(BaseModel):
    user_id: str


class MessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=MAX_MESSAGE)
    client_id: str | None = Field(default=None, max_length=MAX_CLIENT_ID)


@router.get("/")
async def conversations(db: AsyncSession = Depends(get_db), user: User = Depends(require_onboarded)):
    return {"conversations": await list_conversations(db, user)}


@router.post("/open")
async def open_conv(
    payload: OpenIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    conv = await open_conversation(db, user, payload.user_id)
    return {"id": conv.id}


@router.get("/{conversation_id}")
async def conversation(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return await get_conversation(db, user, conversation_id)


@router.get("/{conversation_id}/messages")
async def messages(
    conversation_id: str,
    before: str | None = None,
    limit: int = Query(default=30, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return await list_messages(db, user, conversation_id, before, limit)


@router.post("/{conversation_id}/messages")
async def post_message(
    conversation_id: str,
    payload: MessageIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    msg = await send_message(db, user, conversation_id, payload.body, payload.client_id)
    return serialize_message(msg)


@router.post("/{conversation_id}/read")
async def read(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await mark_read(db, user, conversation_id)
    return {"ok": True}


@router.post("/{conversation_id}/typing")
async def send_typing(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    other = await other_participant_id(db, conversation_id, user.id)
    await typing(user.id, conversation_id, other)
    return {"ok": True}
