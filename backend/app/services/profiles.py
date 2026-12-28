from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError, ForbiddenError, NotFoundError
from app.core.limits import MAX_PROFILE_PHOTOS
from app.models.identity import Interest, User, UserInterest
from app.models.social import ProfileMedia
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


async def user_interest_labels(db: AsyncSession, user_id: str) -> list[str]:
    result = await db.execute(
        select(Interest.label)
        .join(UserInterest, UserInterest.interest_id == Interest.id)
        .where(UserInterest.user_id == user_id)
    )
    return list(result.scalars())


async def list_profile_media(db: AsyncSession, user_id: str) -> list[ProfileMedia]:
    result = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == user_id).order_by(ProfileMedia.sort_order, ProfileMedia.created_at)
    )
    return list(result.scalars())


async def add_profile_media(db: AsyncSession, user: User, data: bytes, content_type: str, make_primary: bool) -> ProfileMedia:
    existing = await list_profile_media(db, user.id)
    if len(existing) >= MAX_PROFILE_PHOTOS:
        raise AppError("You already have the maximum number of photos", 400, "too_many_photos")
    stored = store_profile_or_post_image(user.id, data, content_type, "profiles")
    if make_primary or not existing:
        for item in existing:
            item.is_primary = False
    media = ProfileMedia(
        user_id=user.id,
        is_primary=make_primary or not existing,
        sort_order=len(existing),
        **stored,
    )
    db.add(media)
    await db.commit()
    await db.refresh(media)
    return media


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


def profile_completion(user: User, photo_count: int, interest_count: int) -> int:
    checks = [
        bool(user.public_name),
        bool(user.headline),
        bool(user.bio),
        bool(user.occupation),
        bool(user.city),
        bool(user.gender),
        photo_count > 0,
        interest_count > 0,
        bool(user.preferences and user.preferences.intentions),
    ]
    return round(100 * sum(1 for c in checks if c) / len(checks))


async def serialize_profile(db: AsyncSession, viewer: User | None, user_id: str) -> dict:
    user = await get_active_user(db, user_id)
    if not user:
        raise NotFoundError("Profile not found")
    if user.is_test_bot and (viewer is None or not viewer.is_admin):
        raise NotFoundError("Profile not found")
    if viewer and await is_blocked(db, viewer.id, user.id):
        raise ForbiddenError("Profile is not available")

    photos = await list_profile_media(db, user.id)
    interests = await user_interest_labels(db, user.id)
    is_owner = viewer is not None and viewer.id == user.id
    connected = is_owner or (viewer is not None and await are_connected(db, viewer.id, user.id))
    share_tg = user.settings and user.settings.telegram_profile_shared

    preview = {
        "id": user.id,
        "public_name": user.public_name,
        "age": user_age(user),
        "headline": user.headline,
        "city": user.city,
        "occupation": user.occupation,
        "intentions": user.preferences.intentions if user.preferences else [],
        "interests": interests,
        "photo_url": signed_url(photos[0].storage_key) if photos else None,
        "photos": [
            {
                "id": p.id,
                "url": signed_url(p.storage_key),
                "thumb_url": signed_url(p.thumb_key),
                "is_primary": p.is_primary,
            }
            for p in photos
        ]
        if connected or is_owner
        else (
            [
                {
                    "id": photos[0].id,
                    "url": signed_url(photos[0].storage_key),
                    "thumb_url": signed_url(photos[0].thumb_key),
                    "is_primary": True,
                }
            ]
            if photos
            else []
        ),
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
        preview["completion"] = profile_completion(user, len(photos), len(interests))
        preview["settings"] = {
            "telegram_profile_shared": share_tg,
            "discovery_availability": user.settings.discovery_availability if user.settings else None,
        }
    return preview
