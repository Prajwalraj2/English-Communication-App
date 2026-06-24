"""
Authentication API Router
=========================

WHAT IT IS:
-----------
FastAPI router that defines HTTP endpoints for authentication operations.
This is the entry point for all auth-related API requests from clients.

WHY IT'S IMPORTANT:
-------------------
1. API Contract: Defines the public interface for authentication
2. Request Handling: Validates input, calls service, formats response
3. Documentation: Generates OpenAPI/Swagger docs automatically
4. Error Handling: Converts exceptions to proper HTTP responses
5. Security: Protects endpoints with authentication where needed

WHAT IT DOES:
-------------
Provides endpoints for:
- POST /register - Create new account
- POST /login - Authenticate and get tokens
- POST /refresh - Get new access token
- POST /logout - Revoke refresh token
- POST /logout-all - Revoke all sessions
- GET /me - Get current user info
- POST /change-password - Update password

Endpoint Design Principles:
- RESTful where practical (but auth is action-based)
- Consistent response format (success/error)
- Proper HTTP status codes
- Rate limiting on sensitive endpoints (TODO)
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.auth.schemas import (
    AuthResponse,
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    RegisterRequest,
    TokenRefreshRequest,
    TokenRefreshResponse,
    UserWithProfileResponse,
)
from app.api.v1.auth.service import AuthService
from app.core.constants import ProficiencyLevel
from app.db.session import get_db
from app.dependencies import CurrentUserId
from app.schemas.responses import SuccessResponse

# Create router with prefix and tags for OpenAPI organization
router = APIRouter(prefix="/auth", tags=["Authentication"])


# ========================================
# Dependency: Auth Service
# ========================================

async def get_auth_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AuthService:
    """
    Dependency injection for AuthService.

    Creates a new AuthService instance with the current database session.
    This ensures each request gets its own service instance with
    proper transaction isolation.
    """
    return AuthService(db)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


# ========================================
# Registration Endpoints
# ========================================

@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="""
    Create a new user account with email and password.

    **Requirements:**
    - Email must be unique and valid format
    - Password must be at least 8 characters with letter and number
    - Full name is required

    **Returns:**
    - User information
    - Access token (30 min expiry)
    - Refresh token (7 day expiry)

    **Note:** Email verification is required for full access (separate endpoint).
    """,
)
async def register(
    request: RegisterRequest,
    service: AuthServiceDep,
) -> AuthResponse:
    """
    Register a new user with email and password.

    Creates user account with:
    - Hashed password (bcrypt)
    - Default profile settings
    - Default preferences
    - Initial tokens for immediate login
    """
    return await service.register(request)


# ========================================
# Login Endpoints
# ========================================

@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Login with email and password",
    description="""
    Authenticate user and receive access tokens.

    **Process:**
    1. Validates credentials
    2. Checks account status (active, not banned)
    3. Updates last login timestamp
    4. Returns tokens for API access

    **Security:**
    - Rate limited (TODO: implement)
    - Brute force protection (TODO: implement)
    - Device info tracked for suspicious activity
    """,
)
async def login(
    request: LoginRequest,
    service: AuthServiceDep,
) -> AuthResponse:
    """
    Authenticate user with email and password.

    Returns access and refresh tokens on success.
    Access token should be used in Authorization header.
    """
    return await service.login(request)


# ========================================
# Token Management Endpoints
# ========================================

@router.post(
    "/refresh",
    response_model=TokenRefreshResponse,
    summary="Refresh access token",
    description="""
    Get a new access token using a valid refresh token.

    **Token Rotation:**
    - Old refresh token is revoked
    - New refresh token is issued
    - This limits damage from token theft

    **When to use:**
    - When access token expires (401 response)
    - Proactively before expiration for seamless UX
    """,
)
async def refresh_token(
    request: TokenRefreshRequest,
    service: AuthServiceDep,
) -> TokenRefreshResponse:
    """
    Refresh access token using refresh token.

    Implements token rotation for security - the refresh token
    is also rotated on each use.
    """
    return await service.refresh_tokens(request)


# ========================================
# Logout Endpoints
# ========================================

@router.post(
    "/logout",
    response_model=SuccessResponse,
    summary="Logout (revoke refresh token)",
    description="""
    Logout by revoking the refresh token.

    **Note:**
    - Access token remains valid until expiration
    - For immediate invalidation, use short access token expiry
    - Call this when user explicitly logs out
    """,
)
async def logout(
    request: LogoutRequest,
    service: AuthServiceDep,
) -> SuccessResponse:
    """
    Logout by revoking the provided refresh token.

    The access token will expire naturally.
    """
    await service.logout(request.refresh_token)
    return SuccessResponse(message="Logged out successfully")


@router.post(
    "/logout-all",
    response_model=SuccessResponse,
    summary="Logout from all devices",
    description="""
    Revoke all refresh tokens for the current user.

    **Use cases:**
    - User requests "sign out everywhere"
    - Password change (automatic)
    - Security breach suspected

    **Requires:** Valid access token (must be logged in)
    """,
)
async def logout_all_devices(
    user_id: CurrentUserId,
    service: AuthServiceDep,
) -> SuccessResponse:
    """
    Logout from all devices by revoking all refresh tokens.

    Requires authentication - user must have valid access token.
    """
    count = await service.logout_all_devices(user_id)
    return SuccessResponse(
        message=f"Logged out from {count} device(s)",
        data={"devices_logged_out": count},
    )


# ========================================
# Current User Endpoints
# ========================================

@router.get(
    "/me",
    response_model=UserWithProfileResponse,
    summary="Get current user",
    description="""
    Get the currently authenticated user's information.

    **Includes:**
    - Basic user info (id, email, role)
    - Profile information (name, avatar, level)
    - Account status

    **Requires:** Valid access token
    """,
)
async def get_current_user(
    user_id: CurrentUserId,
    service: AuthServiceDep,
) -> UserWithProfileResponse:
    """
    Get current authenticated user's full information.

    Returns user with profile data for displaying in UI.
    """
    user = await service.get_current_user(user_id)

    # Build response with profile data
    return UserWithProfileResponse(
        id=user.id,
        email=user.email,
        phone=user.phone,
        role=user.role,
        is_verified=user.is_verified,
        is_active=user.is_active,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
        full_name=user.profile.full_name if user.profile else None,
        display_name=user.profile.display_name if user.profile else None,
        avatar_url=user.profile.avatar_url if user.profile else None,
        native_language=user.profile.native_language if user.profile else "hi",
        current_level=user.profile.current_level if user.profile else ProficiencyLevel.A2.value,
        target_level=user.profile.target_level if user.profile else ProficiencyLevel.B1.value,
        daily_goal_minutes=user.profile.daily_goal_minutes if user.profile else 10,
        timezone=user.profile.timezone if user.profile else "Asia/Kolkata",
    )


# ========================================
# Password Management Endpoints
# ========================================

@router.post(
    "/change-password",
    response_model=SuccessResponse,
    summary="Change password",
    description="""
    Change the current user's password.

    **Requirements:**
    - Must provide current password
    - New password must meet security requirements

    **Side effects:**
    - All refresh tokens are revoked (security measure)
    - User must login again on all devices

    **Requires:** Valid access token
    """,
)
async def change_password(
    request: ChangePasswordRequest,
    user_id: CurrentUserId,
    service: AuthServiceDep,
) -> SuccessResponse:
    """
    Change password for authenticated user.

    Requires current password verification.
    Revokes all tokens after change.
    """
    await service.change_password(
        user_id=user_id,
        current_password=request.current_password,
        new_password=request.new_password,
    )
    return SuccessResponse(
        message="Password changed successfully. Please login again."
    )
