import hashlib
import hmac
import json
import secrets
import time
from datetime import date, datetime, timezone
from typing import Any
from urllib.parse import parse_qsl
from uuid import UUID

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def new_token(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def calculate_age(birth_date: date, today: date | None = None) -> int:
    today = today or date.today()
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years


def canonical_pair(a: UUID, b: UUID) -> tuple[UUID, UUID]:
    return (a, b) if a.hex < b.hex else (b, a)


def validate_telegram_init_data(init_data: str, bot_token: str, max_age: int) -> dict[str, Any]:
    if not init_data or len(init_data) > 16_384:
        raise UnauthorizedError("Missing or oversized Telegram init data")
    if not bot_token:
        raise UnauthorizedError("Telegram bot token is not configured")

    try:
        pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
    except ValueError as exc:
        raise UnauthorizedError("Malformed Telegram init data") from exc

    if len({k for k, _ in pairs}) != len(pairs):
        raise UnauthorizedError("Duplicate init data field")

    values = dict(pairs)
    received_hash = values.pop("hash", None)
    if not received_hash:
        raise UnauthorizedError("Missing Telegram hash")

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(values.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calculated = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated, received_hash):
        raise UnauthorizedError("Invalid Telegram signature")

    try:
        auth_date = int(values["auth_date"])
    except (KeyError, ValueError) as exc:
        raise UnauthorizedError("Missing auth_date") from exc

    now = int(time.time())
    if auth_date <= 0 or auth_date < now - max_age or auth_date > now + 60:
        raise UnauthorizedError("Telegram init data expired")

    user_raw = values.get("user")
    if not user_raw:
        raise UnauthorizedError("Telegram user is required")
    try:
        user = json.loads(user_raw)
    except json.JSONDecodeError as exc:
        raise UnauthorizedError("Malformed Telegram user") from exc
    if not isinstance(user, dict) or "id" not in user:
        raise UnauthorizedError("Telegram user id is required")

    return {
        "auth_date": auth_date,
        "query_id": values.get("query_id"),
        "user": user,
        "start_param": values.get("start_param"),
    }


def sign_dev_identity(telegram_user_id: int, secret: str) -> str:
    payload = str(telegram_user_id)
    sig = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def parse_dev_identity(token: str, secret: str) -> int:
    try:
        payload, sig = token.split(".", 1)
        expected = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            raise ValueError("bad sig")
        return int(payload)
    except Exception as exc:
        raise UnauthorizedError("Invalid development identity") from exc


def get_session_cookie_kwargs() -> dict[str, Any]:
    settings = get_settings()
    return {
        "key": settings.session_cookie_name,
        "httponly": True,
        "samesite": "lax",
        "secure": settings.session_cookie_secure or settings.is_production,
        "max_age": settings.session_ttl_seconds,
        "path": "/",
    }
