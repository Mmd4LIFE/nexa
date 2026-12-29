import enum


class IdentityType(str, enum.Enum):
    REAL_NAME = "REAL_NAME"
    NICKNAME = "NICKNAME"


class Gender(str, enum.Enum):
    WOMAN = "WOMAN"
    MAN = "MAN"
    NON_BINARY = "NON_BINARY"
    OTHER = "OTHER"
    PREFER_NOT = "PREFER_NOT"


class AccountStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    HIDDEN = "HIDDEN"
    SUSPENDED = "SUSPENDED"
    BANNED = "BANNED"
    DELETED = "DELETED"


class DiscoveryAvailability(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    HIDDEN = "HIDDEN"


class DiscoveryMode(str, enum.Enum):
    GPS = "GPS"
    CITY = "CITY"


class Intention(str, enum.Enum):
    DATING = "DATING"
    FRIENDSHIP = "FRIENDSHIP"
    NETWORKING = "NETWORKING"
    MEETING_NEW_PEOPLE = "MEETING_NEW_PEOPLE"


class ConnectionRequestStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


class DiscoveryActionType(str, enum.Enum):
    SKIP = "SKIP"
    CONNECT = "CONNECT"


class MediaKind(str, enum.Enum):
    PROFILE = "PROFILE"
    POST = "POST"
    MESSAGE = "MESSAGE"


class PostKind(str, enum.Enum):
    PHOTO = "PHOTO"
    TEXT = "TEXT"


class ConversationKind(str, enum.Enum):
    NORMAL = "NORMAL"


class MessageKind(str, enum.Enum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"
    SYSTEM = "SYSTEM"


class RevealStatus(str, enum.Enum):
    NONE = "NONE"
    REQUESTED = "REQUESTED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


class AnonymousSessionStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"
    ARCHIVED = "ARCHIVED"


class ReportReason(str, enum.Enum):
    HARASSMENT = "HARASSMENT"
    SPAM = "SPAM"
    INAPPROPRIATE_CONTENT = "INAPPROPRIATE_CONTENT"
    IMPERSONATION = "IMPERSONATION"
    FAKE_PROFILE = "FAKE_PROFILE"
    OTHER = "OTHER"


class ReportTargetType(str, enum.Enum):
    USER = "USER"
    POST = "POST"
    MESSAGE = "MESSAGE"
    ANONYMOUS_MESSAGE = "ANONYMOUS_MESSAGE"
    ANONYMOUS_SESSION = "ANONYMOUS_SESSION"


class ReportStatus(str, enum.Enum):
    OPEN = "OPEN"
    IN_REVIEW = "IN_REVIEW"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"


class AdminRole(str, enum.Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    MODERATOR = "MODERATOR"
    SUPPORT = "SUPPORT"
    ANALYST = "ANALYST"


class NotificationType(str, enum.Enum):
    CONNECTION_REQUEST = "CONNECTION_REQUEST"
    CONNECTION_ACCEPTED = "CONNECTION_ACCEPTED"
    NORMAL_MESSAGE = "NORMAL_MESSAGE"
    ANONYMOUS_MESSAGE = "ANONYMOUS_MESSAGE"
    ANONYMOUS_REPLY = "ANONYMOUS_REPLY"
    REVEAL_REQUEST = "REVEAL_REQUEST"
    REVEAL_ACCEPTED = "REVEAL_ACCEPTED"
    NEW_POST = "NEW_POST"
