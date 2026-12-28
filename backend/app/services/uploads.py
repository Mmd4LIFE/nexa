from __future__ import annotations

from fastapi import UploadFile

from app.core.exceptions import AppError, RateLimitError
from app.core.limits import MAX_UPLOAD_BYTES, MAX_UPLOAD_READ_CHUNK, MAX_UPLOADS_PER_HOUR
from app.core.redis import rate_limit
from app.core.security import utcnow


async def read_upload(file: UploadFile, max_bytes: int = MAX_UPLOAD_BYTES) -> bytes:
    declared = file.size
    if declared is not None and declared > max_bytes:
        raise AppError("Image is too large (max 5 MB)", 413, "file_too_large")
    buf = bytearray()
    while True:
        chunk = await file.read(MAX_UPLOAD_READ_CHUNK)
        if not chunk:
            break
        if len(buf) + len(chunk) > max_bytes:
            raise AppError("Image is too large (max 5 MB)", 413, "file_too_large")
        buf.extend(chunk)
    if not buf:
        raise AppError("Empty image file", 400, "invalid_media")
    return bytes(buf)


async def enforce_upload_rate(user_id: str) -> None:
    hour = utcnow().strftime("%Y%m%d%H")
    try:
        allowed = await rate_limit(f"rl:upload:{user_id}:{hour}", MAX_UPLOADS_PER_HOUR, 3600)
    except Exception:
        return
    if not allowed:
        raise RateLimitError("Too many uploads this hour")
