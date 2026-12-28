from datetime import date

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.security import get_session_cookie_kwargs, sign_dev_identity
from app.core.config import get_settings
from app.db.session import get_db
from app.models.enums import DiscoveryMode, Gender, IdentityType
from app.models.identity import User
from app.services.identity import (
    authenticate_dev,
    authenticate_telegram,
    complete_onboarding,
    revoke_session,
    serialize_me,
)

router = APIRouter()


class TelegramAuthIn(BaseModel):
    init_data: str


class DevAuthIn(BaseModel):
    telegram_user_id: int


class OnboardingIn(BaseModel):
    identity_type: IdentityType
    public_name: str = Field(min_length=2, max_length=80)
    first_name: str | None = None
    last_name: str | None = None
    birth_date: date
    gender: Gender | None = None
    headline: str | None = Field(default=None, max_length=140)
    occupation: str | None = Field(default=None, max_length=140)
    city: str | None = Field(default=None, max_length=120)
    bio: str | None = Field(default=None, max_length=1500)
    intentions: list[str] = Field(default_factory=list)
    min_age: int = 18
    max_age: int = 99
    max_distance_km: int = 50
    preferred_genders: list[str] = Field(default_factory=list)
    discovery_mode: DiscoveryMode = DiscoveryMode.CITY


def _set_session(response: Response, token: str) -> None:
    kwargs = get_session_cookie_kwargs()
    response.set_cookie(value=token, **kwargs)


@router.post("/telegram")
async def telegram_auth(
    payload: TelegramAuthIn,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    user, token = await authenticate_telegram(db, payload.init_data, request.headers.get("user-agent"))
    _set_session(response, token)
    return {"token": token, "user": await serialize_me(db, user)}


@router.post("/dev")
async def dev_auth(
    payload: DevAuthIn,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    settings = get_settings()
    signed = sign_dev_identity(payload.telegram_user_id, settings.dev_auth_secret)
    user, token = await authenticate_dev(db, signed, request.headers.get("user-agent"))
    _set_session(response, token)
    return {"token": token, "user": await serialize_me(db, user)}


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    token = None
    auth = request.headers.get("authorization")
    if auth and auth.lower().startswith("bearer "):
        token = auth.split(" ", 1)[1]
    else:
        token = request.cookies.get(get_settings().session_cookie_name)
    await revoke_session(db, token)
    response.delete_cookie(get_settings().session_cookie_name, path="/")
    return {"ok": True}


@router.get("/me")
async def me(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await serialize_me(db, user)


@router.post("/onboarding")
async def onboarding(
    payload: OnboardingIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    user = await complete_onboarding(db, user, payload.model_dump())
    return await serialize_me(db, user)
