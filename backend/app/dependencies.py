"""
Global Dependencies

Shared dependencies used across the application.
"""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, InvalidTokenError
from app.core.security import verify_access_token
from app.db.session import get_db

# HTTP Bearer token security scheme
security = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(security)
    ] = None,
) -> UUID:
    """
    Extract and validate user ID from JWT token.

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        User ID (UUID) from token

    Raises:
        AuthenticationError: If no token provided
        InvalidTokenError: If token is invalid
    """
    if credentials is None:
        raise AuthenticationError("Authorization header required")

    try:
        payload = verify_access_token(credentials.credentials)
        user_id = payload.get("sub")
        if user_id is None:
            raise InvalidTokenError("Invalid token payload")
        return UUID(user_id)
    except ValueError as e:
        raise InvalidTokenError("Invalid user ID in token") from e


async def get_optional_user_id(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(security)
    ] = None,
) -> UUID | None:
    """
    Extract user ID from JWT token if present.

    Returns None if no token provided (for optional auth endpoints).

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        User ID (UUID) from token or None
    """
    if credentials is None:
        return None

    try:
        payload = verify_access_token(credentials.credentials)
        user_id = payload.get("sub")
        return UUID(user_id) if user_id else None
    except Exception:
        return None


# Type aliases for cleaner dependency injection
CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]
OptionalUserId = Annotated[UUID | None, Depends(get_optional_user_id)]
DBSession = Annotated[AsyncSession, Depends(get_db)]


async def get_request_id(
    x_request_id: Annotated[str | None, Header()] = None,
) -> str:
    """
    Get or generate request ID for tracing.

    Args:
        x_request_id: Request ID from header

    Returns:
        Request ID (from header or generated)
    """
    if x_request_id:
        return x_request_id

    from nanoid import generate

    return generate(size=21)


RequestId = Annotated[str, Depends(get_request_id)]
