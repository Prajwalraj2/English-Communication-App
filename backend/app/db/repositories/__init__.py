"""
Database Repositories Package
=============================

WHAT IT IS:
-----------
Central export point for all repository classes. Repositories are the
data access layer that isolates business logic from database operations.

WHY IT'S IMPORTANT:
-------------------
1. Single import point: `from app.db.repositories import UserRepository`
2. Clean separation of data access from business logic
3. Makes testing easier with dependency injection
4. Consistent patterns across all data access

WHAT IT DOES:
-------------
Exports all repository classes for use in services and API handlers.
"""

from app.db.repositories.base import BaseRepository
from app.db.repositories.user_repository import (
    RefreshTokenRepository,
    UserRepository,
)

__all__ = [
    "BaseRepository",
    "UserRepository",
    "RefreshTokenRepository",
]
