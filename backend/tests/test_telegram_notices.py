from app.models.enums import NotificationType
from app.services.common import notice_path
from app.services.telegram import compose_telegram_notice


def test_anonymous_message_copy():
    text, button, url = compose_telegram_notice(
        NotificationType.ANONYMOUS_MESSAGE,
        "Anonymous message",
        "Someone sent you an anonymous message.",
        "sess-1",
        "nexadating_bot",
    )
    assert "anonymous message" in text.lower()
    assert button == "Read message"
    assert url == "https://t.me/nexadating_bot?startapp=anon_sess-1"
    assert "Someone sent you" not in text


def test_private_message_copy_uses_name_not_body():
    text, button, url = compose_telegram_notice(
        NotificationType.NORMAL_MESSAGE,
        "Rahilak",
        "secret body should not leak",
        "conv-9",
        "@nexadating_bot",
    )
    assert "Rahilak" in text
    assert "secret body" not in text
    assert button == "Open chat"
    assert url == "https://t.me/nexadating_bot?startapp=chat_conv-9"


def test_connection_request_copy():
    text, button, url = compose_telegram_notice(
        NotificationType.CONNECTION_REQUEST,
        "New connection request",
        "Rahilak wants to connect with you.",
        None,
        "nexadating_bot",
    )
    assert "connect" in text.lower()
    assert url == "https://t.me/nexadating_bot?startapp=network"
    assert button == "See request"


def test_notice_paths():
    assert notice_path(NotificationType.NORMAL_MESSAGE, "c1") == "/app/chats/c1"
    assert notice_path(NotificationType.ANONYMOUS_MESSAGE, "s1") == "/app/anonymous/s1"
    assert notice_path(NotificationType.CONNECTION_REQUEST, None) == "/app/network"
