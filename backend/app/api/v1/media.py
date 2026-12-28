from fastapi import APIRouter, Query
from fastapi.responses import Response

from app.core.limits import MAX_MEDIA_KEY
from app.services.media import read_object, verify_signature

router = APIRouter()


@router.get("/file")
async def get_media(
    k: str = Query(..., max_length=MAX_MEDIA_KEY),
    exp: int = Query(...),
    sig: str = Query(..., max_length=128),
):
    verify_signature(k, exp, sig)
    data = read_object(k)
    return Response(
        content=data,
        media_type="image/jpeg",
        headers={"Cache-Control": "private, max-age=86400"},
    )
