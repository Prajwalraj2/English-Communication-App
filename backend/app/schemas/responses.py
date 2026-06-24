"""
Standard Response Schemas

Consistent response formats for the API.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

from app.schemas.base import BaseSchema

T = TypeVar("T")


class SuccessResponse(BaseSchema, Generic[T]):
    """Standard success response wrapper."""

    success: bool = True
    message: str = "Operation completed successfully"
    data: T | None = None


class ErrorDetail(BaseModel):
    """Error detail structure."""

    field: str | None = None
    message: str
    code: str | None = None


class ErrorResponse(BaseSchema):
    """Standard error response wrapper."""

    success: bool = False
    message: str
    error_code: str | None = None
    errors: list[ErrorDetail] | None = None


class PaginationMeta(BaseModel):
    """Pagination metadata."""

    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)
    total_items: int = Field(ge=0)
    total_pages: int = Field(ge=0)
    has_next: bool
    has_previous: bool


class PaginatedResponse(BaseSchema, Generic[T]):
    """Paginated response wrapper."""

    success: bool = True
    data: list[T]
    pagination: PaginationMeta


class HealthResponse(BaseSchema):
    """Health check response."""

    status: str = "healthy"
    version: str
    environment: str
    database: str = "connected"
    redis: str = "connected"
