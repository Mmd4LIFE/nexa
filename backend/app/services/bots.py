from __future__ import annotations

import asyncio
import logging

import httpx
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.models.identity import User
from app.models.social import Message
from app.services.bot_personas import FALLBACKS, frame_for
from app.services.realtime import publish_event

MAX_CONTEXT = 16
MAX_REPLY_CHARS = 420
log = logging.getLogger("nexa.bots")


async def maybe_queue_bot_reply(conversation_id: str, bot_user_id: str, trigger_message_id: str) -> None:
    settings = get_settings()
    if not settings.openai_api_key:
        log.warning("openai key missing; bot will not reply")
        return
    asyncio.create_task(_run_bot_reply_safe(conversation_id, bot_user_id, trigger_message_id))


async def _run_bot_reply_safe(conversation_id: str, bot_user_id: str, trigger_message_id: str) -> None:
    try:
        await run_bot_reply(conversation_id, bot_user_id, trigger_message_id)
    except Exception:
        log.exception("bot reply failed conversation=%s", conversation_id)


async def run_bot_reply(conversation_id: str, bot_user_id: str, trigger_message_id: str) -> None:
    settings = get_settings()
    if not settings.openai_api_key:
        return

    engine = create_async_engine(settings.database_url, pool_pre_ping=True, pool_size=1, max_overflow=0)
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        marker = f"bot:last:{conversation_id}"
        await redis.set(marker, trigger_message_id, ex=120)
        await asyncio.sleep(1.4)
        if await redis.get(marker) != trigger_message_id:
            return
        hour_key = f"bot:hour:{conversation_id}"
        n = await redis.incr(hour_key)
        if n == 1:
            await redis.expire(hour_key, 3600)
        if n > 40:
            return

        async with session_factory() as db:
            bot = await db.get(User, bot_user_id)
            if not bot or not bot.is_test_bot:
                return
            history = await db.execute(
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.created_at.desc())
                .limit(MAX_CONTEXT)
            )
            messages = list(history.scalars())
            messages.reverse()
            if not messages:
                return
            latest = messages[-1]
            if latest.sender_id == bot.id:
                return

            human = await db.get(User, latest.sender_id)
            await publish_event(
                latest.sender_id,
                {"type": "typing", "conversation_id": conversation_id, "user_id": bot.id},
            )

            reply = await _complete(
                frame_for(bot.telegram_user_id, bot.public_name or "Someone", bot.headline, bot.bio),
                human.public_name if human else "them",
                messages,
                bot.id,
            )
            if not reply:
                reply = FALLBACKS.get(bot.telegram_user_id, "hm, say that again?")
            reply = reply.strip()[:MAX_REPLY_CHARS]
            if not reply:
                return

            from app.services.messaging import send_bot_message

            bot = (
                await db.execute(
                    select(User)
                    .options(selectinload(User.settings), selectinload(User.preferences))
                    .where(User.id == bot.id)
                )
            ).scalar_one()
            await send_bot_message(db, bot, conversation_id, reply)
    finally:
        await redis.aclose()
        await engine.dispose()


async def _complete(system: str, human_name: str, messages: list[Message], bot_id: str) -> str | None:
    settings = get_settings()
    payload_messages = [
        {
            "role": "system",
            "content": system
            + f"\nYou are texting {human_name or 'someone'} on Nexa. Stay in one message bubble.",
        }
    ]
    for msg in messages:
        if not msg.body:
            continue
        role = "assistant" if msg.sender_id == bot_id else "user"
        payload_messages.append({"role": role, "content": msg.body[:800]})
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            res = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": settings.openai_model,
                    "temperature": 0.85,
                    "max_tokens": 160,
                    "messages": payload_messages,
                },
            )
        if res.status_code >= 400:
            log.warning("openai http %s %s", res.status_code, res.text[:300])
            return None
        data = res.json()
        text = data["choices"][0]["message"]["content"]
        return str(text).strip().strip('"')
    except Exception:
        return None
