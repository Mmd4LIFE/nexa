from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.enums import ConnectionRequestStatus, PostKind
from app.models.identity import Interest, User, UserInterest
from app.models.social import Connection, ConnectionRequest, Conversation, ConversationParticipant, Post, ProfileMedia
from app.services.common import are_connected, get_active_user, is_blocked
from app.services.identity import user_age
from app.services.media import signed_url, store_profile_or_post_image


async def list_interests(db: AsyncSession) -> list[Interest]:
    result = await db.execute(select(Interest).order_by(Interest.label))
    return list(result.scalars())


async def set_user_interests(db: AsyncSession, user: User, interest_ids: list[str]) -> None:
    await db.execute(UserInterest.__table__.delete().where(UserInterest.user_id == user.id))
    for iid in interest_ids[:12]:
        db.add(UserInterest(user_id=user.id, interest_id=iid))
    await db.commit()


async def user_interest_rows(db: AsyncSession, user_id: str) -> list[Interest]:
    result = await db.execute(
        select(Interest)
        .join(UserInterest, UserInterest.interest_id == Interest.id)
        .where(UserInterest.user_id == user_id)
        .order_by(Interest.label)
    )
    return list(result.scalars())


async def user_interest_labels(db: AsyncSession, user_id: str) -> list[str]:
    return [item.label for item in await user_interest_rows(db, user_id)]


async def list_profile_media(db: AsyncSession, user_id: str) -> list[ProfileMedia]:
    result = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == user_id).order_by(ProfileMedia.sort_order, ProfileMedia.created_at)
    )
    return list(result.scalars())


async def add_profile_media(db: AsyncSession, user: User, data: bytes, content_type: str, make_primary: bool) -> ProfileMedia:
    existing = await list_profile_media(db, user.id)
    stored = store_profile_or_post_image(user.id, data, content_type, "profiles")
    for item in existing:
        await db.delete(item)
    media = ProfileMedia(
        user_id=user.id,
        is_primary=True,
        sort_order=0,
        **stored,
    )
    db.add(media)
    await db.commit()
    await db.refresh(media)
    return media


async def set_primary_media(db: AsyncSession, user: User, media_id: str) -> ProfileMedia:
    photos = await list_profile_media(db, user.id)
    target = next((item for item in photos if item.id == media_id), None)
    if not target:
        raise NotFoundError("Photo not found")
    for item in photos:
        item.is_primary = item.id == media_id
    await db.commit()
    await db.refresh(target)
    return target


async def delete_profile_media(db: AsyncSession, user: User, media_id: str) -> None:
    result = await db.execute(select(ProfileMedia).where(ProfileMedia.id == media_id, ProfileMedia.user_id == user.id))
    media = result.scalar_one_or_none()
    if not media:
        raise NotFoundError("Photo not found")
    was_primary = media.is_primary
    await db.delete(media)
    if was_primary:
        remaining = await list_profile_media(db, user.id)
        if remaining:
            remaining[0].is_primary = True
    await db.commit()


async def update_profile(db: AsyncSession, user: User, data: dict) -> User:
    for field in (
        "public_name",
        "identity_type",
        "first_name",
        "last_name",
        "headline",
        "bio",
        "occupation",
        "company",
        "city",
        "gender",
    ):
        if field in data and data[field] is not None:
            setattr(user, field, data[field])
    if user.preferences and data.get("city"):
        user.preferences.city_filter = user.preferences.city_filter or data["city"]
    await db.commit()
    await db.refresh(user)
    return user


def profile_completion(user: User, photo_count: int, interest_count: int) -> tuple[int, list[str]]:
    checks = [
        (bool(user.public_name), "Add a public name"),
        (bool(user.headline), "Add a headline"),
        (bool(user.bio), "Write a short bio"),
        (bool(user.occupation), "Add your occupation"),
        (bool(user.city), "Add your city"),
        (photo_count > 0, "Upload a profile picture"),
        (interest_count > 0, "Choose interests"),
        (bool(user.preferences and user.preferences.intentions), "Choose intentions"),
    ]
    missing = [label for done, label in checks if not done]
    score = round(100 * (len(checks) - len(missing)) / len(checks))
    return score, missing


def _primary_photo(photos: list[ProfileMedia]) -> ProfileMedia | None:
    if not photos:
        return None
    return next((item for item in photos if item.is_primary), photos[0])


def _photo_payload(photo: ProfileMedia) -> dict:
    return {
        "id": photo.id,
        "url": signed_url(photo.storage_key),
        "thumb_url": signed_url(photo.thumb_key or photo.storage_key),
        "is_primary": photo.is_primary,
    }


async def _connection_count(db: AsyncSession, user_id: str) -> int:
    result = await db.execute(
        select(func.count()).select_from(Connection).where(or_(Connection.user_a_id == user_id, Connection.user_b_id == user_id))
    )
    return int(result.scalar_one() or 0)


async def _post_count(db: AsyncSession, user_id: str, kind: PostKind | None = None) -> int:
    stmt = select(func.count()).select_from(Post).where(Post.owner_id == user_id, Post.deleted_at.is_(None))
    if kind:
        stmt = stmt.where(Post.kind == kind)
    result = await db.execute(stmt)
    return int(result.scalar_one() or 0)


async def _pending_request(db: AsyncSession, viewer_id: str, user_id: str) -> ConnectionRequest | None:
    result = await db.execute(
        select(ConnectionRequest).where(
            ConnectionRequest.status == ConnectionRequestStatus.PENDING,
            or_(
                (ConnectionRequest.sender_id == viewer_id) & (ConnectionRequest.receiver_id == user_id),
                (ConnectionRequest.sender_id == user_id) & (ConnectionRequest.receiver_id == viewer_id),
            ),
        )
    )
    return result.scalar_one_or_none()


async def _conversation_id(db: AsyncSession, a: str, b: str) -> str | None:
    left = await db.execute(select(ConversationParticipant.conversation_id).where(ConversationParticipant.user_id == a))
    right = await db.execute(select(ConversationParticipant.conversation_id).where(ConversationParticipant.user_id == b))
    shared = set(left.scalars()) & set(right.scalars())
    if not shared:
        return None
    result = await db.execute(select(Conversation.id).where(Conversation.id.in_(shared)))
    return result.scalars().first()


async def serialize_profile(db: AsyncSession, viewer: User | None, user_id: str) -> dict:
    user = await get_active_user(db, user_id)
    if not user:
        raise NotFoundError("Profile not found")
    if viewer and await is_blocked(db, viewer.id, user.id):
        raise ForbiddenError("Profile is not available")

    photos = await list_profile_media(db, user.id)
    interest_rows = await user_interest_rows(db, user.id)
    interests = [item.label for item in interest_rows]
    is_owner = viewer is not None and viewer.id == user.id
    connected = bool(viewer is not None and not is_owner and await are_connected(db, viewer.id, user.id))
    if user.is_test_bot and not is_owner and (viewer is None or (not viewer.is_admin and not connected)):
        raise NotFoundError("Profile not found")

    share_tg = bool(user.settings and user.settings.telegram_profile_shared)
    primary = _primary_photo(photos)
    visible_photos = photos if (connected or is_owner) else ([primary] if primary else [])
    relationship = "self" if is_owner else "connected" if connected else "none"
    request_id = None
    conversation_id = None
    if viewer and not is_owner:
        if connected:
            conversation_id = await _conversation_id(db, viewer.id, user.id)
        else:
            pending = await _pending_request(db, viewer.id, user.id)
            if pending:
                request_id = pending.id
                relationship = "outgoing" if pending.sender_id == viewer.id else "incoming"

    preview = {
        "id": user.id,
        "public_name": user.public_name,
        "age": user_age(user),
        "headline": user.headline,
        "city": user.city,
        "occupation": user.occupation,
        "intentions": user.preferences.intentions if user.preferences else [],
        "interests": interests,
        "photo_url": signed_url(primary.thumb_key or primary.storage_key) if primary else None,
        "photos": [_photo_payload(p) for p in visible_photos],
        "photo_count": await _post_count(db, user.id, PostKind.PHOTO),
        "text_count": await _post_count(db, user.id, PostKind.TEXT),
        "post_count": await _post_count(db, user.id),
        "connection_count": await _connection_count(db, user.id),
        "posts_locked": not (connected or is_owner),
        "relationship": relationship,
        "request_id": request_id,
        "conversation_id": conversation_id,
        "visibility": "owner" if is_owner else "connected" if connected else "preview",
    }
    if connected or is_owner:
        preview["bio"] = user.bio
        preview["company"] = user.company
        preview["gender"] = user.gender
    if share_tg and (connected or is_owner):
        preview["telegram"] = {
            "username": user.telegram_username,
            "first_name": user.telegram_first_name,
        }
    if is_owner:
        preview["birth_date"] = user.birth_date.isoformat() if user.birth_date else None
        preview["first_name"] = user.first_name
        preview["last_name"] = user.last_name
        preview["identity_type"] = user.identity_type
        preview["interest_ids"] = [item.id for item in interest_rows]
        score, missing = profile_completion(user, len(photos), len(interests))
        preview["completion"] = score
        preview["completion_missing"] = missing
        preview["settings"] = {
            "telegram_profile_shared": share_tg,
            "anonymous_enabled": user.settings.anonymous_enabled if user.settings else True,
            "discovery_availability": user.settings.discovery_availability if user.settings else None,
            "notify_messages": user.settings.notify_messages if user.settings else True,
            "notify_anonymous": user.settings.notify_anonymous if user.settings else True,
            "notify_connection_requests": user.settings.notify_connection_requests if user.settings else True,
        }
    return preview
