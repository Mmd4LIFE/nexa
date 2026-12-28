from __future__ import annotations

from datetime import timedelta

from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.exceptions import AppError, ForbiddenError, UnauthorizedError
from app.core.security import (
    calculate_age,
    hash_token,
    new_token,
    parse_dev_identity,
    utcnow,
    validate_telegram_init_data,
)
from app.models.enums import AccountStatus, DiscoveryAvailability, DiscoveryMode
from app.models.identity import Session, User, UserPreferences, UserSettings
from app.models.social import AnonymousLink, AuditLog
from app.services.media import signed_url
from app.models.social import ProfileMedia

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def _load_user(db: AsyncSession, user: User) -> User:
    result = await db.execute(
        select(User)
        .options(selectinload(User.settings), selectinload(User.preferences))
        .where(User.id == user.id)
    )
    return result.scalar_one()


async def authenticate_telegram(db: AsyncSession, init_data: str, user_agent: str | None) -> tuple[User, str]:
    settings = get_settings()
    payload = validate_telegram_init_data(
        init_data, settings.telegram_bot_token, settings.init_data_max_age_seconds
    )
    tg = payload["user"]
    return await upsert_telegram_user(
        db,
        telegram_user_id=int(tg["id"]),
        telegram_username=tg.get("username"),
        telegram_first_name=tg.get("first_name"),
        telegram_last_name=tg.get("last_name"),
        telegram_photo_url=tg.get("photo_url"),
        user_agent=user_agent,
    )


async def authenticate_dev(db: AsyncSession, token: str, user_agent: str | None) -> tuple[User, str]:
    settings = get_settings()
    if not settings.dev_auth_enabled or settings.is_production:
        raise ForbiddenError("Development authentication is disabled")
    telegram_user_id = parse_dev_identity(token, settings.dev_auth_secret)
    return await upsert_telegram_user(
        db,
        telegram_user_id=telegram_user_id,
        telegram_username=f"dev{telegram_user_id}",
        telegram_first_name="Dev",
        telegram_last_name=str(telegram_user_id),
        telegram_photo_url=None,
        user_agent=user_agent,
    )


async def upsert_telegram_user(
    db: AsyncSession,
    telegram_user_id: int,
    telegram_username: str | None,
    telegram_first_name: str | None,
    telegram_last_name: str | None,
    telegram_photo_url: str | None,
    user_agent: str | None,
) -> tuple[User, str]:
    result = await db.execute(select(User).where(User.telegram_user_id == telegram_user_id))
    user = result.scalar_one_or_none()
    if user and user.account_status in {AccountStatus.BANNED, AccountStatus.DELETED}:
        raise ForbiddenError("This account is not allowed to sign in")

    if not user:
        user = User(
            telegram_user_id=telegram_user_id,
            telegram_username=telegram_username,
            telegram_first_name=telegram_first_name,
            telegram_last_name=telegram_last_name,
            telegram_photo_url=telegram_photo_url,
            last_active_at=utcnow(),
        )
        db.add(user)
        await db.flush()
        db.add(UserSettings(user_id=user.id))
        db.add(
            UserPreferences(
                user_id=user.id,
                discovery_mode=DiscoveryMode.CITY,
                intentions=[],
                preferred_genders=[],
            )
        )
        raw_link = new_token()
        db.add(AnonymousLink(user_id=user.id, public_token=raw_link, token_hash=hash_token(raw_link), is_active=True))
    else:
        user.telegram_username = telegram_username
        user.telegram_first_name = telegram_first_name
        user.telegram_last_name = telegram_last_name
        user.telegram_photo_url = telegram_photo_url
        user.last_active_at = utcnow()

    raw = new_token()
    session = Session(
        user_id=user.id,
        token_hash=hash_token(raw),
        user_agent=user_agent,
        expires_at=utcnow() + timedelta(seconds=get_settings().session_ttl_seconds),
    )
    db.add(session)
    await db.commit()
    user = await _load_user(db, user)
    return user, raw


async def get_user_by_session(db: AsyncSession, raw_token: str | None) -> User | None:
    if not raw_token:
        return None
    result = await db.execute(
        select(Session).where(
            Session.token_hash == hash_token(raw_token),
            Session.revoked_at.is_(None),
            Session.expires_at > utcnow(),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        return None
    user_result = await db.execute(
        select(User)
        .options(selectinload(User.settings), selectinload(User.preferences))
        .where(User.id == session.user_id, User.deleted_at.is_(None))
    )
    user = user_result.scalar_one_or_none()
    if not user or user.account_status in {AccountStatus.BANNED, AccountStatus.DELETED}:
        return None
    user.last_active_at = utcnow()
    return user


async def revoke_session(db: AsyncSession, raw_token: str | None) -> None:
    if not raw_token:
        return
    result = await db.execute(select(Session).where(Session.token_hash == hash_token(raw_token)))
    session = result.scalar_one_or_none()
    if session and not session.revoked_at:
        session.revoked_at = utcnow()
        await db.commit()


async def complete_onboarding(db: AsyncSession, user: User, data: dict) -> User:
    from datetime import date

    birth = data["birth_date"]
    if isinstance(birth, str):
        birth = date.fromisoformat(birth)
    age = calculate_age(birth)
    if age < 18:
        raise AppError("You must be at least 18 years old", 400, "underage")

    def _clean(value: str | None, limit: int) -> str | None:
        if value is None:
            return None
        text = value.strip()[:limit]
        return text or None

    user.identity_type = data["identity_type"]
    user.public_name = data["public_name"].strip()[:80]
    user.first_name = _clean(data.get("first_name"), 80)
    user.last_name = _clean(data.get("last_name"), 80)
    user.birth_date = birth
    user.gender = data.get("gender")
    user.headline = _clean(data.get("headline"), 140)
    user.occupation = _clean(data.get("occupation"), 140)
    user.city = _clean(data.get("city"), 120)
    user.bio = _clean(data.get("bio"), 1500)
    user.age_confirmed_at = utcnow()
    user.terms_accepted_at = utcnow()
    user.onboarding_completed = True
    user.account_status = AccountStatus.ACTIVE

    prefs = user.preferences
    prefs.intentions = data.get("intentions") or []
    prefs.min_age = data.get("min_age") or 18
    prefs.max_age = data.get("max_age") or 99
    prefs.max_distance_km = data.get("max_distance_km") or 50
    prefs.preferred_genders = data.get("preferred_genders") or []
    prefs.discovery_mode = data.get("discovery_mode") or DiscoveryMode.CITY
    prefs.city_filter = data.get("city") or user.city

    settings = user.settings
    settings.discovery_enabled = True
    settings.discovery_availability = DiscoveryAvailability.ACTIVE

    await db.commit()
    return await _load_user(db, user)


def user_age(user: User) -> int | None:
    if not user.birth_date:
        return None
    return calculate_age(user.birth_date)


async def serialize_me(db: AsyncSession, user: User) -> dict:
    primary = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == user.id, ProfileMedia.is_primary.is_(True))
    )
    photo = primary.scalar_one_or_none()
    return {
        "id": user.id,
        "public_name": user.public_name,
        "identity_type": user.identity_type,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "birth_date": user.birth_date.isoformat() if user.birth_date else None,
        "age": user_age(user),
        "gender": user.gender,
        "headline": user.headline,
        "bio": user.bio,
        "occupation": user.occupation,
        "company": user.company,
        "city": user.city,
        "account_status": user.account_status,
        "onboarding_completed": user.onboarding_completed,
        "settings": {
            "discovery_enabled": user.settings.discovery_enabled if user.settings else True,
            "anonymous_enabled": user.settings.anonymous_enabled if user.settings else True,
            "telegram_profile_shared": user.settings.telegram_profile_shared if user.settings else False,
            "location_sharing_enabled": user.settings.location_sharing_enabled if user.settings else False,
            "discovery_availability": user.settings.discovery_availability if user.settings else DiscoveryAvailability.ACTIVE,
            "notify_connection_requests": user.settings.notify_connection_requests if user.settings else True,
            "notify_messages": user.settings.notify_messages if user.settings else True,
            "notify_anonymous": user.settings.notify_anonymous if user.settings else True,
            "notify_posts": user.settings.notify_posts if user.settings else True,
        },
        "preferences": {
            "min_age": user.preferences.min_age if user.preferences else 18,
            "max_age": user.preferences.max_age if user.preferences else 99,
            "max_distance_km": user.preferences.max_distance_km if user.preferences else 50,
            "preferred_genders": user.preferences.preferred_genders if user.preferences else [],
            "intentions": user.preferences.intentions if user.preferences else [],
            "discovery_mode": user.preferences.discovery_mode if user.preferences else DiscoveryMode.CITY,
            "city_filter": user.preferences.city_filter if user.preferences else user.city,
        },
        "photo_url": signed_url(photo.thumb_key or photo.storage_key) if photo else None,
        "is_admin": bool(user.is_admin),
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


async def update_settings(db: AsyncSession, user: User, data: dict) -> User:
    settings = user.settings
    for key in (
        "discovery_enabled",
        "anonymous_enabled",
        "telegram_profile_shared",
        "location_sharing_enabled",
        "notify_connection_requests",
        "notify_messages",
        "notify_anonymous",
        "notify_posts",
    ):
        if key in data and data[key] is not None:
            setattr(settings, key, data[key])
    if data.get("discovery_availability"):
        settings.discovery_availability = data["discovery_availability"]
        if settings.discovery_availability != DiscoveryAvailability.ACTIVE:
            settings.discovery_enabled = False
        else:
            settings.discovery_enabled = True
    await db.commit()
    return await _load_user(db, user)


async def delete_account(db: AsyncSession, user: User) -> None:
    user.account_status = AccountStatus.DELETED
    user.deleted_at = utcnow()
    user.telegram_username = None
    user.telegram_first_name = None
    user.telegram_last_name = None
    user.telegram_photo_url = None
    user.public_name = "Deleted account"
    user.bio = None
    result = await db.execute(select(Session).where(Session.user_id == user.id, Session.revoked_at.is_(None)))
    for session in result.scalars():
        session.revoked_at = utcnow()
    await db.commit()


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


async def write_audit(db: AsyncSession, admin_id: str | None, action: str, target_type: str | None, target_id: str | None, details: str | None = None) -> None:
    db.add(
        AuditLog(
            admin_id=admin_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            details=details,
        )
    )
