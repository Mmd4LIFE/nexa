from fastapi import APIRouter, Depends, File, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_optional_user, require_onboarded
from app.core.limits import MAX_BIO, MAX_CITY, MAX_COMPANY, MAX_HEADLINE, MAX_INTERESTS, MAX_OCCUPATION, MAX_PERSON_NAME, MAX_PUBLIC_NAME
from app.db.session import get_db
from app.models.enums import DiscoveryAvailability, Gender, IdentityType
from app.models.identity import User
from app.services.uploads import enforce_upload_rate, read_upload
from app.services.identity import serialize_me, update_settings
from app.services.media import signed_url
from app.services.profiles import (
    add_profile_media,
    delete_profile_media,
    list_interests,
    serialize_profile,
    set_primary_media,
    set_user_interests,
    update_profile,
)

router = APIRouter()


class ProfilePatch(BaseModel):
    public_name: str | None = Field(default=None, max_length=MAX_PUBLIC_NAME)
    identity_type: IdentityType | None = None
    first_name: str | None = Field(default=None, max_length=MAX_PERSON_NAME)
    last_name: str | None = Field(default=None, max_length=MAX_PERSON_NAME)
    headline: str | None = Field(default=None, max_length=MAX_HEADLINE)
    bio: str | None = Field(default=None, max_length=MAX_BIO)
    occupation: str | None = Field(default=None, max_length=MAX_OCCUPATION)
    company: str | None = Field(default=None, max_length=MAX_COMPANY)
    city: str | None = Field(default=None, max_length=MAX_CITY)
    gender: Gender | None = None


class InterestsIn(BaseModel):
    interest_ids: list[str] = Field(max_length=MAX_INTERESTS)


class SettingsIn(BaseModel):
    discovery_enabled: bool | None = None
    anonymous_enabled: bool | None = None
    telegram_profile_shared: bool | None = None
    location_sharing_enabled: bool | None = None
    discovery_availability: DiscoveryAvailability | None = None
    notify_connection_requests: bool | None = None
    notify_messages: bool | None = None
    notify_anonymous: bool | None = None
    notify_posts: bool | None = None


@router.get("/interests")
async def interests(db: AsyncSession = Depends(get_db)):
    items = await list_interests(db)
    return {"interests": [{"id": i.id, "slug": i.slug, "label": i.label} for i in items]}


@router.get("/me")
async def my_profile(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await serialize_profile(db, user, user.id)


@router.patch("/me")
async def patch_me(
    payload: ProfilePatch,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await update_profile(db, user, payload.model_dump(exclude_unset=True))
    return await serialize_me(db, user)


@router.put("/me/interests")
async def put_interests(
    payload: InterestsIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await set_user_interests(db, user, payload.interest_ids)
    return {"ok": True}


@router.patch("/me/settings")
async def patch_settings(
    payload: SettingsIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    user = await update_settings(db, user, payload.model_dump(exclude_unset=True))
    return await serialize_me(db, user)


@router.post("/media")
async def upload_media(
    file: UploadFile = File(...),
    make_primary: bool = False,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await enforce_upload_rate(user.id)
    data = await read_upload(file)
    media = await add_profile_media(db, user, data, file.content_type or "image/jpeg", make_primary=make_primary)
    return {
        "id": media.id,
        "url": signed_url(media.storage_key),
        "thumb_url": signed_url(media.thumb_key),
        "is_primary": media.is_primary,
    }


@router.post("/media/{media_id}/primary")
async def make_primary(
    media_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    media = await set_primary_media(db, user, media_id)
    return {
        "id": media.id,
        "url": signed_url(media.storage_key),
        "thumb_url": signed_url(media.thumb_key),
        "is_primary": media.is_primary,
    }


@router.delete("/media/{media_id}")
async def remove_media(
    media_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await delete_profile_media(db, user, media_id)
    return {"ok": True}


@router.get("/{user_id}")
async def public_profile(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    viewer: User | None = Depends(get_optional_user),
):
    return await serialize_profile(db, viewer, user_id)
