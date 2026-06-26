"""
User Profile & Preferences Schemas
===================================

WHAT IT IS:
-----------
Pydantic schemas for user profile and preferences management.
These define the request/response shapes for user-related API operations.

WHY IT'S IMPORTANT:
-------------------
1. Input Validation: Ensures data integrity before hitting the database
2. API Documentation: Auto-generates OpenAPI/Swagger docs
3. Type Safety: IDE support and compile-time checks
4. Response Consistency: Standardized output format

WHAT IT DOES:
-------------
- ProfileResponse: User profile data for display
- ProfileUpdate: Partial update for profile fields
- PreferencesResponse: User app preferences
- PreferencesUpdate: Partial update for preferences
- UserFullResponse: Complete user data (profile + preferences)
"""

from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import ProficiencyLevel

# ============================================
# Base Configuration
# ============================================


class UserBaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
    )


# ============================================
# Profile Schemas
# ============================================


class ProfileResponse(UserBaseSchema):
    """
    User Profile Response

    Contains personal information and learning settings.
    Returned when fetching user profile.
    """

    id: UUID = Field(..., description="Profile ID")
    user_id: UUID = Field(..., description="Associated user ID")

    # Personal Info
    full_name: str | None = Field(None, description="User's full name")
    display_name: str | None = Field(None, description="Display name shown in app")
    avatar_url: str | None = Field(None, description="Profile picture URL")
    date_of_birth: date | None = Field(None, description="Date of birth")
    gender: str | None = Field(None, description="Gender")

    # Language & Learning
    native_language: str = Field("hi", description="Native language code")
    current_level: str = Field(
        ProficiencyLevel.A2.value,
        description="Current English proficiency (CEFR)",
    )
    target_level: str = Field(
        ProficiencyLevel.B1.value,
        description="Target English proficiency (CEFR)",
    )
    learning_goal: str | None = Field(None, description="Personal learning goal")
    daily_goal_minutes: int = Field(10, description="Daily practice goal in minutes")

    # Location
    timezone: str = Field("Asia/Kolkata", description="User's timezone")
    country_code: str | None = Field(None, description="2-letter country code")

    # Timestamps
    created_at: datetime
    updated_at: datetime


class ProfileUpdate(UserBaseSchema):
    """
    Profile Update Request

    All fields are optional - only provided fields are updated.
    This enables partial updates (PATCH semantics).
    """

    full_name: str | None = Field(
        None,
        min_length=2,
        max_length=100,
        description="User's full name",
    )
    display_name: str | None = Field(
        None,
        min_length=2,
        max_length=50,
        description="Display name",
    )
    avatar_url: str | None = Field(None, description="Profile picture URL")
    date_of_birth: date | None = Field(None, description="Date of birth")
    gender: str | None = Field(
        None,
        pattern="^(male|female|other|prefer_not_to_say)$",
        description="Gender",
    )

    # Language & Learning
    native_language: str | None = Field(
        None,
        min_length=2,
        max_length=10,
        description="Native language code (e.g., 'hi', 'ta', 'te')",
    )
    current_level: str | None = Field(
        None,
        pattern="^(A1|A2|B1|B2|C1|C2)$",
        description="Current CEFR level",
    )
    target_level: str | None = Field(
        None,
        pattern="^(A1|A2|B1|B2|C1|C2)$",
        description="Target CEFR level",
    )
    learning_goal: str | None = Field(
        None,
        max_length=500,
        description="Personal learning goal",
    )
    daily_goal_minutes: int | None = Field(
        None,
        ge=5,
        le=120,
        description="Daily goal (5-120 minutes)",
    )

    # Location
    timezone: str | None = Field(
        None,
        max_length=50,
        description="Timezone (e.g., 'Asia/Kolkata')",
    )
    country_code: str | None = Field(
        None,
        min_length=2,
        max_length=2,
        description="2-letter country code",
    )


# ============================================
# Preferences Schemas
# ============================================


class PreferencesResponse(UserBaseSchema):
    """
    User Preferences Response

    Contains app settings and customization options.
    """

    id: UUID = Field(..., description="Preferences ID")
    user_id: UUID = Field(..., description="Associated user ID")

    # Notifications
    push_enabled: bool = Field(True, description="Push notifications enabled")
    email_enabled: bool = Field(True, description="Email notifications enabled")
    reminder_enabled: bool = Field(True, description="Daily reminders enabled")
    reminder_time: time | None = Field(None, description="Daily reminder time")

    # UI
    theme: str = Field("system", description="App theme (light/dark/system)")

    # Voice & Audio
    voice_speed: float = Field(1.0, description="TTS playback speed (0.5-2.0)")
    voice_gender: str = Field("female", description="Preferred AI voice gender")
    auto_play_audio: bool = Field(True, description="Auto-play AI responses")
    show_transcript: bool = Field(True, description="Show text transcript")

    # Conversation
    conversation_style: str = Field(
        "friendly",
        description="AI conversation style",
    )
    correction_frequency: str = Field(
        "balanced",
        description="How often AI corrects mistakes",
    )
    difficulty_adjustment: bool = Field(
        True,
        description="Auto-adjust difficulty based on performance",
    )

    # Privacy
    public_profile: bool = Field(False, description="Profile visible to others")
    show_on_leaderboard: bool = Field(True, description="Appear on leaderboard")

    # Timestamps
    created_at: datetime
    updated_at: datetime


class PreferencesUpdate(UserBaseSchema):
    """
    Preferences Update Request

    All fields optional for partial updates.
    """

    # Notifications
    push_enabled: bool | None = None
    email_enabled: bool | None = None
    reminder_enabled: bool | None = None
    reminder_time: time | None = None

    # UI
    theme: str | None = Field(
        None,
        pattern="^(light|dark|system)$",
        description="App theme",
    )

    # Voice & Audio
    voice_speed: float | None = Field(
        None,
        ge=0.5,
        le=2.0,
        description="Playback speed (0.5-2.0)",
    )
    voice_gender: str | None = Field(
        None,
        pattern="^(male|female)$",
        description="Voice gender",
    )
    auto_play_audio: bool | None = None
    show_transcript: bool | None = None

    # Conversation
    conversation_style: str | None = Field(
        None,
        pattern="^(friendly|professional|casual|formal)$",
        description="Conversation style",
    )
    correction_frequency: str | None = Field(
        None,
        pattern="^(minimal|balanced|frequent)$",
        description="Correction frequency",
    )
    difficulty_adjustment: bool | None = None

    # Privacy
    public_profile: bool | None = None
    show_on_leaderboard: bool | None = None


# ============================================
# Combined User Schemas
# ============================================


class UserSummary(UserBaseSchema):
    """
    Minimal user info for lists and references.

    Used in leaderboards, conversation history, etc.
    """

    id: UUID
    display_name: str | None
    avatar_url: str | None
    current_level: str


class UserFullResponse(UserBaseSchema):
    """
    Complete User Response

    Includes user account info, profile, and preferences.
    Used for full user data fetch (e.g., settings screen).
    """

    # Account Info
    id: UUID
    email: str | None
    phone: str | None
    role: str
    is_verified: bool
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime

    # Nested profile and preferences
    profile: ProfileResponse | None = None
    preferences: PreferencesResponse | None = None


# ============================================
# Avatar Upload Schema
# ============================================


class AvatarUploadResponse(UserBaseSchema):
    """Response after avatar upload."""

    avatar_url: str = Field(..., description="URL of uploaded avatar")
    message: str = Field(default="Avatar uploaded successfully")
