from fastapi import Cookie, Depends, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.db.session import get_db
from app.models.identity import User
from app.models.social import AdminUser
from app.services.admin import get_admin_by_token
from app.services.identity import get_user_by_session


def _extract_token(
    authorization: str | None,
    cookie_token: str | None,
) -> str | None:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    return cookie_token


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    authorization: str | None = Header(default=None),
    cookie_token: str | None = Cookie(default=None, alias=get_settings().session_cookie_name),
) -> User:
    token = _extract_token(authorization, cookie_token)
    user = await get_user_by_session(db, token)
    if not user:
        raise UnauthorizedError()
    return user


async def get_optional_user(
    db: AsyncSession = Depends(get_db),
    authorization: str | None = Header(default=None),
    cookie_token: str | None = Cookie(default=None, alias=get_settings().session_cookie_name),
) -> User | None:
    token = _extract_token(authorization, cookie_token)
    return await get_user_by_session(db, token)


async def require_onboarded(user: User = Depends(get_current_user)) -> User:
    if not user.onboarding_completed:
        raise ForbiddenError("Complete onboarding first")
    return user


async def get_current_admin(
    db: AsyncSession = Depends(get_db),
    authorization: str | None = Header(default=None),
    x_admin_token: str | None = Header(default=None, alias="X-Admin-Token"),
) -> AdminUser:
    token = x_admin_token
    if not token:
        token = _extract_token(authorization, None)
    admin = await get_admin_by_token(db, token)
    if not admin:
        raise UnauthorizedError("Admin authentication required")
    return admin
