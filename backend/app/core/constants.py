"""
Application Constants

Centralized constants used throughout the application.
"""

from enum import Enum


class Environment(str, Enum):
    """Application environments."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"


class UserRole(str, Enum):
    """User roles for authorization."""

    USER = "user"
    PREMIUM = "premium"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class SubscriptionTier(str, Enum):
    """Subscription tiers."""

    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"


class SubscriptionStatus(str, Enum):
    """Subscription statuses."""

    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    PAUSED = "paused"
    TRIAL = "trial"


class ConversationMode(str, Enum):
    """Conversation practice modes."""

    FREE_TALK = "free_talk"
    SCENARIO = "scenario"
    TOPIC = "topic"
    VOCABULARY = "vocabulary"
    GRAMMAR = "grammar"
    PRONUNCIATION = "pronunciation"


class ConversationStatus(str, Enum):
    """Conversation statuses."""

    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"
    ERROR = "error"


class MessageRole(str, Enum):
    """Message roles in conversation."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ProficiencyLevel(str, Enum):
    """English proficiency levels (CEFR)."""

    A1 = "A1"  # Beginner
    A2 = "A2"  # Elementary
    B1 = "B1"  # Intermediate
    B2 = "B2"  # Upper Intermediate
    C1 = "C1"  # Advanced
    C2 = "C2"  # Proficient


class FeedbackType(str, Enum):
    """Types of feedback provided."""

    PRONUNCIATION = "pronunciation"
    GRAMMAR = "grammar"
    VOCABULARY = "vocabulary"
    FLUENCY = "fluency"
    COHERENCE = "coherence"


class NotificationType(str, Enum):
    """Notification types."""

    STREAK_REMINDER = "streak_reminder"
    ACHIEVEMENT = "achievement"
    DAILY_GOAL = "daily_goal"
    SUBSCRIPTION = "subscription"
    PROMOTIONAL = "promotional"
    SYSTEM = "system"


class PaymentProvider(str, Enum):
    """Payment providers."""

    RAZORPAY = "razorpay"
    STRIPE = "stripe"


class PaymentStatus(str, Enum):
    """Payment statuses."""

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class AchievementCategory(str, Enum):
    """Achievement categories."""

    STREAK = "streak"
    CONVERSATIONS = "conversations"
    VOCABULARY = "vocabulary"
    PRONUNCIATION = "pronunciation"
    LEVEL = "level"
    SOCIAL = "social"


# API Response Messages
class ResponseMessage:
    """Standard API response messages."""

    SUCCESS = "Operation completed successfully"
    CREATED = "Resource created successfully"
    UPDATED = "Resource updated successfully"
    DELETED = "Resource deleted successfully"
    NOT_FOUND = "Resource not found"
    UNAUTHORIZED = "Authentication required"
    FORBIDDEN = "Permission denied"
    VALIDATION_ERROR = "Validation error"
    INTERNAL_ERROR = "Internal server error"


# Pagination Defaults
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache TTL (in seconds)
CACHE_TTL_SHORT = 60  # 1 minute
CACHE_TTL_MEDIUM = 300  # 5 minutes
CACHE_TTL_LONG = 3600  # 1 hour
CACHE_TTL_DAY = 86400  # 24 hours

# Rate Limiting
RATE_LIMIT_CONVERSATION_PER_MINUTE = 10
RATE_LIMIT_API_PER_MINUTE = 100

# Audio Constraints
MAX_AUDIO_DURATION_SECONDS = 120  # 2 minutes
MAX_AUDIO_FILE_SIZE_MB = 10
SUPPORTED_AUDIO_FORMATS = ["wav", "mp3", "ogg", "webm", "m4a"]

# Free Tier Limits
FREE_TIER_CONVERSATIONS_PER_DAY = 3
FREE_TIER_MINUTES_PER_DAY = 15
FREE_TIER_MAX_CONVERSATION_LENGTH = 5  # minutes

# XP System
XP_PER_CONVERSATION = 10
XP_PER_MINUTE = 5
XP_STREAK_BONUS_MULTIPLIER = 1.5
XP_PERFECT_PRONUNCIATION_BONUS = 20
