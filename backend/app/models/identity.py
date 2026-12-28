from datetime import date, datetime
from uuid import uuid4

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Enum, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import (
    AccountStatus,
    DiscoveryAvailability,
    DiscoveryMode,
    Gender,
    IdentityType,
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    telegram_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    telegram_username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    telegram_first_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    telegram_last_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    telegram_photo_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    public_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    identity_type: Mapped[IdentityType | None] = mapped_column(Enum(IdentityType), nullable=True)
    first_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender), nullable=True)
    headline: Mapped[str | None] = mapped_column(String(140), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    occupation: Mapped[str | None] = mapped_column(String(140), nullable=True)
    company: Mapped[str | None] = mapped_column(String(140), nullable=True)
    city: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)

    account_status: Mapped[AccountStatus] = mapped_column(
        Enum(AccountStatus), default=AccountStatus.ACTIVE, nullable=False
    )
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_test_bot: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    age_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    last_active_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    settings: Mapped["UserSettings"] = relationship(back_populates="user", uselist=False)
    preferences: Mapped["UserPreferences"] = relationship(back_populates="user", uselist=False)


class UserSettings(Base):
    __tablename__ = "user_settings"

    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    discovery_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    anonymous_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    telegram_profile_shared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    location_sharing_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    discovery_availability: Mapped[DiscoveryAvailability] = mapped_column(
        Enum(DiscoveryAvailability), default=DiscoveryAvailability.ACTIVE, nullable=False
    )
    notify_connection_requests: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_messages: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_anonymous: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_posts: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped[User] = relationship(back_populates="settings")


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    min_age: Mapped[int] = mapped_column(default=18, nullable=False)
    max_age: Mapped[int] = mapped_column(default=99, nullable=False)
    max_distance_km: Mapped[int] = mapped_column(default=50, nullable=False)
    preferred_genders: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    intentions: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    discovery_mode: Mapped[DiscoveryMode] = mapped_column(
        Enum(DiscoveryMode), default=DiscoveryMode.CITY, nullable=False
    )
    city_filter: Mapped[str | None] = mapped_column(String(120), nullable=True)

    user: Mapped[User] = relationship(back_populates="preferences")


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    user_agent: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Interest(Base):
    __tablename__ = "interests"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    label: Mapped[str] = mapped_column(String(80), nullable=False)


class UserInterest(Base):
    __tablename__ = "user_interests"
    __table_args__ = (UniqueConstraint("user_id", "interest_id"),)

    user_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    interest_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("interests.id", ondelete="CASCADE"), primary_key=True
    )
