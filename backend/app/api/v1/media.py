from urllib.parse import unquote

from fastapi import APIRouter, Query
from fastapi.responses import Response

from app.services.media import read_object, verify_signature

router = APIRouter()


@router.get("/{key:path}")
async def get_media(key: str, exp: int = Query(...), sig: str = Query(...)):
    key = unquote(key)
    verify_signature(key, exp, sig)
    data = read_object(key)
    return Response(content=data, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=60"})
