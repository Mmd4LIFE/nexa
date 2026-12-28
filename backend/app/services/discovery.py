from __future__ import annotations

import base64
import json
from datetime import date

from geoalchemy2.elements import WKTElement
from geoalchemy2.functions import ST_Distance, ST_DWithin
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.security import utcnow
from app.models.enums import AccountStatus, ConnectionRequestStatus, DiscoveryActionType, DiscoveryAvailability, DiscoveryMode
from app.models.identity import User, UserPreferences, UserSettings
from app.models.social import Connection, ConnectionRequest, DiscoveryAction, ProfileMedia, UserLocation
from app.services.common import skip_cutoff
from app.services.identity import user_age
from app.services.media import signed_url
from app.services.profiles import user_interest_labels


def _encode_cursor(score: float, user_id: str) -> str:
    return base64.urlsafe_b64encode(json.dumps([score, user_id]).encode()).decode()


def _decode_cursor(cursor: str | None) -> tuple[float, str] | None:
    if not cursor:
        return None
    try:
        score, user_id = json.loads(base64.urlsafe_b64decode(cursor.encode()).decode())
        return float(score), str(user_id)
    except Exception:
        return None


async def update_location(db: AsyncSession, user: User, lat: float | None, lng: float | None, city: str | None, mode: DiscoveryMode | None) -> None:
    if lat is not None and (lat < -90 or lat > 90 or lng is None or lng < -180 or lng > 180):
        raise AppError("Invalid coordinates")
    loc_result = await db.execute(select(UserLocation).where(UserLocation.user_id == user.id))
    loc = loc_result.scalar_one_or_none()
    if not loc:
        loc = UserLocation(user_id=user.id)
        db.add(loc)
    if city:
        loc.city = city
        user.city = city
    if lat is not None and lng is not None:
        loc.geom = WKTElement(f"POINT({lng} {lat})", srid=4326)
        loc.updated_at = utcnow()
        if user.settings:
            user.settings.location_sharing_enabled = True
    if mode and user.preferences:
        user.preferences.discovery_mode = mode
        if city:
            user.preferences.city_filter = city
    await db.commit()


async def update_preferences(db: AsyncSession, user: User, data: dict) -> UserPreferences:
    prefs = user.preferences
    for key in ("min_age", "max_age", "max_distance_km", "preferred_genders", "intentions", "discovery_mode", "city_filter"):
        if key in data and data[key] is not None:
            setattr(prefs, key, data[key])
    await db.commit()
    await db.refresh(prefs)
    return prefs


def _age_expr():
    return func.date_part("year", func.age(User.birth_date))


async def discover_people(db: AsyncSession, user: User, cursor: str | None, limit: int = 20) -> dict:
    if not user.onboarding_completed:
        raise AppError("Complete onboarding first", 400, "onboarding_required")
    prefs = user.preferences
    settings = get_settings()
    excluded_ids = {user.id}

    blocked = await db.execute(
        select(func.coalesce(Connection.user_a_id, Connection.user_b_id))
    )
    conn_rows = await db.execute(
        select(Connection).where(or_(Connection.user_a_id == user.id, Connection.user_b_id == user.id))
    )
    for row in conn_rows.scalars():
        excluded_ids.add(row.user_b_id if row.user_a_id == user.id else row.user_a_id)

    from app.models.social import Block

    blocks = await db.execute(
        select(Block).where(or_(Block.blocker_id == user.id, Block.blocked_id == user.id))
    )
    for b in blocks.scalars():
        excluded_ids.add(b.blocked_id if b.blocker_id == user.id else b.blocker_id)

    pending = await db.execute(
        select(ConnectionRequest).where(
            ConnectionRequest.status == ConnectionRequestStatus.PENDING,
            or_(ConnectionRequest.sender_id == user.id, ConnectionRequest.receiver_id == user.id),
        )
    )
    for req in pending.scalars():
        excluded_ids.add(req.receiver_id if req.sender_id == user.id else req.sender_id)

    skipped = await db.execute(
        select(DiscoveryAction.target_id).where(
            DiscoveryAction.actor_id == user.id,
            DiscoveryAction.action == DiscoveryActionType.SKIP,
            DiscoveryAction.created_at >= skip_cutoff(settings.skip_window_hours),
        )
    )
    excluded_ids.update(skipped.scalars())

    my_interests = set(await user_interest_labels(db, user.id))
    my_intentions = set(prefs.intentions or [])

    loc = await db.execute(select(UserLocation).where(UserLocation.user_id == user.id))
    my_loc = loc.scalar_one_or_none()

    distance = None
    query = (
        select(User)
        .options(selectinload(User.settings), selectinload(User.preferences))
        .join(UserSettings, UserSettings.user_id == User.id)
        .join(UserPreferences, UserPreferences.user_id == User.id)
        .where(
            User.id.notin_(excluded_ids),
            User.onboarding_completed.is_(True),
            User.deleted_at.is_(None),
            User.account_status == AccountStatus.ACTIVE,
            UserSettings.discovery_enabled.is_(True),
            UserSettings.discovery_availability == DiscoveryAvailability.ACTIVE,
            User.birth_date.is_not(None),
        )
    )
    if not user.is_admin:
        query = query.where(User.is_test_bot.is_(False))

    today = date.today()
    min_birth = date(today.year - prefs.max_age - 1, today.month, today.day)
    max_birth = date(today.year - prefs.min_age, today.month, today.day)
    query = query.where(User.birth_date <= max_birth, User.birth_date >= min_birth)

    if prefs.preferred_genders:
        query = query.where(or_(User.gender.in_(prefs.preferred_genders), User.gender.is_(None)))

    preferred_city = ((prefs.city_filter or user.city or "").strip() or None)
    if prefs.discovery_mode == DiscoveryMode.GPS and my_loc and my_loc.geom is not None:
        query = query.join(UserLocation, UserLocation.user_id == User.id).where(
            ST_DWithin(UserLocation.geom, my_loc.geom, prefs.max_distance_km * 1000)
        )

    result = await db.execute(query.limit(80))
    candidates = list(result.scalars())

    scored: list[tuple[float, User, float | None, list[str]]] = []
    for other in candidates:
        other_interests = set(await user_interest_labels(db, other.id))
        shared = sorted(my_interests & other_interests)
        other_intentions = set(other.preferences.intentions or [])
        intention_overlap = len(my_intentions & other_intentions)
        completeness = 0.0
        completeness += 0.2 if other.headline else 0
        completeness += 0.2 if other.bio else 0
        completeness += 0.2 if other.occupation else 0
        completeness += 0.2 if other.city else 0
        recency = 0.5
        if other.last_active_at:
            hours = max((utcnow() - other.last_active_at).total_seconds() / 3600, 0)
            recency = max(0.0, 1.0 - hours / (24 * 14))
        dist_km = None
        dist_score = 0.5
        if prefs.discovery_mode == DiscoveryMode.GPS and my_loc and my_loc.geom is not None:
            dres = await db.execute(
                select(ST_Distance(UserLocation.geom, my_loc.geom) / 1000.0).where(UserLocation.user_id == other.id)
            )
            dist_km = dres.scalar()
            if dist_km is not None:
                dist_score = max(0.0, 1.0 - float(dist_km) / max(prefs.max_distance_km, 1))
        elif preferred_city and other.city and other.city.strip().lower() == preferred_city.lower():
            dist_score = 1.0
        elif preferred_city and other.city:
            dist_score = 0.35
        pref_score = 1.0
        other_age = user_age(other)
        if other_age is not None:
            if other_age < prefs.min_age or other_age > prefs.max_age:
                pref_score = 0.0
        shared_score = len(shared) / 4.0 if shared else 0.0
        intent_score = intention_overlap / 4.0
        score = (
            dist_score * 0.35
            + pref_score * 0.25
            + min(shared_score, 1.0) * 0.15
            + completeness * 0.10
            + recency * 0.10
            + min(intent_score, 1.0) * 0.05
        )
        scored.append((score, other, float(dist_km) if dist_km is not None else None, shared))

    scored.sort(key=lambda x: (-x[0], x[1].id))
    decoded = _decode_cursor(cursor)
    if decoded:
        cscore, cid = decoded
        scored = [s for s in scored if (s[0] < cscore) or (s[0] == cscore and s[1].id > cid)]

    page = scored[:limit]
    people = []
    for score, other, dist_km, shared in page:
        photo = await db.execute(
            select(ProfileMedia).where(ProfileMedia.user_id == other.id).order_by(ProfileMedia.is_primary.desc())
        )
        media = photo.scalars().first()
        people.append(
            {
                "id": other.id,
                "public_name": other.public_name,
                "age": user_age(other),
                "headline": other.headline,
                "city": other.city,
                "occupation": other.occupation,
                "intentions": other.preferences.intentions if other.preferences else [],
                "shared_interests": shared,
                "approximate_distance_km": round(dist_km, 1) if dist_km is not None else None,
                "photo_url": signed_url(media.storage_key) if media else None,
            }
        )
    next_cursor = _encode_cursor(page[-1][0], page[-1][1].id) if len(page) == limit else None
    return {"people": people, "next_cursor": next_cursor}


async def record_action(db: AsyncSession, user: User, target_id: str, action: DiscoveryActionType) -> None:
    if user.id == target_id:
        raise AppError("Cannot act on yourself")
    db.add(DiscoveryAction(actor_id=user.id, target_id=target_id, action=action))
    await db.commit()
