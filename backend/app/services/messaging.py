from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.security import utcnow
from app.models.enums import MessageKind, NotificationType
from app.models.identity import User
from app.models.social import (
    Conversation,
    ConversationParticipant,
    Message,
    MessageReceipt,
    ProfileMedia,
)
from app.services.common import are_connected, is_blocked, notify
from app.services.identity import user_age
from app.services.media import signed_url
from app.services.realtime import publish_event


async def get_or_create_conversation(db: AsyncSession, a: str, b: str) -> Conversation:
    result = await db.execute(
        select(Conversation)
        .join(ConversationParticipant, ConversationParticipant.conversation_id == Conversation.id)
        .where(ConversationParticipant.user_id.in_([a, b]))
        .group_by(Conversation.id)
        .having(func.count(ConversationParticipant.user_id) == 2)
    )
    # Fallback: find conversation where both participate
    convs_a = await db.execute(
        select(ConversationParticipant.conversation_id).where(ConversationParticipant.user_id == a)
    )
    ids_a = set(convs_a.scalars())
    convs_b = await db.execute(
        select(ConversationParticipant.conversation_id).where(ConversationParticipant.user_id == b)
    )
    shared = ids_a & set(convs_b.scalars())
    if shared:
        conv = await db.execute(select(Conversation).where(Conversation.id == next(iter(shared))))
        return conv.scalar_one()
    conv = Conversation()
    db.add(conv)
    await db.flush()
    db.add(ConversationParticipant(conversation_id=conv.id, user_id=a))
    db.add(ConversationParticipant(conversation_id=conv.id, user_id=b))
    return conv


async def _ensure_participant(db: AsyncSession, user: User, conversation_id: str) -> Conversation:
    result = await db.execute(select(Conversation).where(Conversation.id == conversation_id))
    conv = result.scalar_one_or_none()
    if not conv:
        raise NotFoundError("Conversation not found")
    part = await db.execute(
        select(ConversationParticipant).where(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user.id,
        )
    )
    if not part.scalar_one_or_none():
        raise ForbiddenError("You are not in this conversation")
    return conv


async def other_participant_id(db: AsyncSession, conversation_id: str, user_id: str) -> str:
    result = await db.execute(
        select(ConversationParticipant.user_id).where(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id != user_id,
        )
    )
    other = result.scalar_one_or_none()
    if not other:
        raise NotFoundError("Participant not found")
    return other


async def send_message(db: AsyncSession, user: User, conversation_id: str, body: str, client_id: str | None = None) -> Message:
    conv = await _ensure_participant(db, user, conversation_id)
    other_id = await other_participant_id(db, conversation_id, user.id)
    if await is_blocked(db, user.id, other_id):
        raise ForbiddenError("Messaging is blocked")
    if not await are_connected(db, user.id, other_id):
        raise ForbiddenError("Normal chat is only available to accepted connections")
    if client_id:
        existing = await db.execute(
            select(Message).where(Message.conversation_id == conversation_id, Message.client_id == client_id)
        )
        found = existing.scalar_one_or_none()
        if found:
            return found
    msg = Message(
        conversation_id=conv.id,
        sender_id=user.id,
        kind=MessageKind.TEXT,
        body=body.strip(),
        client_id=client_id,
    )
    db.add(msg)
    conv.last_message_at = utcnow()
    await db.flush()
    db.add(MessageReceipt(message_id=msg.id, user_id=other_id, delivered_at=utcnow()))
    await notify(
        db,
        other_id,
        NotificationType.NORMAL_MESSAGE,
        user.public_name or "New message",
        body[:140],
        payload=conv.id,
    )
    await db.commit()
    await db.refresh(msg)
    await publish_event(other_id, {"type": "message", "conversation_id": conv.id, "message": serialize_message(msg)})
    other = await db.get(User, other_id)
    if other and other.is_test_bot and not user.is_test_bot:
        from app.services.bots import maybe_queue_bot_reply

        await maybe_queue_bot_reply(conv.id, other.id, msg.id)
    return msg


async def send_bot_message(db: AsyncSession, bot: User, conversation_id: str, body: str) -> Message:
    conv = await _ensure_participant(db, bot, conversation_id)
    other_id = await other_participant_id(db, conversation_id, bot.id)
    msg = Message(
        conversation_id=conv.id,
        sender_id=bot.id,
        kind=MessageKind.TEXT,
        body=body.strip(),
    )
    db.add(msg)
    conv.last_message_at = utcnow()
    await db.flush()
    db.add(MessageReceipt(message_id=msg.id, user_id=other_id, delivered_at=utcnow()))
    await notify(
        db,
        other_id,
        NotificationType.NORMAL_MESSAGE,
        bot.public_name or "New message",
        body[:140],
        payload=conv.id,
    )
    await db.commit()
    await db.refresh(msg)
    payload = serialize_message(msg)
    await publish_event(other_id, {"type": "message", "conversation_id": conv.id, "message": payload})
    return msg


def serialize_message(msg: Message) -> dict:
    return {
        "id": msg.id,
        "conversation_id": msg.conversation_id,
        "sender_id": msg.sender_id,
        "kind": msg.kind,
        "body": msg.body,
        "created_at": msg.created_at.isoformat() if msg.created_at else utcnow().isoformat(),
        "client_id": msg.client_id,
    }


async def list_messages(
    db: AsyncSession,
    user: User,
    conversation_id: str,
    before: str | None = None,
    limit: int = 30,
) -> dict:
    await _ensure_participant(db, user, conversation_id)
    limit = max(1, min(limit, 50))
    stmt = select(Message).where(Message.conversation_id == conversation_id)
    if before:
        cursor = await db.get(Message, before)
        if cursor and cursor.conversation_id == conversation_id:
            stmt = stmt.where(
                (Message.created_at < cursor.created_at)
                | ((Message.created_at == cursor.created_at) & (Message.id < cursor.id))
            )
    stmt = stmt.order_by(Message.created_at.desc(), Message.id.desc()).limit(limit + 1)
    result = await db.execute(stmt)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    rows = rows[:limit]
    rows.reverse()
    return {"messages": [serialize_message(m) for m in rows], "has_more": has_more}


async def get_conversation(db: AsyncSession, user: User, conversation_id: str) -> dict:
    await _ensure_participant(db, user, conversation_id)
    other_id = await other_participant_id(db, conversation_id, user.id)
    other = await db.get(User, other_id)
    if not other:
        raise NotFoundError("Conversation not found")
    photo = await db.execute(
        select(ProfileMedia).where(ProfileMedia.user_id == other_id).order_by(ProfileMedia.is_primary.desc())
    )
    avatar = photo.scalars().first()
    return {
        "id": conversation_id,
        "other": {
            "id": other.id,
            "public_name": other.public_name,
            "headline": other.headline,
            "age": user_age(other),
            "photo_url": signed_url(avatar.thumb_key or avatar.storage_key) if avatar else None,
            "is_test_bot": bool(other.is_test_bot),
        },
    }


async def mark_read(db: AsyncSession, user: User, conversation_id: str) -> None:
    await _ensure_participant(db, user, conversation_id)
    part = await db.execute(
        select(ConversationParticipant).where(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user.id,
        )
    )
    p = part.scalar_one()
    p.last_read_at = utcnow()
    await db.commit()
    other_id = await other_participant_id(db, conversation_id, user.id)
    await publish_event(other_id, {"type": "read", "conversation_id": conversation_id, "user_id": user.id})


async def list_conversations(db: AsyncSession, user: User) -> list[dict]:
    result = await db.execute(
        select(ConversationParticipant.conversation_id).where(ConversationParticipant.user_id == user.id)
    )
    items = []
    for conv_id in result.scalars():
        other_id = await other_participant_id(db, conv_id, user.id)
        other = await db.execute(select(User).where(User.id == other_id))
        other_user = other.scalar_one()
        photo = await db.execute(
            select(ProfileMedia).where(ProfileMedia.user_id == other_id).order_by(ProfileMedia.is_primary.desc())
        )
        avatar = photo.scalars().first()
        last = await db.execute(
            select(Message).where(Message.conversation_id == conv_id).order_by(Message.created_at.desc()).limit(1)
        )
        last_msg = last.scalar_one_or_none()
        part = await db.execute(
            select(ConversationParticipant).where(
                ConversationParticipant.conversation_id == conv_id,
                ConversationParticipant.user_id == user.id,
            )
        )
        me = part.scalar_one()
        unread_stmt = select(func.count(Message.id)).where(
            Message.conversation_id == conv_id,
            Message.sender_id != user.id,
        )
        if me.last_read_at:
            unread_stmt = unread_stmt.where(Message.created_at > me.last_read_at)
        unread = (await db.execute(unread_stmt)).scalar() or 0
        items.append(
            {
                "id": conv_id,
                "other": {
                    "id": other_user.id,
                    "public_name": other_user.public_name,
                    "age": user_age(other_user),
                    "photo_url": signed_url(avatar.thumb_key or avatar.storage_key) if avatar else None,
                },
                "last_message": serialize_message(last_msg) if last_msg else None,
                "unread_count": unread,
            }
        )
    items.sort(key=lambda x: x["last_message"]["created_at"] if x["last_message"] else "", reverse=True)
    return items


async def open_conversation(db: AsyncSession, user: User, other_id: str) -> Conversation:
    if not await are_connected(db, user.id, other_id):
        raise ForbiddenError("Normal chat is only available to accepted connections")
    if await is_blocked(db, user.id, other_id):
        raise ForbiddenError("Messaging is blocked")
    conv = await get_or_create_conversation(db, user.id, other_id)
    await db.commit()
    return conv
