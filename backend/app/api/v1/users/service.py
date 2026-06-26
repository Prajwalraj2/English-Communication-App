"""
User Service
============

WHAT IT IS:
-----------
Business logic layer for user profile and preferences operations.
Handles all user-related data transformations and business rules.

WHY IT'S IMPORTANT:
-------------------
1. Separation of Concerns: Business logic separate from HTTP handling
2. Reusability: Same logic used by API, WebSocket, background tasks
3. Testability: Business logic can be unit tested without HTTP
4. Consistency: Centralized place for user management rules

WHAT IT DOES:
-------------
- Get user profile and preferences
- Update profile information
- Update app preferences
- Handle avatar uploads (placeholder for S3 integration)
- User deletion (soft delete for GDPR compliance)
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.v1.users.schemas import (
    PreferencesResponse,
    PreferencesUpdate,
    ProfileResponse,
    ProfileUpdate,
    UserFullResponse,
)
from app.core.exceptions import NotFoundError
from app.db.models.user import User, UserPreferences, UserProfile


class UserService:
    """
    User Service

    Handles user profile and preferences management.
    All methods require an authenticated user_id.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize service with database session."""
        self.session = session

    # ========================================
    # Profile Methods
    # ========================================

    async def get_profile(self, user_id: UUID) -> ProfileResponse:
        """
        Get user's profile.

        Args:
            user_id: Authenticated user's ID

        Returns:
            ProfileResponse with user's profile data

        Raises:
            NotFoundError: If user or profile not found
        """
        query = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await self.session.execute(query)
        profile = result.scalar_one_or_none()

        if not profile:
            raise NotFoundError("Profile")

        return ProfileResponse.model_validate(profile)

    async def update_profile(
        self,
        user_id: UUID,
        data: ProfileUpdate,
    ) -> ProfileResponse:
        """
        Update user's profile.

        Only updates fields that are provided (not None).
        This enables partial updates without overwriting existing data.

        Args:
            user_id: Authenticated user's ID
            data: Fields to update

        Returns:
            Updated ProfileResponse

        Raises:
            NotFoundError: If profile not found
        """
        # Get existing profile
        query = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await self.session.execute(query)
        profile = result.scalar_one_or_none()

        if not profile:
            raise NotFoundError("Profile")

        # Update only provided fields (exclude_unset=True)
        update_data = data.model_dump(exclude_unset=True)

        if update_data:
            for field, value in update_data.items():
                setattr(profile, field, value)

            await self.session.flush()
            await self.session.refresh(profile)

        await self.session.commit()

        return ProfileResponse.model_validate(profile)

    # ========================================
    # Preferences Methods
    # ========================================

    async def get_preferences(self, user_id: UUID) -> PreferencesResponse:
        """
        Get user's app preferences.

        Args:
            user_id: Authenticated user's ID

        Returns:
            PreferencesResponse with user's preferences

        Raises:
            NotFoundError: If preferences not found
        """
        query = select(UserPreferences).where(UserPreferences.user_id == user_id)
        result = await self.session.execute(query)
        preferences = result.scalar_one_or_none()

        if not preferences:
            raise NotFoundError("Preferences")

        return PreferencesResponse.model_validate(preferences)

    async def update_preferences(
        self,
        user_id: UUID,
        data: PreferencesUpdate,
    ) -> PreferencesResponse:
        """
        Update user's app preferences.

        Args:
            user_id: Authenticated user's ID
            data: Fields to update

        Returns:
            Updated PreferencesResponse

        Raises:
            NotFoundError: If preferences not found
        """
        query = select(UserPreferences).where(UserPreferences.user_id == user_id)
        result = await self.session.execute(query)
        preferences = result.scalar_one_or_none()

        if not preferences:
            raise NotFoundError("Preferences")

        # Update only provided fields
        update_data = data.model_dump(exclude_unset=True)

        if update_data:
            for field, value in update_data.items():
                setattr(preferences, field, value)

            await self.session.flush()
            await self.session.refresh(preferences)

        await self.session.commit()

        return PreferencesResponse.model_validate(preferences)

    # ========================================
    # Full User Methods
    # ========================================

    async def get_full_user(self, user_id: UUID) -> UserFullResponse:
        """
        Get complete user data including profile and preferences.

        Useful for settings screens where all user data is needed.

        Args:
            user_id: Authenticated user's ID

        Returns:
            UserFullResponse with all user data

        Raises:
            NotFoundError: If user not found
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
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundError("User")

        # Build response with nested profile and preferences
        return UserFullResponse(
            id=user.id,
            email=user.email,
            phone=user.phone,
            role=user.role,
            is_verified=user.is_verified,
            is_active=user.is_active,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
            profile=ProfileResponse.model_validate(user.profile) if user.profile else None,
            preferences=PreferencesResponse.model_validate(user.preferences)
            if user.preferences
            else None,
        )

    # ========================================
    # Avatar Methods
    # ========================================

    async def update_avatar(
        self,
        user_id: UUID,
        avatar_url: str,
    ) -> ProfileResponse:
        """
        Update user's avatar URL.

        Note: Actual file upload to S3 should happen before calling this.
        This method just updates the database reference.

        Args:
            user_id: Authenticated user's ID
            avatar_url: URL of uploaded avatar image

        Returns:
            Updated ProfileResponse
        """
        query = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await self.session.execute(query)
        profile = result.scalar_one_or_none()

        if not profile:
            raise NotFoundError("Profile")

        profile.avatar_url = avatar_url
        await self.session.flush()
        await self.session.refresh(profile)
        await self.session.commit()

        return ProfileResponse.model_validate(profile)

    # ========================================
    # Account Deletion
    # ========================================

    async def delete_account(self, user_id: UUID) -> bool:
        """
        Soft delete user account.

        For GDPR compliance, we don't immediately hard delete.
        Instead, we:
        1. Deactivate the account
        2. Clear personal data (optional, for full compliance)
        3. Schedule hard delete after retention period

        Args:
            user_id: User's ID to delete

        Returns:
            True if account was deactivated
        """
        query = select(User).where(User.id == user_id)
        result = await self.session.execute(query)
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundError("User")

        # Soft delete - deactivate account
        user.is_active = False

        # Optionally clear personal data for GDPR
        # user.email = f"deleted_{user_id}@deleted.local"
        # if user.profile:
        #     user.profile.full_name = "Deleted User"
        #     user.profile.display_name = "Deleted"

        await self.session.flush()
        await self.session.commit()

        return True
