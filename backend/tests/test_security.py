import hashlib
import hmac
import json
import time
from datetime import date
from urllib.parse import urlencode
from uuid import uuid4

import pytest

from app.core.exceptions import UnauthorizedError
from app.core.security import (
    calculate_age,
    canonical_pair,
    hash_token,
    parse_dev_identity,
    sign_dev_identity,
    validate_telegram_init_data,
)


def _signed_init_data(bot_token: str, user: dict, auth_date: int | None = None) -> str:
    payload = {
        "auth_date": str(auth_date or int(time.time())),
        "query_id": "AAE",
        "user": json.dumps(user, separators=(",", ":")),
    }
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(payload.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    payload["hash"] = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
    return urlencode(payload)


def test_valid_telegram_signature():
    token = "123456:ABC"
    raw = _signed_init_data(token, {"id": 42, "first_name": "Ada"})
    result = validate_telegram_init_data(raw, token, max_age=3600)
    assert result["user"]["id"] == 42


def test_invalid_telegram_signature():
    token = "123456:ABC"
    raw = _signed_init_data(token, {"id": 42, "first_name": "Ada"})
    with pytest.raises(UnauthorizedError):
        validate_telegram_init_data(raw, "wrong-token", max_age=3600)


def test_expired_init_data():
    token = "123456:ABC"
    raw = _signed_init_data(token, {"id": 42, "first_name": "Ada"}, auth_date=int(time.time()) - 10_000)
    with pytest.raises(UnauthorizedError):
        validate_telegram_init_data(raw, token, max_age=60)


def test_age_calculation_and_underage():
    today = date(2026, 12, 28)
    assert calculate_age(date(2000, 1, 1), today) == 26
    assert calculate_age(date(2008, 12, 29), today) == 17
    assert calculate_age(date(2008, 12, 28), today) == 18


def test_canonical_pair_is_stable():
    a = uuid4()
    b = uuid4()
    assert canonical_pair(a, b) == canonical_pair(b, a)
    assert canonical_pair(a, a) == (a, a)


def test_dev_identity_roundtrip():
    signed = sign_dev_identity(99, "secret")
    assert parse_dev_identity(signed, "secret") == 99
    with pytest.raises(UnauthorizedError):
        parse_dev_identity(signed, "other")


def test_token_hash_is_sha256():
    assert hash_token("abc") == hashlib.sha256(b"abc").hexdigest()
