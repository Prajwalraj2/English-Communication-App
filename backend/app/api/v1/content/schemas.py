"""
Content Schemas
===============

WHAT IT IS:
-----------
Pydantic schemas for learning content - Topics, Scenarios,
Vocabulary Lists, and Daily Challenges.

WHY IT'S IMPORTANT:
-------------------
1. Input Validation: Ensures content data integrity
2. API Documentation: Auto-generates OpenAPI specs
3. Type Safety: Compile-time checks and IDE support
4. Response Consistency: Standardized content data format

WHAT IT DOES:
-------------
- Topic schemas for category browsing
- Scenario schemas for role-play practice
- Vocabulary schemas for word learning
- DailyChallenge schemas for daily engagement
"""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

# ============================================
# Base Configuration
# ============================================


class ContentBaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        use_enum_values=True,
    )


# ============================================
# Topic Schemas
# ============================================


class TopicResponse(ContentBaseSchema):
    """Topic data returned from API."""

    id: UUID
    name: str
    slug: str
    description: str | None = None
    icon: str | None = None
    color: str | None = None
    is_premium: bool = False
    is_active: bool = True
    display_order: int = 0
    created_at: datetime
    updated_at: datetime


class TopicWithScenarios(TopicResponse):
    """Topic with nested scenarios."""

    scenarios: list["ScenarioSummary"] = Field(default_factory=list)


class TopicSummary(ContentBaseSchema):
    """Minimal topic info for lists."""

    id: UUID
    name: str
    slug: str
    icon: str | None = None
    color: str | None = None
    is_premium: bool = False
    scenario_count: int = 0


# ============================================
# Scenario Schemas
# ============================================


class ScenarioResponse(ContentBaseSchema):
    """Full scenario data."""

    id: UUID
    topic_id: UUID
    name: str
    slug: str
    description: str | None = None
    difficulty: str = "intermediate"
    cefr_level: str | None = None
    system_prompt: str
    initial_message: str | None = None
    context: dict = Field(default_factory=dict)
    sample_prompts: list = Field(default_factory=list)
    vocabulary: list = Field(default_factory=list)
    is_premium: bool = False
    is_active: bool = True
    display_order: int = 0
    times_played: int = 0
    avg_rating: float | None = None
    created_at: datetime
    updated_at: datetime


class ScenarioSummary(ContentBaseSchema):
    """Minimal scenario info for lists."""

    id: UUID
    topic_id: UUID
    name: str
    slug: str
    description: str | None = None
    difficulty: str = "intermediate"
    cefr_level: str | None = None
    is_premium: bool = False
    times_played: int = 0
    avg_rating: float | None = None


class ScenarioDetail(ScenarioResponse):
    """Scenario with topic info."""

    topic: TopicSummary | None = None


# ============================================
# Vocabulary Schemas
# ============================================


class WordItem(ContentBaseSchema):
    """Single word in a vocabulary list."""

    word: str
    pronunciation: str | None = None
    definition: str
    example: str | None = None
    audio_url: str | None = None


class VocabularyListResponse(ContentBaseSchema):
    """Vocabulary list data."""

    id: UUID
    name: str
    slug: str
    description: str | None = None
    difficulty: str = "intermediate"
    cefr_level: str | None = None
    words: list[dict] = Field(default_factory=list)
    word_count: int = 0
    is_active: bool = True
    created_at: datetime
    updated_at: datetime


class VocabularyListSummary(ContentBaseSchema):
    """Minimal vocabulary list info."""

    id: UUID
    name: str
    slug: str
    difficulty: str = "intermediate"
    cefr_level: str | None = None
    word_count: int = 0


# ============================================
# Daily Challenge Schemas
# ============================================


class DailyChallengeResponse(ContentBaseSchema):
    """Daily challenge data."""

    id: UUID
    challenge_date: date
    title: str
    description: str | None = None
    challenge_type: str = "topic"
    content: dict = Field(default_factory=dict)
    topic_id: UUID | None = None
    scenario_id: UUID | None = None
    xp_reward: int = 50
    coin_reward: int = 10
    is_active: bool = True
    created_at: datetime


class DailyChallengeSummary(ContentBaseSchema):
    """Minimal challenge info."""

    id: UUID
    challenge_date: date
    title: str
    challenge_type: str = "topic"
    xp_reward: int = 50
    coin_reward: int = 10


# ============================================
# List Response Schemas
# ============================================


class TopicListResponse(ContentBaseSchema):
    """Paginated list of topics."""

    topics: list[TopicSummary]
    total: int


class ScenarioListResponse(ContentBaseSchema):
    """Paginated list of scenarios."""

    scenarios: list[ScenarioSummary]
    total: int
    page: int
    page_size: int
    has_more: bool


class VocabularyListListResponse(ContentBaseSchema):
    """Paginated list of vocabulary lists."""

    vocabulary_lists: list[VocabularyListSummary]
    total: int
