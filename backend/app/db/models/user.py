"""
User Database Models
====================

WHAT IT IS:
-----------
This module defines the SQLAlchemy ORM models for user-related database tables.
It includes the core User model along with related models for profiles,
preferences, and authentication tokens.

WHY IT'S IMPORTANT:
-------------------
The User model is the foundation of the entire application. Every feature
(conversations, progress tracking, subscriptions, gamification) relates back
to a user. A well-designed user model ensures:
- Secure authentication with proper password hashing storage
- Support for multiple auth methods (email/password, Google, Apple)
- Separation of concerns (auth data vs profile vs preferences)
- Efficient queries through proper indexing and relationships

WHAT IT DOES:
-------------
1. User: Core authentication entity with email, phone, social login IDs
2. UserProfile: User's personal information and learning settings
3. UserPreferences: App preferences like notifications, UI settings
4. RefreshToken: Secure token storage for session management

Database Tables:
- users: Core user authentication data
- user_profiles: Personal info and learning goals (1:1 with users)
- user_preferences: App settings (1:1 with users)
- refresh_tokens: JWT refresh tokens (1:N with users)
"""

import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Time,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ProficiencyLevel, UserRole
from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.conversation import Conversation


class User(Base):
    """
    Core User Model - Authentication Entity

    This is the primary user table containing authentication credentials
    and account status. We keep auth data separate from profile data for:
    - Security: Sensitive data is isolated
    - Performance: Auth queries are lightweight
    - Flexibility: Profile can be created/updated independently

    Supports multiple authentication methods:
    - Email + Password (traditional)
    - Phone + OTP (planned)
    - Google OAuth
    - Apple Sign-In
    """

    __tablename__ = "users"

    # Primary Key - Using UUID for security (non-sequential, harder to guess)
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Authentication Identifiers - All unique, all optional (user needs at least one)
    email: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=True,
    )
    phone: Mapped[str | None] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=True,
    )
    password_hash: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Social Login IDs - For OAuth providers
    google_id: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=True,
    )
    apple_id: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=True,
    )

    # Account Status & Role
    role: Mapped[str] = mapped_column(
        String(20),
        default=UserRole.USER.value,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    is_banned: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    ban_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Tracking
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Timestamps (inherited from Base, but we override for UUID table)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationships - lazy="selectin" for efficient async loading
    profile: Mapped["UserProfile"] = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    preferences: Mapped["UserPreferences"] = relationship(
        "UserPreferences",
        back_populates="user",
        uselist=False,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(
        "RefreshToken",
        back_populates="user",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    conversations: Mapped[list["Conversation"]] = relationship(
        "Conversation",
        back_populates="user",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # Table indexes for common queries
    __table_args__ = (
        Index("ix_users_email_active", "email", "is_active"),
        Index("ix_users_role_active", "role", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email})>"

    @property
    def is_admin(self) -> bool:
        """Check if user has admin privileges."""
        return self.role in (UserRole.ADMIN.value, UserRole.SUPER_ADMIN.value)

    @property
    def is_premium(self) -> bool:
        """Check if user has premium subscription."""
        return self.role == UserRole.PREMIUM.value or self.is_admin

    @property
    def can_login(self) -> bool:
        """Check if user is allowed to login."""
        return self.is_active and not self.is_banned


class UserProfile(Base):
    """
    User Profile Model - Personal Information & Learning Settings

    Stores non-sensitive user information separate from authentication.
    This separation allows:
    - Profile updates without touching auth tables
    - Different access controls for profile vs auth data
    - Easier GDPR compliance (profile data export/deletion)
    """

    __tablename__ = "user_profiles"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Foreign Key - One-to-One with User
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # Personal Information
    full_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    display_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    date_of_birth: Mapped[datetime | None] = mapped_column(Date, nullable=True)
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Language & Learning Settings
    native_language: Mapped[str] = mapped_column(
        String(10),
        default="hi",  # Hindi - primary target market
        nullable=False,
    )
    target_level: Mapped[str] = mapped_column(
        String(10),
        default=ProficiencyLevel.B1.value,
        nullable=False,
    )
    current_level: Mapped[str] = mapped_column(
        String(10),
        default=ProficiencyLevel.A2.value,
        nullable=False,
    )
    learning_goal: Mapped[str | None] = mapped_column(Text, nullable=True)
    daily_goal_minutes: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )

    # Location & Timezone
    timezone: Mapped[str] = mapped_column(
        String(50),
        default="Asia/Kolkata",
        nullable=False,
    )
    country_code: Mapped[str | None] = mapped_column(String(2), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationship back to User
    user: Mapped["User"] = relationship("User", back_populates="profile")

    def __repr__(self) -> str:
        return f"<UserProfile(user_id={self.user_id}, name={self.display_name})>"


class UserPreferences(Base):
    """
    User Preferences Model - App Settings & Customization

    Stores user's application preferences separately from profile.
    This allows:
    - Quick access to frequently-used settings (voice speed, theme)
    - Easy reset to defaults without affecting profile
    - Feature flags per user for A/B testing
    """

    __tablename__ = "user_preferences"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Foreign Key - One-to-One with User
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # Notification Preferences
    push_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reminder_time: Mapped[datetime | None] = mapped_column(
        Time,
        default=None,
        nullable=True,
    )

    # UI Preferences
    theme: Mapped[str] = mapped_column(String(20), default="system", nullable=False)

    # Voice & Audio Preferences
    voice_speed: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    voice_gender: Mapped[str] = mapped_column(String(10), default="female", nullable=False)
    auto_play_audio: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    show_transcript: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Conversation Preferences
    conversation_style: Mapped[str] = mapped_column(
        String(20),
        default="friendly",
        nullable=False,
    )
    correction_frequency: Mapped[str] = mapped_column(
        String(20),
        default="balanced",
        nullable=False,
    )
    difficulty_adjustment: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Privacy Preferences
    public_profile: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    show_on_leaderboard: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationship back to User
    user: Mapped["User"] = relationship("User", back_populates="preferences")

    def __repr__(self) -> str:
        return f"<UserPreferences(user_id={self.user_id})>"


class RefreshToken(Base):
    """
    Refresh Token Model - Secure Session Management

    Stores refresh tokens in the database for:
    - Token revocation (logout, security breach)
    - Device tracking (see all logged-in devices)
    - Token rotation (invalidate old tokens on refresh)

    Security Features:
    - Tokens are hashed before storage (like passwords)
    - Device info tracked for suspicious activity detection
    - Explicit expiration and revocation timestamps
    """

    __tablename__ = "refresh_tokens"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Foreign Key - Many-to-One with User (user can have multiple devices)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Token Storage - Hash only, never store raw token
    token_hash: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    # Device Information - For security monitoring
    device_info: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        default=None,
    )

    # Token Lifecycle
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    # Relationship back to User
    user: Mapped["User"] = relationship("User", back_populates="refresh_tokens")

    # Indexes for common queries
    __table_args__ = (
        Index("ix_refresh_tokens_user_active", "user_id", "revoked_at"),
        Index("ix_refresh_tokens_expires", "expires_at"),
    )

    def __repr__(self) -> str:
        return f"<RefreshToken(id={self.id}, user_id={self.user_id})>"

    @property
    def is_valid(self) -> bool:
        """Check if token is still valid (not expired, not revoked)."""
        now = datetime.now(UTC)
        return self.revoked_at is None and self.expires_at > now

    @property
    def is_expired(self) -> bool:
        """Check if token has expired."""
        return datetime.now(UTC) > self.expires_at

    @property
    def is_revoked(self) -> bool:
        """Check if token has been revoked."""
        return self.revoked_at is not None
