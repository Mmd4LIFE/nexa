from __future__ import annotations

import json
from collections import defaultdict

from fastapi import WebSocket

from app.core.redis import get_redis

_local: dict[str, set[WebSocket]] = defaultdict(set)


async def register(user_id: str, ws: WebSocket) -> None:
    _local[user_id].add(ws)


async def unregister(user_id: str, ws: WebSocket) -> None:
    _local[user_id].discard(ws)


async def publish_event(user_id: str, payload: dict) -> None:
    message = json.dumps(payload)
    for ws in list(_local.get(user_id, [])):
        try:
            await ws.send_text(message)
        except Exception:
            _local[user_id].discard(ws)
    try:
        await get_redis().publish(f"nexa:ws:{user_id}", message)
    except Exception:
        pass


async def typing(user_id: str, conversation_id: str, to_user_id: str) -> None:
    await publish_event(to_user_id, {"type": "typing", "conversation_id": conversation_id, "user_id": user_id})
