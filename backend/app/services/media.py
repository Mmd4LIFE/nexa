from __future__ import annotations

import hashlib
import hmac
import io
import time
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from PIL import Image, ImageOps

from app.core.config import get_settings
from app.core.exceptions import AppError, ForbiddenError, NotFoundError

ALLOWED_MIME = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
MEDIA_ROOT = Path("/data/media")


def ensure_bucket() -> None:
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)


def process_image(data: bytes, content_type: str) -> tuple[bytes, bytes, str, int, int]:
    if content_type not in ALLOWED_MIME and not content_type.startswith("image/"):
        raise AppError("Unsupported image type", 400, "invalid_media")
    try:
        image = Image.open(io.BytesIO(data))
        image = ImageOps.exif_transpose(image)
    except Exception as exc:
        raise AppError("Invalid image file", 400, "invalid_media") from exc

    image = image.convert("RGB")
    image.thumbnail((2048, 2048))
    width, height = image.size

    out = io.BytesIO()
    image.save(out, format="JPEG", quality=85, optimize=True)
    processed = out.getvalue()

    thumb = image.copy()
    thumb.thumbnail((480, 480))
    thumb_buf = io.BytesIO()
    thumb.save(thumb_buf, format="JPEG", quality=80, optimize=True)
    return processed, thumb_buf.getvalue(), "image/jpeg", width, height


def _abs(key: str) -> Path:
    path = (MEDIA_ROOT / key).resolve()
    if not str(path).startswith(str(MEDIA_ROOT.resolve())):
        raise ForbiddenError("Invalid media key")
    return path


def put_object(key: str, data: bytes, content_type: str) -> None:
    path = _abs(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def read_object(key: str) -> bytes:
    path = _abs(key)
    if not path.exists():
        raise NotFoundError("Media not found")
    return path.read_bytes()


def _sign(key: str, exp: int) -> str:
    settings = get_settings()
    msg = f"{key}:{exp}".encode()
    return hmac.new(settings.app_secret_key.encode(), msg, hashlib.sha256).hexdigest()


def signed_url(key: str | None) -> str | None:
    if not key:
        return None
    settings = get_settings()
    exp = int(time.time()) + settings.media_url_ttl_seconds
    sig = _sign(key, exp)
    encoded = quote(key, safe="")
    return f"{settings.public_base_url.rstrip('/')}/api/v1/media/{encoded}?exp={exp}&sig={sig}"


def verify_signature(key: str, exp: int, sig: str) -> None:
    if exp < int(time.time()):
        raise ForbiddenError("Media link expired")
    expected = _sign(key, exp)
    if not hmac.compare_digest(expected, sig):
        raise ForbiddenError("Invalid media signature")


def store_profile_or_post_image(user_id: str, data: bytes, content_type: str, prefix: str) -> dict:
    settings = get_settings()
    if len(data) > settings.max_upload_bytes:
        raise AppError("Image is too large", 400, "file_too_large")
    processed, thumb, mime, width, height = process_image(data, content_type)
    uid = str(uuid4())
    key = f"{prefix}/{user_id}/{uid}.jpg"
    thumb_key = f"{prefix}/{user_id}/{uid}_t.jpg"
    put_object(key, processed, mime)
    put_object(thumb_key, thumb, mime)
    return {
        "storage_key": key,
        "thumb_key": thumb_key,
        "mime_type": mime,
        "width": width,
        "height": height,
    }
