"""
Progress Database Models
========================

WHAT IT IS:
-----------
SQLAlchemy ORM models for tracking user learning progress.
Includes skill scores, daily stats, streaks, and history.

WHY IT'S IMPORTANT:
-------------------
1. Motivation: Shows users their improvement over time
2. Gamification: Streaks and stats drive engagement
3. Personalization: Helps AI adapt to user level
4. Analytics: Provides insights into learning patterns

WHAT IT DOES:
-------------
- UserProgress: Overall skill scores and levels
- DailyStats: Per-day practice statistics
- UserStreak: Consecutive practice days
- SkillHistory: Score changes over time

Relationships:
- User -> UserProgress (1:many, one per skill)
- User -> DailyStats (1:many, one per day)
- User -> UserStreak (1:1)
- User -> SkillHistory (1:many)
"""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class UserProgress(Base):
    """
    User Progress Model - Skill Scores & Levels

    WHY IT'S IMPORTANT:
    -------------------
    Tracks user's proficiency in each skill area.
    Powers the progress dashboard and level display.

    SKILLS TRACKED:
    - overall: Combined score
    - pronunciation: Speech clarity
    - grammar: Correct grammar usage
    - vocabulary: Word variety and accuracy
    - fluency: Smooth, natural speaking
    - listening: Comprehension ability
    """

    __tablename__ = "user_progress"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Key
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Skill Info
    skill: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        doc="Skill type: overall, pronunciation, grammar, vocabulary, fluency, listening",
    )
    score: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Current score (0-100)",
    )
    level: Mapped[str] = mapped_column(
        String(10),
        default="A1",
        doc="CEFR level based on score",
    )
    best_score: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Highest score achieved",
    )

    # Streak (per skill)
    current_streak: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Current practice streak for this skill",
    )
    longest_streak: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Longest streak achieved",
    )

    # Activity Stats
    total_sessions: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Total practice sessions",
    )
    total_practice_minutes: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Total practice time",
    )
    last_practiced_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        doc="Last practice time for this skill",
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

    # Constraints
    __table_args__ = (
        UniqueConstraint("user_id", "skill", name="uq_user_progress_skill"),
        Index("idx_progress_user_skill", "user_id", "skill"),
    )

    def __repr__(self) -> str:
        return f"<UserProgress(user_id={self.user_id}, skill={self.skill}, score={self.score})>"


class DailyStats(Base):
    """
    Daily Stats Model - Per-Day Practice Data

    WHY IT'S IMPORTANT:
    -------------------
    Tracks daily activity for:
    - Progress graphs and charts
    - Daily goal tracking
    - XP/coin earning history
    - Streak calculation
    """

    __tablename__ = "daily_stats"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Key
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Date
    stats_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
        doc="The date these stats are for",
    )

    # Activity Counts
    conversations_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Number of conversations",
    )
    messages_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Number of messages sent",
    )
    practice_minutes: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Total practice time in minutes",
    )
    words_spoken: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Total words spoken",
    )

    # Average Scores
    avg_pronunciation_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    avg_grammar_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    avg_vocabulary_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    avg_fluency_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # Rewards
    xp_earned: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="XP earned today",
    )
    coins_earned: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Coins earned today",
    )

    # Goal
    daily_goal_met: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        doc="Did user meet their daily goal",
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

    # Constraints
    __table_args__ = (
        UniqueConstraint("user_id", "stats_date", name="uq_daily_stats_user_date"),
        Index("idx_daily_stats_user_date", "user_id", "stats_date"),
    )

    def __repr__(self) -> str:
        return f"<DailyStats(user_id={self.user_id}, date={self.stats_date})>"


class UserStreak(Base):
    """
    User Streak Model - Consecutive Practice Days

    WHY IT'S IMPORTANT:
    -------------------
    Streaks are a powerful engagement tool:
    - Motivates daily practice
    - Awards bonus XP/coins
    - Provides bragging rights
    - Streak freezes prevent loss
    """

    __tablename__ = "user_streaks"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Key (unique - one per user)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # Streak Data
    current_streak: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Current consecutive days",
    )
    longest_streak: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Best streak ever",
    )
    last_activity_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        doc="Last day user practiced",
    )
    streak_start_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        doc="When current streak began",
    )

    # Freeze Feature
    freeze_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Available streak freezes",
    )
    freeze_used_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        doc="Last date a freeze was used",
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
        return f"<UserStreak(user_id={self.user_id}, streak={self.current_streak})>"


class SkillHistory(Base):
    """
    Skill History Model - Score Changes Over Time

    WHY IT'S IMPORTANT:
    -------------------
    Tracks skill score changes for:
    - Progress graphs
    - Improvement trends
    - Linking scores to conversations
    """

    __tablename__ = "skill_history"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Keys
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    conversation_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Score Data
    skill: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        doc="Skill type",
    )
    score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="Score at this point",
    )

    # Timestamp
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        doc="When this score was recorded",
    )

    # Index for time-series queries
    __table_args__ = (
        Index("idx_skill_history_user_skill_time", "user_id", "skill", "recorded_at"),
    )

    def __repr__(self) -> str:
        return f"<SkillHistory(user_id={self.user_id}, skill={self.skill}, score={self.score})>"
