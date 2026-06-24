"""
SQLAlchemy Base Model
=====================

WHAT IT IS:
-----------
Base class for all SQLAlchemy ORM models in the application.
Provides common functionality without forcing specific column types.

WHY IT'S IMPORTANT:
-------------------
1. Consistent table naming across all models
2. Utility methods for all models (to_dict, repr)
3. Single source of truth for SQLAlchemy configuration
4. Flexibility - models can define their own ID types (int vs UUID)

WHAT IT DOES:
-------------
- Automatic snake_case table naming from CamelCase class names
- to_dict() method for easy serialization
- __repr__ for debugging
- Does NOT define id/timestamps - models define their own for flexibility
"""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.

    Note: This base does NOT include id or timestamp columns.
    Each model defines its own primary key (allows int vs UUID flexibility).
    Use TimestampMixin for timestamp columns.
    """

    # Generate __tablename__ automatically from class name
    @declared_attr.directive
    @classmethod
    def __tablename__(cls) -> str:
        """Generate table name from class name (CamelCase to snake_case)."""
        import re

        name = cls.__name__
        return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()

    def to_dict(self, exclude: set[str] | None = None) -> dict[str, Any]:
        """
        Convert model instance to dictionary.

        Args:
            exclude: Set of column names to exclude

        Returns:
            Dictionary representation of the model
        """
        exclude = exclude or set()
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
            if column.name not in exclude
        }

    def __repr__(self) -> str:
        """String representation of the model."""
        pk = getattr(self, "id", None)
        return f"<{self.__class__.__name__}(id={pk})>"


class TimestampMixin:
    """Mixin for models that need timestamp tracking without Base inheritance."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        server_default=func.now(),
        server_onupdate=func.now(),
        nullable=False,
    )
