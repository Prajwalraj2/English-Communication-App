"""
Authentication Service
======================

WHAT IT IS:
-----------
Business logic layer for authentication operations. This service sits
between the API routes and the database repositories, handling all
authentication-related business rules and workflows.

WHY IT'S IMPORTANT:
-------------------
1. Separation of Concerns: Business logic separate from HTTP handling
2. Reusability: Same logic can be used by API, WebSocket, background tasks
3. Testability: Business logic can be unit tested without HTTP
4. Security: Centralized place for auth security rules
5. Transaction Management: Service controls database transactions

WHAT IT DOES:
-------------
- User registration (email, phone, social login)
- Login authentication and token generation
- Token refresh and validation
- Password management (change, reset)
- Session management (logout, logout all)
- Account verification flows

Security Considerations:
- Passwords are hashed before storage (bcrypt)
- Refresh tokens are hashed in database
- Failed login attempts can be rate-limited (handled at API layer)
- Tokens have appropriate expiration times
"""

import hashlib
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.auth.schemas import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    TokenRefreshRequest,
    TokenRefreshResponse,
    TokenResponse,
    UserResponse,
)
from app.core.config import settings
from app.core.exceptions import (
    AlreadyExistsError,
    AuthenticationError,
    InvalidTokenError,
    NotFoundError,
    ValidationError,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
    verify_refresh_token,
)
from app.db.repositories.user_repository import RefreshTokenRepository, UserRepository


class AuthService:
    """
    Authentication Service

    Handles all authentication business logic including registration,
    login, token management, and password operations.

    Usage:
        async def login(db: AsyncSession, request: LoginRequest):
            service = AuthService(db)
            return await service.login(request)
    """

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize service with database session.

        Creates repository instances for data access.
        """
        self.session = session
        self.user_repo = UserRepository(session)
        self.token_repo = RefreshTokenRepository(session)

    # ========================================
    # Registration Methods
    # ========================================

    async def register(self, request: RegisterRequest) -> AuthResponse:
        """
        Register a new user with email and password.

        Workflow:
        1. Check if email already exists
        2. Hash the password
        3. Create user with profile and preferences
        4. Generate tokens
        5. Return auth response

        Args:
            request: Registration data (email, password, name)

        Returns:
            AuthResponse with user info and tokens

        Raises:
            AlreadyExistsError: If email is already registered
        """
        # Check email availability
        if await self.user_repo.email_exists(request.email):
            raise AlreadyExistsError("User", "Email is already registered")

        # Hash password - NEVER store plain text
        password_hash = get_password_hash(request.password)

        # Create user with profile and preferences
        user = await self.user_repo.create_user_with_profile(
            email=request.email,
            password_hash=password_hash,
            full_name=request.full_name,
        )

        # Generate authentication tokens
        tokens = await self._create_tokens(user.id)

        # Build response
        return AuthResponse(
            user=UserResponse(
                id=user.id,
                email=user.email,
                phone=user.phone,
                role=user.role,
                is_verified=user.is_verified,
                created_at=user.created_at,
            ),
            tokens=tokens,
            message="Registration successful. Please verify your email.",
        )

    # ========================================
    # Login Methods
    # ========================================

    async def login(
        self,
        request: LoginRequest,
        device_info: dict | None = None,
    ) -> AuthResponse:
        """
        Authenticate user with email and password.

        Workflow:
        1. Find user by email
        2. Verify password
        3. Check account status (active, not banned)
        4. Update last login timestamp
        5. Generate tokens
        6. Return auth response

        Args:
            request: Login credentials
            device_info: Optional device information for session tracking

        Returns:
            AuthResponse with user info and tokens

        Raises:
            AuthenticationError: If credentials are invalid or account is disabled
        """
        # Find user by email
        user = await self.user_repo.get_by_email(request.email)

        if not user:
            # Don't reveal whether email exists - security best practice
            raise AuthenticationError("Invalid email or password")

        # Verify password
        if not user.password_hash or not verify_password(
            request.password, user.password_hash
        ):
            raise AuthenticationError("Invalid email or password")

        # Check account status
        if not user.is_active:
            raise AuthenticationError("Account has been deactivated")

        if user.is_banned:
            raise AuthenticationError(
                f"Account has been banned: {user.ban_reason or 'Policy violation'}"
            )

        # Update last login timestamp
        await self.user_repo.update_last_login(user.id)

        # Generate tokens with device info for session tracking
        tokens = await self._create_tokens(
            user.id,
            device_info=request.device_info or device_info,
        )

        # Commit the transaction
        await self.session.commit()

        return AuthResponse(
            user=UserResponse(
                id=user.id,
                email=user.email,
                phone=user.phone,
                role=user.role,
                is_verified=user.is_verified,
                created_at=user.created_at,
            ),
            tokens=tokens,
            message="Login successful",
        )

    # ========================================
    # Token Management
    # ========================================

    async def refresh_tokens(
        self,
        request: TokenRefreshRequest,
    ) -> TokenRefreshResponse:
        """
        Refresh access token using refresh token.

        Workflow:
        1. Decode and validate refresh token
        2. Find token in database (check not revoked)
        3. Verify user still active
        4. Generate new access token
        5. Optionally rotate refresh token (security feature)

        Args:
            request: Contains refresh token

        Returns:
            New access token (and optionally new refresh token)

        Raises:
            InvalidTokenError: If refresh token is invalid or revoked
        """
        # Verify the JWT refresh token
        try:
            payload = verify_refresh_token(request.refresh_token)
        except Exception as e:
            raise InvalidTokenError("Invalid refresh token") from e

        # Hash token to look up in database
        token_hash = self._hash_token(request.refresh_token)

        # Find token in database
        stored_token = await self.token_repo.get_by_token_hash(token_hash)

        if not stored_token:
            raise InvalidTokenError("Refresh token not found or already revoked")

        if not stored_token.is_valid:
            raise InvalidTokenError("Refresh token has expired or been revoked")

        # Get user and verify still active
        user_id = UUID(payload["sub"])
        user = await self.user_repo.get(user_id)

        if not user or not user.can_login:
            raise InvalidTokenError("User account is not active")

        # Generate new access token
        new_access_token = create_access_token(
            subject=str(user_id),
            additional_claims={"role": user.role},
        )

        # Token rotation: revoke old, create new refresh token
        # This limits the damage if a refresh token is compromised
        await self.token_repo.revoke_token(token_hash)

        new_refresh_token = create_refresh_token(subject=str(user_id))
        new_token_hash = self._hash_token(new_refresh_token)

        expires_at = datetime.now(UTC) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        await self.token_repo.create_token(
            user_id=user_id,
            token_hash=new_token_hash,
            expires_at=expires_at,
            device_info=stored_token.device_info,  # Preserve device info
        )

        await self.session.commit()

        return TokenRefreshResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    # ========================================
    # Logout Methods
    # ========================================

    async def logout(self, refresh_token: str) -> bool:
        """
        Logout by revoking the refresh token.

        The access token will expire naturally (short-lived).

        Args:
            refresh_token: Token to revoke

        Returns:
            True if token was revoked
        """
        token_hash = self._hash_token(refresh_token)
        result = await self.token_repo.revoke_token(token_hash)
        await self.session.commit()
        return result

    async def logout_all_devices(self, user_id: UUID) -> int:
        """
        Logout from all devices by revoking all refresh tokens.

        Use when:
        - User explicitly requests it
        - Password is changed
        - Security breach suspected

        Args:
            user_id: User to logout

        Returns:
            Number of tokens revoked
        """
        count = await self.token_repo.revoke_all_user_tokens(user_id)
        await self.session.commit()
        return count

    # ========================================
    # Password Management
    # ========================================

    async def change_password(
        self,
        user_id: UUID,
        current_password: str,
        new_password: str,
    ) -> bool:
        """
        Change user's password.

        Requires current password verification.
        Optionally revokes all tokens (recommended for security).

        Args:
            user_id: User's ID
            current_password: Current password for verification
            new_password: New password to set

        Returns:
            True if password was changed

        Raises:
            AuthenticationError: If current password is wrong
            NotFoundError: If user not found
        """
        user = await self.user_repo.get(user_id)

        if not user:
            raise NotFoundError("User")

        # Verify current password
        if not user.password_hash or not verify_password(
            current_password, user.password_hash
        ):
            raise AuthenticationError("Current password is incorrect")

        # Hash and set new password
        new_hash = get_password_hash(new_password)
        await self.user_repo.update(user, password_hash=new_hash)

        # Security: Revoke all existing tokens (force re-login)
        await self.token_repo.revoke_all_user_tokens(user_id)

        await self.session.commit()
        return True

    # ========================================
    # User Retrieval
    # ========================================

    async def get_current_user(self, user_id: UUID):
        """
        Get current authenticated user's full information.

        Args:
            user_id: User's ID from JWT token

        Returns:
            User with profile information

        Raises:
            NotFoundError: If user not found
        """
        user = await self.user_repo.get_full_user(user_id)

        if not user:
            raise NotFoundError("User")

        return user

    # ========================================
    # Private Helper Methods
    # ========================================

    async def _create_tokens(
        self,
        user_id: UUID,
        device_info: dict | None = None,
    ) -> TokenResponse:
        """
        Create access and refresh token pair.

        Also stores refresh token hash in database for revocation support.

        Args:
            user_id: User's UUID
            device_info: Optional device information

        Returns:
            TokenResponse with both tokens
        """
        # Get user for role claim
        user = await self.user_repo.get(user_id)

        # Create access token with role claim
        access_token = create_access_token(
            subject=str(user_id),
            additional_claims={"role": user.role} if user else {},
        )

        # Create refresh token
        refresh_token = create_refresh_token(subject=str(user_id))

        # Hash refresh token for secure storage
        token_hash = self._hash_token(refresh_token)

        # Calculate expiration
        expires_at = datetime.now(UTC) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        # Store in database
        await self.token_repo.create_token(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            device_info=device_info,
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    def _hash_token(self, token: str) -> str:
        """
        Hash token for secure database storage.

        We use SHA-256 for tokens (not bcrypt like passwords) because:
        - Tokens are already high-entropy random strings
        - We need fast lookups during token refresh
        - Tokens are rotated frequently

        Args:
            token: Raw token string

        Returns:
            SHA-256 hash of token
        """
        return hashlib.sha256(token.encode()).hexdigest()
