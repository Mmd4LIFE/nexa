from __future__ import annotations

import base64
import json

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError, ForbiddenError, NotFoundError
from app.core.limits import MAX_TEXT_POST
from app.models.enums import PostKind
from app.models.identity import User
from app.models.social import Connection, Post, PostMedia, ProfileMedia
from app.services.common import are_connected, is_blocked
from app.services.identity import user_age
from app.services.media import signed_url, store_profile_or_post_image


def _cursor_encode(created_at: str, post_id: str) -> str:
    return base64.urlsafe_b64encode(json.dumps([created_at, post_id]).encode()).decode()


def _cursor_decode(cursor: str | None) -> tuple[str, str] | None:
    if not cursor:
        return None
    try:
        created_at, post_id = json.loads(base64.urlsafe_b64decode(cursor.encode()).decode())
        return str(created_at), str(post_id)
    except Exception:
        return None


async def create_photo_post(db: AsyncSession, user: User, data: bytes, content_type: str) -> Post:
    post = Post(owner_id=user.id, kind=PostKind.PHOTO, caption=None)
    db.add(post)
    await db.flush()
    stored = store_profile_or_post_image(user.id, data, content_type, "posts")
    db.add(PostMedia(post_id=post.id, sort_order=0, **stored))
    await db.commit()
    return await get_post_if_allowed(db, user, post.id)


async def create_text_post(db: AsyncSession, user: User, body: str) -> Post:
    text = " ".join((body or "").split())
    if not text:
        raise AppError("Write something first")
    if len(text) > MAX_TEXT_POST:
        raise AppError(f"Text posts can be up to {MAX_TEXT_POST} characters")
    post = Post(owner_id=user.id, kind=PostKind.TEXT, caption=text)
    db.add(post)
    await db.commit()
    return await get_post_if_allowed(db, user, post.id)


async def delete_post(db: AsyncSession, user: User, post_id: str) -> None:
    result = await db.execute(select(Post).where(Post.id == post_id, Post.deleted_at.is_(None)))
    post = result.scalar_one_or_none()
    if not post:
        raise NotFoundError("Post not found")
    if post.owner_id != user.id:
        raise ForbiddenError("You can only delete your own posts")
    from app.core.security import utcnow

    post.deleted_at = utcnow()
    await db.commit()


async def can_view_post(db: AsyncSession, viewer: User, post: Post) -> bool:
    if post.owner_id == viewer.id:
        return True
    if await is_blocked(db, viewer.id, post.owner_id):
        return False
    return await are_connected(db, viewer.id, post.owner_id)


async def get_post_if_allowed(db: AsyncSession, viewer: User, post_id: str) -> Post:
    result = await db.execute(select(Post).where(Post.id == post_id, Post.deleted_at.is_(None)))
    post = result.scalar_one_or_none()
    if not post:
        raise NotFoundError("Post not found")
    if not await can_view_post(db, viewer, post):
        raise ForbiddenError("You cannot view this post")
    return post


async def serialize_post(db: AsyncSession, post: Post) -> dict:
    media = await db.execute(select(PostMedia).where(PostMedia.post_id == post.id).order_by(PostMedia.sort_order))
    owner = await db.execute(select(User).where(User.id == post.owner_id))
    user = owner.scalar_one()
    photo = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == user.id).order_by(ProfileMedia.is_primary.desc())
    )
    avatar = photo.scalars().first()
    kind = post.kind.value if hasattr(post.kind, "value") else str(post.kind or "PHOTO")
    body = post.caption if kind == PostKind.TEXT.value else None
    return {
        "id": post.id,
        "kind": kind,
        "body": body,
        "caption": body,
        "created_at": post.created_at.isoformat(),
        "author": {
            "id": user.id,
            "public_name": user.public_name,
            "age": user_age(user),
            "headline": user.headline,
            "photo_url": signed_url(avatar.thumb_key or avatar.storage_key) if avatar else None,
        },
        "images": [
            {"id": m.id, "url": signed_url(m.storage_key), "thumb_url": signed_url(m.thumb_key)}
            for m in media.scalars()
        ],
    }


async def feed(db: AsyncSession, user: User, cursor: str | None, limit: int = 20) -> dict:
    conn_rows = await db.execute(
        select(Connection).where(or_(Connection.user_a_id == user.id, Connection.user_b_id == user.id))
    )
    owner_ids = {user.id}
    for conn in conn_rows.scalars():
        owner_ids.add(conn.user_b_id if conn.user_a_id == user.id else conn.user_a_id)

    stmt = select(Post).where(Post.owner_id.in_(owner_ids), Post.deleted_at.is_(None)).order_by(Post.created_at.desc(), Post.id.desc())
    decoded = _cursor_decode(cursor)
    if decoded:
        created_at, post_id = decoded
        stmt = stmt.where(
            (Post.created_at < created_at) | ((Post.created_at == created_at) & (Post.id < post_id))
        )
    result = await db.execute(stmt.limit(limit + 1))
    posts = list(result.scalars())
    has_more = len(posts) > limit
    posts = posts[:limit]
    items = [await serialize_post(db, p) for p in posts]
    next_cursor = _cursor_encode(posts[-1].created_at.isoformat(), posts[-1].id) if has_more and posts else None
    return {"posts": items, "next_cursor": next_cursor}


async def user_posts(db: AsyncSession, viewer: User, owner_id: str, kind: str | None = None) -> list[dict]:
    if viewer.id != owner_id and not await are_connected(db, viewer.id, owner_id):
        raise ForbiddenError("Private posts are only visible to connections")
    stmt = select(Post).where(Post.owner_id == owner_id, Post.deleted_at.is_(None)).order_by(Post.created_at.desc())
    if kind:
        try:
            stmt = stmt.where(Post.kind == PostKind(kind))
        except ValueError:
            raise AppError("Unknown post type")
    result = await db.execute(stmt)
    return [await serialize_post(db, p) for p in result.scalars()]
