from __future__ import annotations

import hashlib
import hmac
import io
import time
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from PIL import Image, ImageFile, ImageOps, UnidentifiedImageError

from app.core.config import get_settings
from app.core.exceptions import AppError, ForbiddenError, NotFoundError
from app.core.limits import (
    JPEG_QUALITY,
    MAX_IMAGE_EDGE,
    MAX_IMAGE_PIXELS,
    MAX_UPLOAD_BYTES,
    THUMB_EDGE,
    THUMB_QUALITY,
)

ImageFile.LOAD_TRUNCATED_IMAGES = False
Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS

ALLOWED_MIME = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP"}
MEDIA_ROOT = Path("/data/media")

def ensure_bucket() -> None:
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)


def sniff_image_mime(data: bytes) -> str | None:
    if len(data) < 12:
        return None
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def process_image(data: bytes, content_type: str) -> tuple[bytes, bytes, str, int, int]:
    if not data:
        raise AppError("Empty image file", 400, "invalid_media")
    if len(data) > MAX_UPLOAD_BYTES:
        raise AppError("Image is too large (max 5 MB)", 413, "file_too_large")

    sniffed = sniff_image_mime(data)
    if not sniffed:
        raise AppError("Unsupported image type. Use JPEG, PNG, or WebP.", 400, "invalid_media")
    declared = (content_type or "").split(";")[0].strip().lower()
    if declared and declared not in ALLOWED_MIME and not declared.startswith("image/"):
        raise AppError("Unsupported image type", 400, "invalid_media")

    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        image = Image.open(io.BytesIO(data))
        image.load()
        image = ImageOps.exif_transpose(image)
    except Image.DecompressionBombError as exc:
        raise AppError("Image dimensions are too large", 400, "invalid_media") from exc
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError) as exc:
        raise AppError("Invalid image file", 400, "invalid_media") from exc

    width, height = image.size
    if width < 1 or height < 1:
        raise AppError("Invalid image file", 400, "invalid_media")
    if width * height > MAX_IMAGE_PIXELS:
        raise AppError("Image dimensions are too large", 400, "invalid_media")

    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    else:
        image = image.convert("RGB")

    image.thumbnail((MAX_IMAGE_EDGE, MAX_IMAGE_EDGE), Image.Resampling.LANCZOS)
    width, height = image.size

    out = io.BytesIO()
    image.save(out, format="JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
    processed = out.getvalue()

    thumb = image.copy()
    thumb.thumbnail((THUMB_EDGE, THUMB_EDGE), Image.Resampling.LANCZOS)
    thumb_buf = io.BytesIO()
    thumb.save(thumb_buf, format="JPEG", quality=THUMB_QUALITY, optimize=True)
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
    return f"/api/v1/media/file?k={encoded}&exp={exp}&sig={sig}"


def verify_signature(key: str, exp: int, sig: str) -> None:
    if exp < int(time.time()):
        raise ForbiddenError("Media link expired")
    expected = _sign(key, exp)
    if not hmac.compare_digest(expected, sig):
        raise ForbiddenError("Invalid media signature")


def store_profile_or_post_image(user_id: str, data: bytes, content_type: str, prefix: str) -> dict:
    if len(data) > MAX_UPLOAD_BYTES:
        raise AppError("Image is too large (max 5 MB)", 413, "file_too_large")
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
