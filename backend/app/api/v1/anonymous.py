from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_optional_user, require_onboarded
from app.core.limits import MAX_ANON_MESSAGE
from app.core.security import hash_token
from app.db.session import get_db
from app.models.identity import User
from app.services.anonymous import (
    block_session,
    current_link,
    inbox,
    issue_link_token_if_needed,
    public_link,
    recipient_reply,
    recipient_session,
    request_reveal,
    resolve_public_link,
    respond_reveal,
    rotate_link,
    start_or_continue_session,
    visitor_messages,
    visitor_reply,
)
from app.services.identity import delete_account

router = APIRouter()


class PublicMessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=MAX_ANON_MESSAGE)
    session_token: str | None = Field(default=None, max_length=200)


class SessionMessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=MAX_ANON_MESSAGE)


class RevealIn(BaseModel):
    session_id: str | None = None
    session_token: str | None = None
    as_visitor: bool = False


class RevealRespondIn(BaseModel):
    accept: bool


def _ip_hash(request: Request) -> str:
    ip = request.headers.get("cf-connecting-ip") or request.client.host if request.client else "unknown"
    return hash_token(ip)


@router.post("/link")
async def create_or_get_link(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    raw = await issue_link_token_if_needed(db, user)
    return {"url": public_link(raw), "token": raw}


@router.get("/link")
async def get_link(db: AsyncSession = Depends(get_db), user: User = Depends(require_onboarded)):
    raw = await issue_link_token_if_needed(db, user)
    link = await current_link(db, user)
    return {"url": public_link(raw), "token": raw, "enabled": user.settings.anonymous_enabled if user.settings else True, "intro_message": link.intro_message}


@router.post("/link/rotate")
async def rotate(db: AsyncSession = Depends(get_db), user: User = Depends(require_onboarded)):
    link, raw = await rotate_link(db, user)
    return {"url": public_link(raw), "token": raw}


@router.get("/public/{token}")
async def public_page(token: str, db: AsyncSession = Depends(get_db)):
    return await resolve_public_link(db, token)


@router.post("/public/{token}/messages")
async def public_message(
    token: str,
    payload: PublicMessageIn,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    session, raw = await start_or_continue_session(
        db, token, payload.body, payload.session_token, _ip_hash(request)
    )
    return {"session_id": session.id, "session_token": raw}


@router.get("/visitor")
async def visitor_thread(session_token: str, db: AsyncSession = Depends(get_db)):
    return await visitor_messages(db, session_token)


@router.post("/visitor/messages")
async def visitor_send(
    payload: PublicMessageIn,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    if not payload.session_token:
        from app.core.exceptions import AppError

        raise AppError("session_token is required")
    await visitor_reply(db, payload.session_token, payload.body, _ip_hash(request))
    return {"ok": True}


@router.get("/inbox")
async def anon_inbox(db: AsyncSession = Depends(get_db), user: User = Depends(require_onboarded)):
    return {"sessions": await inbox(db, user)}


@router.get("/sessions/{session_id}")
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return await recipient_session(db, user, session_id)


@router.post("/sessions/{session_id}/messages")
async def reply_session(
    session_id: str,
    payload: SessionMessageIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await recipient_reply(db, user, session_id, payload.body)
    return {"ok": True}


@router.post("/sessions/{session_id}/block")
async def block(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await block_session(db, user, session_id)
    return {"ok": True}


@router.post("/sessions/{session_id}/reveal")
async def reveal(
    session_id: str,
    payload: RevealIn,
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    req = await request_reveal(
        db,
        user=user,
        session_token=payload.session_token,
        session_id=session_id,
        as_visitor=payload.as_visitor,
    )
    return {"id": req.id, "status": req.status}


@router.post("/reveal/{request_id}/respond")
async def reveal_respond(
    request_id: str,
    payload: RevealRespondIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await respond_reveal(db, user=user, request_id=request_id, accept=payload.accept)


@router.delete("/account")
async def account_delete(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    await delete_account(db, user)
    return {"ok": True}
