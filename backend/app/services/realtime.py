from __future__ import annotations

import asyncio
import json
from collections import defaultdict

from fastapi import WebSocket
from redis.asyncio import Redis

from app.core.config import get_settings

_local: dict[str, set[WebSocket]] = defaultdict(set)
_relay_task: asyncio.Task | None = None


async def register(user_id: str, ws: WebSocket) -> None:
    _local[user_id].add(ws)


async def unregister(user_id: str, ws: WebSocket) -> None:
    _local[user_id].discard(ws)


async def publish_event(user_id: str, payload: dict) -> None:
    message = json.dumps(payload)
    client = Redis.from_url(get_settings().redis_url, decode_responses=True)
    try:
        await client.publish(f"nexa:ws:{user_id}", message)
    except Exception:
        await _fanout(user_id, message)
    finally:
        await client.aclose()


async def _fanout(user_id: str, message: str) -> None:
    for ws in list(_local.get(user_id, [])):
        try:
            await ws.send_text(message)
        except Exception:
            _local[user_id].discard(ws)


async def typing(user_id: str, conversation_id: str, to_user_id: str) -> None:
    await publish_event(to_user_id, {"type": "typing", "conversation_id": conversation_id, "user_id": user_id})


async def start_ws_relay() -> None:
    global _relay_task
    if _relay_task and not _relay_task.done():
        return

    async def loop() -> None:
        r = Redis.from_url(get_settings().redis_url, decode_responses=True)
        pubsub = r.pubsub()
        await pubsub.psubscribe("nexa:ws:*")
        try:
            async for msg in pubsub.listen():
                if msg.get("type") != "pmessage":
                    continue
                channel = str(msg.get("channel") or "")
                user_id = channel.rsplit(":", 1)[-1]
                data = msg.get("data")
                if not user_id or data is None:
                    continue
                await _fanout(user_id, data if isinstance(data, str) else data.decode())
        finally:
            await pubsub.aclose()
            await r.aclose()

    _relay_task = asyncio.create_task(loop())


async def stop_ws_relay() -> None:
    global _relay_task
    if _relay_task:
        _relay_task.cancel()
        _relay_task = None
