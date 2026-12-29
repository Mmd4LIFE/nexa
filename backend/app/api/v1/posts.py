from fastapi import APIRouter, Depends, File, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_onboarded
from app.core.limits import MAX_TEXT_POST
from app.db.session import get_db
from app.models.identity import User
from app.services.posts import (
    create_photo_post,
    create_text_post,
    delete_post,
    feed,
    get_post_if_allowed,
    serialize_post,
    user_posts,
)
from app.services.uploads import enforce_upload_rate, read_upload

router = APIRouter()


class TextPostIn(BaseModel):
    body: str = Field(min_length=1, max_length=MAX_TEXT_POST)


@router.post("/")
async def create_photo(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await enforce_upload_rate(user.id)
    post = await create_photo_post(db, user, await read_upload(file), file.content_type or "image/jpeg")
    return await serialize_post(db, post)


@router.post("/text")
async def create_text(
    payload: TextPostIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    post = await create_text_post(db, user, payload.body)
    return await serialize_post(db, post)


@router.get("/feed")
async def get_feed(
    cursor: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return await feed(db, user, cursor)


@router.get("/user/{user_id}")
async def posts_for_user(
    user_id: str,
    kind: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return {"posts": await user_posts(db, user, user_id, kind)}


@router.get("/{post_id}")
async def get_post(
    post_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    post = await get_post_if_allowed(db, user, post_id)
    return await serialize_post(db, post)


@router.delete("/{post_id}")
async def remove_post(
    post_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await delete_post(db, user, post_id)
    return {"ok": True}
