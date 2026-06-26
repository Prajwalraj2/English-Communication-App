"""
Security Utilities
==================

WHAT IT IS:
-----------
JWT token management and password hashing utilities for authentication.

WHY IT'S IMPORTANT:
-------------------
Proper security is critical - passwords must be hashed (never stored plain),
and JWTs must be signed and validated correctly.

WHAT IT DOES:
-------------
- Password hashing using bcrypt (industry standard)
- JWT access/refresh token creation and validation
- Token pair generation for login responses
"""

from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash using bcrypt.

    Args:
        plain_password: The plain text password to verify
        hashed_password: The bcrypt hash to check against

    Returns:
        True if password matches, False otherwise
    """
    password_bytes = plain_password.encode("utf-8")
    hash_bytes = hashed_password.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hash_bytes)


def get_password_hash(password: str) -> str:
    """
    Generate bcrypt hash for a password.

    Uses bcrypt with automatic salt generation.
    Cost factor is 12 (good balance of security and speed).

    Args:
        password: Plain text password to hash

    Returns:
        Bcrypt hash string
    """
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def create_access_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
    additional_claims: dict[str, Any] | None = None,
) -> str:
    """
    Create JWT access token.

    Args:
        subject: Token subject (usually user ID)
        expires_delta: Custom expiration time
        additional_claims: Additional claims to include in token

    Returns:
        Encoded JWT token
    """
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode: dict[str, Any] = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.now(UTC),
        "type": "access",
    }

    if additional_claims:
        to_encode.update(additional_claims)

    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def create_refresh_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create JWT refresh token.

    Args:
        subject: Token subject (usually user ID)
        expires_delta: Custom expiration time

    Returns:
        Encoded JWT refresh token
    """
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode: dict[str, Any] = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.now(UTC),
        "type": "refresh",
    }

    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_token(token: str) -> dict[str, Any]:
    """
    Decode and validate JWT token.

    Args:
        token: JWT token string

    Returns:
        Decoded token payload

    Raises:
        InvalidTokenError: If token is invalid
        TokenExpiredError: If token has expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return payload
    except jwt.ExpiredSignatureError as e:
        raise TokenExpiredError() from e
    except JWTError as e:
        raise InvalidTokenError() from e


def verify_access_token(token: str) -> dict[str, Any]:
    """
    Verify access token and return payload.

    Args:
        token: JWT access token

    Returns:
        Token payload

    Raises:
        InvalidTokenError: If token is not an access token
    """
    payload = decode_token(token)

    if payload.get("type") != "access":
        raise InvalidTokenError("Invalid token type")

    return payload


def verify_refresh_token(token: str) -> dict[str, Any]:
    """
    Verify refresh token and return payload.

    Args:
        token: JWT refresh token

    Returns:
        Token payload

    Raises:
        InvalidTokenError: If token is not a refresh token
    """
    payload = decode_token(token)

    if payload.get("type") != "refresh":
        raise InvalidTokenError("Invalid token type")

    return payload


def create_token_pair(
    subject: str | int,
    additional_claims: dict[str, Any] | None = None,
) -> dict[str, str]:
    """
    Create both access and refresh tokens.

    Args:
        subject: Token subject (usually user ID)
        additional_claims: Additional claims for access token

    Returns:
        Dictionary with access_token and refresh_token
    """
    return {
        "access_token": create_access_token(subject, additional_claims=additional_claims),
        "refresh_token": create_refresh_token(subject),
        "token_type": "bearer",
    }
