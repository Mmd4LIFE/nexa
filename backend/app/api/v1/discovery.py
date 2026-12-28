from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_onboarded
from app.db.session import get_db
from app.models.enums import DiscoveryActionType, DiscoveryMode
from app.models.identity import User
from app.services.discovery import discover_people, record_action, update_location, update_preferences

router = APIRouter()


class LocationIn(BaseModel):
    lat: float | None = None
    lng: float | None = None
    city: str | None = None
    mode: DiscoveryMode | None = None


class PreferencesIn(BaseModel):
    min_age: int | None = None
    max_age: int | None = None
    max_distance_km: int | None = None
    preferred_genders: list[str] | None = None
    intentions: list[str] | None = None
    discovery_mode: DiscoveryMode | None = None
    city_filter: str | None = None


class ActionIn(BaseModel):
    target_id: str
    action: DiscoveryActionType


@router.get("/people")
async def people(
    cursor: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    return await discover_people(db, user, cursor)


@router.post("/actions")
async def actions(
    payload: ActionIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await record_action(db, user, payload.target_id, payload.action)
    return {"ok": True}


@router.get("/preferences")
async def get_prefs(user: User = Depends(require_onboarded)):
    p = user.preferences
    return {
        "min_age": p.min_age,
        "max_age": p.max_age,
        "max_distance_km": p.max_distance_km,
        "preferred_genders": p.preferred_genders,
        "intentions": p.intentions,
        "discovery_mode": p.discovery_mode,
        "city_filter": p.city_filter,
    }


@router.put("/preferences")
async def put_prefs(
    payload: PreferencesIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    prefs = await update_preferences(db, user, payload.model_dump(exclude_unset=True))
    return {
        "min_age": prefs.min_age,
        "max_age": prefs.max_age,
        "max_distance_km": prefs.max_distance_km,
        "preferred_genders": prefs.preferred_genders,
        "intentions": prefs.intentions,
        "discovery_mode": prefs.discovery_mode,
        "city_filter": prefs.city_filter,
    }


@router.put("/location")
async def put_location(
    payload: LocationIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_onboarded),
):
    await update_location(db, user, payload.lat, payload.lng, payload.city, payload.mode)
    return {"ok": True}
