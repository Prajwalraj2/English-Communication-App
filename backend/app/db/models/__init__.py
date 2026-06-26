"""
Database Models Package
=======================

WHAT IT IS:
-----------
Central export point for all SQLAlchemy ORM models. This module imports
and re-exports all database models to provide a clean interface for
other parts of the application.

WHY IT'S IMPORTANT:
-------------------
1. Single import point: `from app.db.models import User, UserProfile`
2. Ensures all models are loaded for Alembic migrations
3. Prevents circular import issues through centralized exports
4. Makes it easy to see all available models at a glance

WHAT IT DOES:
-------------
Imports all model classes and exposes them via __all__ for clean imports.
"""

from app.db.models.content import (
    DailyChallenge,
    Scenario,
    Topic,
    VocabularyList,
)
from app.db.models.conversation import (
    Conversation,
    ConversationMessage,
    FeedbackReport,
)
from app.db.models.progress import (
    DailyStats,
    SkillHistory,
    UserProgress,
    UserStreak,
)
from app.db.models.user import (
    RefreshToken,
    User,
    UserPreferences,
    UserProfile,
)

# Export all models - Add new models here as they're created
__all__ = [
    # User & Auth Models
    "User",
    "UserProfile",
    "UserPreferences",
    "RefreshToken",
    # Conversation Models
    "Conversation",
    "ConversationMessage",
    "FeedbackReport",
    # Content Models
    "Topic",
    "Scenario",
    "VocabularyList",
    "DailyChallenge",
    # Progress Models
    "UserProgress",
    "DailyStats",
    "UserStreak",
    "SkillHistory",
]
