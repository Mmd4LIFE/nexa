from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_onboarded
from app.core.limits import MAX_CAPTION, MAX_IMAGES_PER_POST
from app.db.session import get_db
from app.models.identity import User
from app.services.posts import create_post, delete_post, feed, get_post_if_allowed, serialize_post, user_posts
from app.services.uploads import enforce_upload_rate, read_upload

router = APIRouter()


@router.post("/")
async def create(
    caption: str | None = Form(default=None, max_length=MAX_CAPTION),
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    if len(files) > MAX_IMAGES_PER_POST:
        from app.core.exceptions import AppError

        raise AppError("Too many images")
    await enforce_upload_rate(user.id)
    payloads = []
    for f in files:
        payloads.append((await read_upload(f), f.content_type or "image/jpeg"))
    post = await create_post(db, user, caption, payloads)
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
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return {"posts": await user_posts(db, user, user_id)}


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
