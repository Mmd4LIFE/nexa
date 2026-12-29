from __future__ import annotations

import asyncio
import logging
from urllib.parse import parse_qs, urlparse

import httpx
import structlog

logging.getLogger("httpx").setLevel(logging.WARNING)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.redis import rate_limit
from app.models.enums import NotificationType
from app.models.identity import User

log = structlog.get_logger()

_SKIP_TYPES = {NotificationType.NEW_POST}
_DEBOUNCE_SECONDS = 45


def compose_telegram_notice(
    ntype: NotificationType,
    title: str,
    body: str,
    payload: str | None,
    bot_username: str,
) -> tuple[str, str, str]:
    bot = (bot_username or "nexadating_bot").lstrip("@")
    start = "home"
    button = "Open Nexa"
    if ntype == NotificationType.ANONYMOUS_MESSAGE:
        text = "You have a new anonymous message on Nexa."
        start = f"anon_{payload}" if payload else "chats"
        button = "Read message"
    elif ntype == NotificationType.ANONYMOUS_REPLY:
        text = "You have a new reply in your anonymous chat on Nexa."
        start = f"anon_{payload}" if payload else "chats"
        button = "Open chat"
    elif ntype == NotificationType.NORMAL_MESSAGE:
        who = (title or "Someone").strip() or "Someone"
        text = f"You have a new message from {who} on Nexa."
        start = f"chat_{payload}" if payload else "chats"
        button = "Open chat"
    elif ntype == NotificationType.CONNECTION_REQUEST:
        text = body or "Someone wants to connect with you on Nexa."
        start = "network"
        button = "See request"
    elif ntype == NotificationType.CONNECTION_ACCEPTED:
        text = body or "Your connection request was accepted on Nexa."
        start = "chats"
        button = "Open Nexa"
    elif ntype == NotificationType.REVEAL_REQUEST:
        text = "Someone wants to reveal identities on Nexa."
        start = f"anon_{payload}" if payload else "chats"
        button = "Review"
    elif ntype == NotificationType.REVEAL_ACCEPTED:
        text = "Identities were revealed on Nexa."
        start = f"anon_{payload}" if payload else "chats"
        button = "Open chat"
    else:
        text = body or title or "You have a new notification on Nexa."
    # Main Mini App link (not /app short-name). url buttons to t.me/bot/app never open Nexa.
    deeplink = f"https://t.me/{bot}?startapp={start}"
    return text, button, deeplink


def _pref_allows(user: User, ntype: NotificationType) -> bool:
    settings = user.settings
    if not settings:
        return True
    if ntype in {
        NotificationType.ANONYMOUS_MESSAGE,
        NotificationType.ANONYMOUS_REPLY,
        NotificationType.REVEAL_REQUEST,
        NotificationType.REVEAL_ACCEPTED,
    }:
        return bool(settings.notify_anonymous)
    if ntype == NotificationType.NORMAL_MESSAGE:
        return bool(settings.notify_messages)
    if ntype in {NotificationType.CONNECTION_REQUEST, NotificationType.CONNECTION_ACCEPTED}:
        return bool(settings.notify_connection_requests)
    if ntype == NotificationType.NEW_POST:
        return bool(settings.notify_posts)
    return True


async def send_telegram_text(chat_id: int, text: str, button: str, url: str) -> None:
    settings = get_settings()
    token = settings.telegram_bot_token
    if not token or chat_id <= 0:
        return
    start = (parse_qs(urlparse(url).query).get("startapp") or [None])[0]
    https_app = settings.public_base_url.rstrip("/")
    if start:
        https_app = f"{https_app}/?startapp={start}"
    markups = [
        {"inline_keyboard": [[{"text": button, "web_app": {"url": https_app}}]]},
        {"inline_keyboard": [[{"text": button, "url": url}]]},
    ]
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            last_status = 0
            for markup in markups:
                payload = {
                    "chat_id": chat_id,
                    "text": text,
                    "disable_web_page_preview": True,
                    "reply_markup": markup,
                }
                response = await client.post(f"https://api.telegram.org/bot{token}/sendMessage", json=payload)
                last_status = response.status_code
                if response.status_code < 400:
                    return
            log.warning("telegram_send_failed", status=last_status, chat_id=chat_id)
    except Exception:
        log.warning("telegram_send_error", chat_id=chat_id, exc_info=True)


async def deliver_telegram_notice(
    user_id: str,
    ntype: NotificationType,
    title: str,
    body: str,
    payload: str | None,
) -> None:
    try:
        await _deliver_telegram_notice(user_id, ntype, title, body, payload)
    except Exception:
        log.warning("telegram_notice_failed", user_id=user_id, exc_info=True)


async def _deliver_telegram_notice(
    user_id: str,
    ntype: NotificationType,
    title: str,
    body: str,
    payload: str | None,
) -> None:
    if ntype in _SKIP_TYPES:
        return
    settings = get_settings()
    if not settings.telegram_bot_token:
        return
    from app.db.session import SessionLocal

    async with SessionLocal() as db:
        result = await db.execute(
            select(User).options(selectinload(User.settings)).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user or user.is_test_bot or not user.telegram_user_id or user.telegram_user_id <= 0:
            return
        if not _pref_allows(user, ntype):
            return
        chat_id = user.telegram_user_id

    from app.services.realtime import is_online

    if await is_online(user_id):
        return

    debounce_key = f"tgpush:{user_id}:{ntype.value}:{payload or '_'}"
    try:
        if not await rate_limit(debounce_key, 1, _DEBOUNCE_SECONDS):
            return
    except Exception:
        log.warning("telegram_debounce_failed", user_id=user_id)

    text, button, url = compose_telegram_notice(
        ntype, title, body, payload, settings.telegram_bot_username or "nexadating_bot"
    )
    await send_telegram_text(chat_id, text, button, url)


def schedule_telegram_notice(
    user_id: str,
    ntype: NotificationType,
    title: str,
    body: str,
    payload: str | None = None,
) -> None:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    loop.create_task(deliver_telegram_notice(user_id, ntype, title, body, payload))
