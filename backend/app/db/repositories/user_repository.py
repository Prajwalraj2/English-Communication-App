"""
User Repository
===============

WHAT IT IS:
-----------
Data access layer for User-related database operations. This repository
extends the BaseRepository with user-specific queries and operations
that aren't covered by generic CRUD.

WHY IT'S IMPORTANT:
-------------------
1. Encapsulates all user database queries in one place
2. Provides type-safe, async operations for user data
3. Handles complex queries (find by email, social IDs, etc.)
4. Manages related entities (profile, preferences, tokens)
5. Keeps business logic clean by isolating data access

WHAT IT DOES:
-------------
- User lookup by various identifiers (email, phone, social IDs)
- Profile and preferences management
- Refresh token operations (create, revoke, cleanup)
- User search and filtering
- Account management (soft delete, ban, etc.)

Design Decisions:
- All methods are async for non-blocking database I/O
- Returns None instead of raising for "not found" (let service decide)
- Separates concerns: auth tokens have their own repository methods
- Uses SQLAlchemy's selectinload for efficient relationship loading
"""

from datetime import UTC, datetime
from typing import Sequence
from uuid import UUID

from sqlalchemy import and_, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.user import RefreshToken, User, UserPreferences, UserProfile
from app.db.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """
    Repository for User-related database operations.

    Extends BaseRepository with user-specific queries for authentication,
    profile management, and account operations.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize with User model and database session."""
        super().__init__(User, session)

    # ========================================
    # User Lookup Methods
    # ========================================

    async def get_by_email(self, email: str) -> User | None:
        """
        Find user by email address.

        Args:
            email: Email address to search for (case-insensitive)

        Returns:
            User if found, None otherwise
        """
        query = select(User).where(User.email.ilike(email))
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_phone(self, phone: str) -> User | None:
        """
        Find user by phone number.

        Args:
            phone: Phone number to search for

        Returns:
            User if found, None otherwise
        """
        query = select(User).where(User.phone == phone)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_google_id(self, google_id: str) -> User | None:
        """
        Find user by Google OAuth ID.

        Args:
            google_id: Google account ID

        Returns:
            User if found, None otherwise
        """
        query = select(User).where(User.google_id == google_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_apple_id(self, apple_id: str) -> User | None:
        """
        Find user by Apple Sign-In ID.

        Args:
            apple_id: Apple account ID

        Returns:
            User if found, None otherwise
        """
        query = select(User).where(User.apple_id == apple_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_email_or_phone(
        self,
        email: str | None = None,
        phone: str | None = None,
    ) -> User | None:
        """
        Find user by email OR phone (for login with either).

        Args:
            email: Email address
            phone: Phone number

        Returns:
            User if found by either identifier, None otherwise
        """
        conditions = []
        if email:
            conditions.append(User.email.ilike(email))
        if phone:
            conditions.append(User.phone == phone)

        if not conditions:
            return None

        query = select(User).where(or_(*conditions))
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_with_profile(self, user_id: UUID) -> User | None:
        """
        Get user with profile eagerly loaded.

        Args:
            user_id: User's UUID

        Returns:
            User with profile loaded, None if not found
        """
        query = (
            select(User)
            .options(selectinload(User.profile))
            .where(User.id == user_id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_full_user(self, user_id: UUID) -> User | None:
        """
        Get user with all related data (profile, preferences).

        Use this when you need complete user information.
        Avoid for simple auth checks due to extra data loading.

        Args:
            user_id: User's UUID

        Returns:
            User with all relationships loaded
        """
        query = (
            select(User)
            .options(
                selectinload(User.profile),
                selectinload(User.preferences),
            )
            .where(User.id == user_id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    # ========================================
    # User Creation & Registration
    # ========================================

    async def create_user_with_profile(
        self,
        email: str | None = None,
        phone: str | None = None,
        password_hash: str | None = None,
        google_id: str | None = None,
        apple_id: str | None = None,
        full_name: str | None = None,
        **profile_kwargs,
    ) -> User:
        """
        Create a new user with profile and default preferences.

        This is a convenience method that creates all three records
        (user, profile, preferences) in a single transaction.

        Args:
            email: User's email address
            phone: User's phone number
            password_hash: Hashed password (not plain text!)
            google_id: Google OAuth ID
            apple_id: Apple Sign-In ID
            full_name: User's full name for profile
            **profile_kwargs: Additional profile fields

        Returns:
            Created User with profile and preferences
        """
        # Create user
        user = User(
            email=email,
            phone=phone,
            password_hash=password_hash,
            google_id=google_id,
            apple_id=apple_id,
        )
        self.session.add(user)
        await self.session.flush()  # Get the user ID

        # Create profile
        profile = UserProfile(
            user_id=user.id,
            full_name=full_name,
            display_name=full_name.split()[0] if full_name else None,
            **profile_kwargs,
        )
        self.session.add(profile)

        # Create default preferences
        preferences = UserPreferences(user_id=user.id)
        self.session.add(preferences)

        await self.session.flush()
        await self.session.refresh(user)

        return user

    # ========================================
    # Email/Phone Existence Checks
    # ========================================

    async def email_exists(self, email: str) -> bool:
        """Check if email is already registered."""
        query = select(User.id).where(User.email.ilike(email))
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None

    async def phone_exists(self, phone: str) -> bool:
        """Check if phone number is already registered."""
        query = select(User.id).where(User.phone == phone)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None

    # ========================================
    # Account Status Updates
    # ========================================

    async def update_last_login(self, user_id: UUID) -> None:
        """
        Update user's last login timestamp.

        Called on successful authentication to track activity.
        """
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(last_login_at=datetime.now(UTC))
        )
        await self.session.execute(stmt)
        await self.session.flush()

    async def set_verified(self, user_id: UUID) -> None:
        """Mark user's email/phone as verified."""
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(is_verified=True)
        )
        await self.session.execute(stmt)
        await self.session.flush()

    async def ban_user(self, user_id: UUID, reason: str) -> None:
        """
        Ban a user with a reason.

        Banned users cannot login but their data is preserved.
        """
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(is_banned=True, ban_reason=reason)
        )
        await self.session.execute(stmt)
        await self.session.flush()

    async def unban_user(self, user_id: UUID) -> None:
        """Remove ban from user."""
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(is_banned=False, ban_reason=None)
        )
        await self.session.execute(stmt)
        await self.session.flush()

    async def deactivate_user(self, user_id: UUID) -> None:
        """
        Soft delete - deactivate user account.

        User data is preserved but they cannot login.
        """
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(is_active=False)
        )
        await self.session.execute(stmt)
        await self.session.flush()


class RefreshTokenRepository(BaseRepository[RefreshToken]):
    """
    Repository for Refresh Token operations.

    Handles secure token storage, validation, and revocation.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize with RefreshToken model."""
        super().__init__(RefreshToken, session)

    async def get_by_token_hash(self, token_hash: str) -> RefreshToken | None:
        """
        Find refresh token by its hash.

        Args:
            token_hash: SHA-256 hash of the token

        Returns:
            RefreshToken if found and valid
        """
        query = select(RefreshToken).where(
            and_(
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked_at.is_(None),
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def create_token(
        self,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
        device_info: dict | None = None,
    ) -> RefreshToken:
        """
        Create a new refresh token record.

        Args:
            user_id: User's UUID
            token_hash: SHA-256 hash of the actual token
            expires_at: Token expiration timestamp
            device_info: Optional device/browser info

        Returns:
            Created RefreshToken record
        """
        token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            device_info=device_info,
        )
        self.session.add(token)
        await self.session.flush()
        return token

    async def revoke_token(self, token_hash: str) -> bool:
        """
        Revoke a refresh token (logout).

        Args:
            token_hash: Hash of token to revoke

        Returns:
            True if token was found and revoked
        """
        stmt = (
            update(RefreshToken)
            .where(
                and_(
                    RefreshToken.token_hash == token_hash,
                    RefreshToken.revoked_at.is_(None),
                )
            )
            .values(revoked_at=datetime.now(UTC))
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount > 0

    async def revoke_all_user_tokens(self, user_id: UUID) -> int:
        """
        Revoke all tokens for a user (logout from all devices).

        Args:
            user_id: User's UUID

        Returns:
            Number of tokens revoked
        """
        stmt = (
            update(RefreshToken)
            .where(
                and_(
                    RefreshToken.user_id == user_id,
                    RefreshToken.revoked_at.is_(None),
                )
            )
            .values(revoked_at=datetime.now(UTC))
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount

    async def get_user_active_tokens(
        self,
        user_id: UUID,
    ) -> Sequence[RefreshToken]:
        """
        Get all active (non-revoked, non-expired) tokens for a user.

        Useful for showing user their active sessions.
        """
        now = datetime.now(UTC)
        query = (
            select(RefreshToken)
            .where(
                and_(
                    RefreshToken.user_id == user_id,
                    RefreshToken.revoked_at.is_(None),
                    RefreshToken.expires_at > now,
                )
            )
            .order_by(RefreshToken.created_at.desc())
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def cleanup_expired_tokens(self) -> int:
        """
        Delete expired tokens from database.

        Should be called periodically by a background task.

        Returns:
            Number of tokens deleted
        """
        now = datetime.now(UTC)
        # Delete tokens that are expired OR revoked more than 30 days ago
        from sqlalchemy import delete
        from datetime import timedelta

        cutoff = now - timedelta(days=30)

        stmt = delete(RefreshToken).where(
            or_(
                RefreshToken.expires_at < now,
                RefreshToken.revoked_at < cutoff,
            )
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount
