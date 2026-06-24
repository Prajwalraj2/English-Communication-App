"""
Authentication Schemas
======================

WHAT IT IS:
-----------
Pydantic schemas (data transfer objects) for authentication endpoints.
These define the shape of request bodies and response data for all
auth-related API operations.

WHY IT'S IMPORTANT:
-------------------
1. Input Validation: Pydantic validates all incoming data automatically
2. Documentation: Schemas generate OpenAPI docs (Swagger UI)
3. Type Safety: IDE autocomplete and type checking
4. Serialization: Consistent JSON conversion for responses
5. Security: Ensures password never appears in responses

WHAT IT DOES:
-------------
Defines schemas for:
- Registration (email/password, phone, social login)
- Login (email/password, phone/OTP)
- Token responses (access token, refresh token)
- Token refresh and logout
- Password reset flow
- User info responses

Schema Naming Conventions:
- *Request: Input from client
- *Response: Output to client
- *Create/*Update: Internal data transformation
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.constants import ProficiencyLevel, UserRole


# ============================================
# Base Schemas
# ============================================

class AuthBaseSchema(BaseModel):
    """Base schema with common configuration for all auth schemas."""

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
    )


# ============================================
# Registration Schemas
# ============================================

class RegisterRequest(AuthBaseSchema):
    """
    Email/Password Registration Request

    Used when a user signs up with email and password.
    Creates account in unverified state until email is confirmed.
    """

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,  # bcrypt limit
        description="Password (min 8 chars, must include number and letter)",
        examples=["SecurePass123!"],
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="User's full name",
        examples=["Rahul Sharma"],
    )

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """
        Validate password meets security requirements.

        Requirements:
        - At least 8 characters (enforced by min_length)
        - Contains at least one letter
        - Contains at least one number
        """
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one number")
        return v


class RegisterWithPhoneRequest(AuthBaseSchema):
    """
    Phone Number Registration Request

    Used for phone-based registration (OTP verification separate).
    Common in India where phone is primary identifier.
    """

    phone: str = Field(
        ...,
        pattern=r"^\+?[1-9]\d{9,14}$",
        description="Phone number with country code",
        examples=["+919876543210"],
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="User's full name",
    )


class SocialLoginRequest(AuthBaseSchema):
    """
    Social Login Request (Google/Apple)

    Used when user authenticates via OAuth provider.
    The token is verified server-side with the provider.
    """

    provider: str = Field(
        ...,
        pattern="^(google|apple)$",
        description="OAuth provider name",
        examples=["google"],
    )
    id_token: str = Field(
        ...,
        description="ID token from OAuth provider",
    )

    # Optional profile info (may come from provider)
    email: EmailStr | None = Field(
        default=None,
        description="Email from OAuth provider",
    )
    full_name: str | None = Field(
        default=None,
        description="Name from OAuth provider",
    )


# ============================================
# Login Schemas
# ============================================

class LoginRequest(AuthBaseSchema):
    """
    Email/Password Login Request

    Standard login with email and password.
    Returns access token and refresh token on success.
    """

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        description="User's password",
    )
    device_info: dict | None = Field(
        default=None,
        description="Optional device information for session tracking",
        examples=[{"device": "iPhone 14", "os": "iOS 17"}],
    )


class LoginWithPhoneRequest(AuthBaseSchema):
    """
    Phone/OTP Login Request

    Login using phone number and OTP.
    OTP must be requested first via separate endpoint.
    """

    phone: str = Field(
        ...,
        pattern=r"^\+?[1-9]\d{9,14}$",
        description="Phone number with country code",
    )
    otp: str = Field(
        ...,
        min_length=6,
        max_length=6,
        description="6-digit OTP sent to phone",
    )
    device_info: dict | None = Field(
        default=None,
        description="Optional device information",
    )


# ============================================
# Token Schemas
# ============================================

class TokenResponse(AuthBaseSchema):
    """
    Authentication Token Response

    Returned after successful login or registration.
    Contains both access token (short-lived) and refresh token (long-lived).
    """

    access_token: str = Field(
        ...,
        description="JWT access token for API authorization",
    )
    refresh_token: str = Field(
        ...,
        description="JWT refresh token for obtaining new access tokens",
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer')",
    )
    expires_in: int = Field(
        ...,
        description="Access token expiration time in seconds",
        examples=[1800],  # 30 minutes
    )


class TokenRefreshRequest(AuthBaseSchema):
    """
    Token Refresh Request

    Used to get a new access token using a valid refresh token.
    The refresh token itself may also be rotated for security.
    """

    refresh_token: str = Field(
        ...,
        description="Valid refresh token",
    )


class TokenRefreshResponse(AuthBaseSchema):
    """
    Token Refresh Response

    Returns new access token and optionally a new refresh token
    (if token rotation is enabled).
    """

    access_token: str = Field(
        ...,
        description="New JWT access token",
    )
    refresh_token: str | None = Field(
        default=None,
        description="New refresh token (if rotated)",
    )
    token_type: str = Field(
        default="bearer",
    )
    expires_in: int = Field(
        ...,
        description="Access token expiration time in seconds",
    )


# ============================================
# Logout Schemas
# ============================================

class LogoutRequest(AuthBaseSchema):
    """
    Logout Request

    Revokes the refresh token to prevent future use.
    Access token will expire naturally (short-lived).
    """

    refresh_token: str = Field(
        ...,
        description="Refresh token to revoke",
    )


class LogoutAllRequest(AuthBaseSchema):
    """
    Logout All Devices Request

    Revokes ALL refresh tokens for the user.
    Use when user wants to sign out everywhere or suspects compromise.
    """

    # No fields needed - uses current user from auth
    pass


# ============================================
# Password Reset Schemas
# ============================================

class PasswordResetRequest(AuthBaseSchema):
    """
    Password Reset Request (Step 1)

    Initiates password reset by sending reset link/code to email.
    """

    email: EmailStr = Field(
        ...,
        description="Email address for password reset",
    )


class PasswordResetConfirm(AuthBaseSchema):
    """
    Password Reset Confirmation (Step 2)

    Completes password reset using the token from email.
    """

    token: str = Field(
        ...,
        description="Password reset token from email",
    )
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=72,
        description="New password",
    )

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets security requirements."""
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one number")
        return v


class ChangePasswordRequest(AuthBaseSchema):
    """
    Change Password Request

    For authenticated users to change their password.
    Requires current password for verification.
    """

    current_password: str = Field(
        ...,
        description="Current password for verification",
    )
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=72,
        description="New password",
    )

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets security requirements."""
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one number")
        return v


# ============================================
# User Response Schemas
# ============================================

class UserResponse(AuthBaseSchema):
    """
    Basic User Response

    Minimal user information returned after auth operations.
    Does NOT include sensitive fields like password_hash.
    """

    id: UUID = Field(..., description="User's unique identifier")
    email: str | None = Field(None, description="User's email")
    phone: str | None = Field(None, description="User's phone number")
    role: str = Field(..., description="User's role")
    is_verified: bool = Field(..., description="Email/phone verification status")
    created_at: datetime = Field(..., description="Account creation timestamp")


class UserWithProfileResponse(AuthBaseSchema):
    """
    User Response with Profile Information

    Extended user information including profile details.
    Used for "get current user" endpoint.
    """

    id: UUID
    email: str | None
    phone: str | None
    role: str
    is_verified: bool
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime

    # Profile fields (flattened for convenience)
    full_name: str | None = None
    display_name: str | None = None
    avatar_url: str | None = None
    native_language: str = "hi"
    current_level: str = ProficiencyLevel.A2.value
    target_level: str = ProficiencyLevel.B1.value
    daily_goal_minutes: int = 10
    timezone: str = "Asia/Kolkata"


class AuthResponse(AuthBaseSchema):
    """
    Complete Authentication Response

    Returned after successful registration or login.
    Includes tokens and user information.
    """

    user: UserResponse
    tokens: TokenResponse
    message: str = Field(
        default="Authentication successful",
        description="Status message",
    )


# ============================================
# Verification Schemas
# ============================================

class VerifyEmailRequest(AuthBaseSchema):
    """Email verification with token from email link."""

    token: str = Field(..., description="Email verification token")


class RequestOTPRequest(AuthBaseSchema):
    """Request OTP for phone verification or login."""

    phone: str = Field(
        ...,
        pattern=r"^\+?[1-9]\d{9,14}$",
        description="Phone number to send OTP",
    )
    purpose: str = Field(
        default="login",
        pattern="^(login|verify|reset)$",
        description="Purpose of OTP",
    )


class VerifyOTPRequest(AuthBaseSchema):
    """Verify OTP for phone number."""

    phone: str = Field(
        ...,
        pattern=r"^\+?[1-9]\d{9,14}$",
        description="Phone number",
    )
    otp: str = Field(
        ...,
        min_length=6,
        max_length=6,
        description="6-digit OTP",
    )
