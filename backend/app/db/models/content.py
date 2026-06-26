"""
Content Database Models
=======================

WHAT IT IS:
-----------
SQLAlchemy ORM models for learning content - Topics, Scenarios,
Vocabulary Lists, and Daily Challenges.

WHY IT'S IMPORTANT:
-------------------
1. Topics organize content into learnable categories
2. Scenarios provide role-play contexts for practice
3. Vocabulary helps users build their word knowledge
4. Daily Challenges keep users engaged with fresh content

WHAT IT DOES:
-------------
- Topic: Category for grouping scenarios (e.g., "Business", "Travel")
- Scenario: Role-play context with AI persona and prompts
- VocabularyList: Collection of words with definitions
- DailyChallenge: Daily themed practice content

Relationships:
- Topic -> many Scenarios
- Topic -> many Conversations (via topic_id)
"""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Topic(Base):
    """
    Topic Model - Content Category

    WHY IT'S IMPORTANT:
    -------------------
    Topics organize scenarios and lessons into learnable categories.
    Users can browse topics to find practice areas of interest.

    EXAMPLES:
    - Business English
    - Travel & Tourism
    - Daily Life
    - Academic English
    - Job Interviews
    """

    __tablename__ = "topics"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Core Fields
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        doc="Display name of the topic",
    )
    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
        doc="URL-friendly identifier",
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Topic description for users",
    )

    # Visual
    icon: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        doc="Icon name or emoji",
    )
    color: Mapped[str | None] = mapped_column(
        String(7),
        nullable=True,
        doc="Hex color code (e.g., #FF5733)",
    )

    # Access Control
    is_premium: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        doc="Requires subscription",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        doc="Visible to users",
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Sort order in UI",
    )

    # Flexible Data
    extra_data: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Additional metadata",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    # Relationships
    scenarios: Mapped[list["Scenario"]] = relationship(
        "Scenario",
        back_populates="topic",
        cascade="all, delete-orphan",
        order_by="Scenario.display_order",
    )

    def __repr__(self) -> str:
        return f"<Topic(id={self.id}, name={self.name})>"


class Scenario(Base):
    """
    Scenario Model - Role-Play Context

    WHY IT'S IMPORTANT:
    -------------------
    Scenarios provide structured practice contexts with:
    - AI persona and behavior (system_prompt)
    - Conversation starters (initial_message)
    - Suggested user responses (sample_prompts)
    - Relevant vocabulary to practice

    EXAMPLES:
    - "Job Interview - Software Developer"
    - "Ordering at a Restaurant"
    - "Checking into a Hotel"
    - "Doctor Appointment"
    """

    __tablename__ = "scenarios"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Key
    topic_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("topics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Core Fields
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        doc="Display name",
    )
    slug: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
        doc="URL-friendly identifier (unique within topic)",
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Scenario description for users",
    )

    # Difficulty
    difficulty: Mapped[str] = mapped_column(
        String(20),
        default="intermediate",
        doc="beginner, intermediate, advanced",
    )
    cefr_level: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        doc="CEFR level (A1, A2, B1, B2, C1, C2)",
    )

    # AI Configuration
    system_prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        doc="Instructions for AI behavior in this scenario",
    )
    initial_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="AI's opening message to start conversation",
    )
    context: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Additional context for AI (setting, characters, etc.)",
    )

    # User Assistance
    sample_prompts: Mapped[list] = mapped_column(
        JSONB,
        default=list,
        doc="Suggested responses for users",
    )
    vocabulary: Mapped[list] = mapped_column(
        JSONB,
        default=list,
        doc="Key vocabulary for this scenario",
    )

    # Access Control
    is_premium: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        doc="Requires subscription",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        doc="Visible to users",
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Sort order in topic",
    )

    # Analytics
    times_played: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Number of times practiced",
    )
    avg_rating: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        doc="Average user rating",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    # Relationships
    topic: Mapped["Topic"] = relationship(
        "Topic",
        back_populates="scenarios",
    )

    # Unique constraint: slug unique within topic
    __table_args__ = (
        UniqueConstraint("topic_id", "slug", name="uq_scenario_topic_slug"),
        Index("idx_scenario_difficulty", "difficulty"),
    )

    def __repr__(self) -> str:
        return f"<Scenario(id={self.id}, name={self.name})>"


class VocabularyList(Base):
    """
    Vocabulary List Model - Word Collections

    WHY IT'S IMPORTANT:
    -------------------
    Helps users build vocabulary through curated word lists.
    Each list contains words with definitions, examples, and audio.

    WORDS JSONB STRUCTURE:
    [
        {
            "word": "eloquent",
            "pronunciation": "/ˈeləkwənt/",
            "definition": "fluent or persuasive in speaking or writing",
            "example": "She gave an eloquent speech.",
            "audio_url": "https://..."
        }
    ]
    """

    __tablename__ = "vocabulary_lists"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Core Fields
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        doc="Display name",
    )
    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
        doc="URL-friendly identifier",
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="List description",
    )

    # Difficulty
    difficulty: Mapped[str] = mapped_column(
        String(20),
        default="intermediate",
        doc="beginner, intermediate, advanced",
    )
    cefr_level: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
        doc="CEFR level",
    )

    # Words Data
    words: Mapped[list] = mapped_column(
        JSONB,
        default=list,
        doc="Array of word objects",
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        doc="Visible to users",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    def __repr__(self) -> str:
        return f"<VocabularyList(id={self.id}, name={self.name})>"


class DailyChallenge(Base):
    """
    Daily Challenge Model - Daily Themed Content

    WHY IT'S IMPORTANT:
    -------------------
    Keeps users engaged with fresh, daily practice content.
    Each day has a unique challenge with conversation starters.

    CHALLENGE TYPES:
    - topic: Practice a specific topic
    - vocabulary: Learn new words
    - pronunciation: Focus on speaking clearly
    - grammar: Practice grammar rules
    """

    __tablename__ = "daily_challenges"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Date (unique per day)
    challenge_date: Mapped[date] = mapped_column(
        Date,
        unique=True,
        nullable=False,
        index=True,
        doc="The date this challenge is for",
    )

    # Core Fields
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        doc="Challenge title",
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Challenge description",
    )
    challenge_type: Mapped[str] = mapped_column(
        String(30),
        default="topic",
        doc="Type: topic, vocabulary, pronunciation, grammar",
    )

    # Content
    content: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Challenge content (prompts, words, etc.)",
    )

    # Optional Links
    topic_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("topics.id", ondelete="SET NULL"),
        nullable=True,
    )
    scenario_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("scenarios.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Rewards
    xp_reward: Mapped[int] = mapped_column(
        Integer,
        default=50,
        doc="XP earned for completing",
    )
    coin_reward: Mapped[int] = mapped_column(
        Integer,
        default=10,
        doc="Coins earned for completing",
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        doc="Challenge is available",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    def __repr__(self) -> str:
        return f"<DailyChallenge(id={self.id}, date={self.challenge_date})>"
