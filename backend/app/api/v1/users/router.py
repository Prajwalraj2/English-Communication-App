"""
User Profile API Router
=======================

WHAT IT IS:
-----------
FastAPI router for user profile and preferences management endpoints.
All endpoints require authentication (valid JWT token).

WHY IT'S IMPORTANT:
-------------------
1. User Self-Service: Users manage their own profile and settings
2. Privacy: Each user can only access their own data
3. Customization: Preferences allow personalized app experience
4. GDPR Compliance: Users can view and delete their data

WHAT IT DOES:
-------------
Provides endpoints for:
- GET /profile - Get user's profile
- PATCH /profile - Update profile fields
- GET /preferences - Get app preferences
- PATCH /preferences - Update preferences
- GET /me/full - Get complete user data
- DELETE /me - Delete account (soft delete)

All endpoints use CurrentUserId dependency for authentication.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.users.schemas import (
    PreferencesResponse,
    PreferencesUpdate,
    ProfileResponse,
    ProfileUpdate,
    UserFullResponse,
)
from app.api.v1.users.service import UserService
from app.db.session import get_db
from app.dependencies import CurrentUserId
from app.schemas.responses import SuccessResponse

# Create router with prefix and tags
router = APIRouter(prefix="/users", tags=["Users"])


# ========================================
# Dependency: User Service
# ========================================


async def get_user_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserService:
    """Dependency injection for UserService."""
    return UserService(db)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


# ========================================
# Profile Endpoints
# ========================================


@router.get(
    "/profile",
    response_model=ProfileResponse,
    summary="Get user profile",
    description="""
    Get the current user's profile information.

    **Includes:**
    - Personal info (name, avatar, DOB)
    - Language settings
    - Learning goals and level
    - Timezone and location

    **Requires:** Valid access token
    """,
)
async def get_profile(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> ProfileResponse:
    """Get authenticated user's profile."""
    return await service.get_profile(user_id)


@router.patch(
    "/profile",
    response_model=ProfileResponse,
    summary="Update user profile",
    description="""
    Update the current user's profile.

    **Partial Update:** Only send fields you want to change.
    Fields not included in the request remain unchanged.

    **Updatable Fields:**
    - full_name, display_name, avatar_url
    - date_of_birth, gender
    - native_language, current_level, target_level
    - learning_goal, daily_goal_minutes
    - timezone, country_code

    **Requires:** Valid access token
    """,
)
async def update_profile(
    user_id: CurrentUserId,
    data: ProfileUpdate,
    service: UserServiceDep,
) -> ProfileResponse:
    """Update authenticated user's profile."""
    return await service.update_profile(user_id, data)


# ========================================
# Preferences Endpoints
# ========================================


@router.get(
    "/preferences",
    response_model=PreferencesResponse,
    summary="Get user preferences",
    description="""
    Get the current user's app preferences.

    **Includes:**
    - Notification settings
    - Theme and UI preferences
    - Voice and audio settings
    - Conversation style preferences
    - Privacy settings

    **Requires:** Valid access token
    """,
)
async def get_preferences(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> PreferencesResponse:
    """Get authenticated user's preferences."""
    return await service.get_preferences(user_id)


@router.patch(
    "/preferences",
    response_model=PreferencesResponse,
    summary="Update user preferences",
    description="""
    Update the current user's app preferences.

    **Partial Update:** Only send fields you want to change.

    **Updatable Fields:**
    - push_enabled, email_enabled, reminder_enabled, reminder_time
    - theme (light/dark/system)
    - voice_speed, voice_gender, auto_play_audio, show_transcript
    - conversation_style, correction_frequency, difficulty_adjustment
    - public_profile, show_on_leaderboard

    **Requires:** Valid access token
    """,
)
async def update_preferences(
    user_id: CurrentUserId,
    data: PreferencesUpdate,
    service: UserServiceDep,
) -> PreferencesResponse:
    """Update authenticated user's preferences."""
    return await service.update_preferences(user_id, data)


# ========================================
# Full User Data Endpoint
# ========================================


@router.get(
    "/me",
    response_model=UserFullResponse,
    summary="Get complete user data",
    description="""
    Get all user data including account info, profile, and preferences.

    **Use this for:**
    - Settings screen initial load
    - Profile page
    - Data export

    **Includes:**
    - Account info (email, role, verification status)
    - Full profile data
    - All preferences

    **Requires:** Valid access token
    """,
)
async def get_full_user(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> UserFullResponse:
    """Get authenticated user's complete data."""
    return await service.get_full_user(user_id)


# ========================================
# Account Deletion Endpoint
# ========================================


@router.delete(
    "/me",
    response_model=SuccessResponse,
    summary="Delete account",
    description="""
    Delete the current user's account.

    **Important:**
    - This is a soft delete (account is deactivated)
    - User can no longer login
    - Data may be retained for legal/compliance period
    - For full data deletion, contact support

    **Irreversible:** Account cannot be recovered after deletion.

    **Requires:** Valid access token
    """,
)
async def delete_account(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> SuccessResponse:
    """Delete authenticated user's account (soft delete)."""
    await service.delete_account(user_id)
    return SuccessResponse(message="Account has been deactivated. Sorry to see you go!")
