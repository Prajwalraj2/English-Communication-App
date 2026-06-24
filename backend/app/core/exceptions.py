"""
Custom Exception Classes

Application-specific exceptions with proper HTTP status codes
and structured error responses.
"""

from typing import Any

from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code or f"ERR_{status_code}"


# Authentication Exceptions
class AuthenticationError(AppException):
    """Raised when authentication fails."""

    def __init__(self, detail: str = "Could not validate credentials") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="AUTH_FAILED",
            headers={"WWW-Authenticate": "Bearer"},
        )


class InvalidTokenError(AppException):
    """Raised when token is invalid or expired."""

    def __init__(self, detail: str = "Invalid or expired token") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="INVALID_TOKEN",
            headers={"WWW-Authenticate": "Bearer"},
        )


class TokenExpiredError(AppException):
    """Raised when token has expired."""

    def __init__(self, detail: str = "Token has expired") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="TOKEN_EXPIRED",
            headers={"WWW-Authenticate": "Bearer"},
        )


# Authorization Exceptions
class PermissionDeniedError(AppException):
    """Raised when user lacks required permissions."""

    def __init__(self, detail: str = "Permission denied") -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="PERMISSION_DENIED",
        )


class InsufficientPrivilegesError(AppException):
    """Raised when user role is insufficient."""

    def __init__(
        self, detail: str = "Insufficient privileges for this operation"
    ) -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="INSUFFICIENT_PRIVILEGES",
        )


# Resource Exceptions
class NotFoundError(AppException):
    """Raised when resource is not found."""

    def __init__(self, resource: str = "Resource", detail: str | None = None) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail or f"{resource} not found",
            error_code="NOT_FOUND",
        )


class AlreadyExistsError(AppException):
    """Raised when resource already exists."""

    def __init__(self, resource: str = "Resource", detail: str | None = None) -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail or f"{resource} already exists",
            error_code="ALREADY_EXISTS",
        )


# Validation Exceptions
class ValidationError(AppException):
    """Raised for validation errors."""

    def __init__(self, detail: str, field: str | None = None) -> None:
        error_detail = f"{field}: {detail}" if field else detail
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_detail,
            error_code="VALIDATION_ERROR",
        )


class BadRequestError(AppException):
    """Raised for bad requests."""

    def __init__(self, detail: str = "Bad request") -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="BAD_REQUEST",
        )


# Rate Limiting Exceptions
class RateLimitExceededError(AppException):
    """Raised when rate limit is exceeded."""

    def __init__(
        self,
        detail: str = "Rate limit exceeded. Please try again later.",
        retry_after: int | None = None,
    ) -> None:
        headers = {"Retry-After": str(retry_after)} if retry_after else None
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            error_code="RATE_LIMIT_EXCEEDED",
            headers=headers,
        )


# Subscription Exceptions
class SubscriptionRequiredError(AppException):
    """Raised when feature requires subscription."""

    def __init__(
        self, detail: str = "This feature requires an active subscription"
    ) -> None:
        super().__init__(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=detail,
            error_code="SUBSCRIPTION_REQUIRED",
        )


class QuotaExceededError(AppException):
    """Raised when usage quota is exceeded."""

    def __init__(self, detail: str = "Usage quota exceeded for your plan") -> None:
        super().__init__(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=detail,
            error_code="QUOTA_EXCEEDED",
        )


# External Service Exceptions
class ExternalServiceError(AppException):
    """Raised when external service fails."""

    def __init__(
        self,
        service: str,
        detail: str | None = None,
    ) -> None:
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail or f"External service error: {service}",
            error_code="EXTERNAL_SERVICE_ERROR",
        )


class AIServiceError(ExternalServiceError):
    """Raised when AI service fails."""

    def __init__(self, service: str = "AI", detail: str | None = None) -> None:
        super().__init__(
            service=service,
            detail=detail or f"{service} service temporarily unavailable",
        )


class PaymentServiceError(ExternalServiceError):
    """Raised when payment service fails."""

    def __init__(self, detail: str | None = None) -> None:
        super().__init__(
            service="Payment",
            detail=detail or "Payment service error",
        )


# Database Exceptions
class DatabaseError(AppException):
    """Raised for database errors."""

    def __init__(self, detail: str = "Database error occurred") -> None:
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code="DATABASE_ERROR",
        )


# WebSocket Exceptions
class WebSocketError(Exception):
    """Base WebSocket exception."""

    def __init__(self, code: int, reason: str) -> None:
        self.code = code
        self.reason = reason
        super().__init__(reason)


class WebSocketAuthError(WebSocketError):
    """WebSocket authentication error."""

    def __init__(self, reason: str = "Authentication failed") -> None:
        super().__init__(code=4001, reason=reason)


class WebSocketConnectionError(WebSocketError):
    """WebSocket connection error."""

    def __init__(self, reason: str = "Connection error") -> None:
        super().__init__(code=4002, reason=reason)
