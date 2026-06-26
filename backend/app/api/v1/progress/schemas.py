"""
Progress Schemas
================

WHAT IT IS:
-----------
Pydantic schemas for user progress tracking.
Defines request/response shapes for stats, streaks, and history.

WHY IT'S IMPORTANT:
-------------------
1. Dashboard Data: Powers the progress/stats screen
2. Gamification: Displays streaks and achievements
3. Motivation: Shows improvement over time
4. Goal Tracking: Monitors daily goal completion

WHAT IT DOES:
-------------
- ProgressSummary: Overall progress dashboard
- SkillProgress: Individual skill scores
- DailyStatsResponse: Per-day statistics
- StreakResponse: Current and best streaks
- ProgressHistory: Score trends over time
"""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

# ============================================
# Base Configuration
# ============================================


class ProgressBaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
    )


# ============================================
# Skill Progress Schemas
# ============================================


class SkillProgress(ProgressBaseSchema):
    """Individual skill progress data."""

    skill: str = Field(..., description="Skill name")
    score: int = Field(0, ge=0, le=100, description="Current score")
    level: str = Field("A1", description="CEFR level")
    best_score: int = Field(0, description="Highest score achieved")
    current_streak: int = Field(0, description="Current streak for this skill")
    longest_streak: int = Field(0, description="Best streak ever")
    total_sessions: int = Field(0, description="Total practice sessions")
    total_practice_minutes: int = Field(0, description="Total practice time")
    last_practiced_at: datetime | None = None


class AllSkillsProgress(ProgressBaseSchema):
    """All skill scores for a user."""

    overall: SkillProgress | None = None
    pronunciation: SkillProgress | None = None
    grammar: SkillProgress | None = None
    vocabulary: SkillProgress | None = None
    fluency: SkillProgress | None = None
    listening: SkillProgress | None = None


# ============================================
# Streak Schemas
# ============================================


class StreakResponse(ProgressBaseSchema):
    """User streak information."""

    current_streak: int = Field(0, description="Current consecutive days")
    longest_streak: int = Field(0, description="Best streak ever")
    last_activity_date: date | None = Field(None, description="Last practice date")
    streak_start_date: date | None = Field(None, description="When streak began")
    freeze_count: int = Field(0, description="Available freeze count")
    freeze_used_date: date | None = Field(None, description="Last freeze used")
    streak_at_risk: bool = Field(False, description="Will lose streak if not practicing today")


# ============================================
# Daily Stats Schemas
# ============================================


class DailyStatsResponse(ProgressBaseSchema):
    """Statistics for a single day."""

    id: UUID
    stats_date: date
    conversations_count: int = 0
    messages_count: int = 0
    practice_minutes: int = 0
    words_spoken: int = 0
    avg_pronunciation_score: int | None = None
    avg_grammar_score: int | None = None
    avg_vocabulary_score: int | None = None
    avg_fluency_score: int | None = None
    xp_earned: int = 0
    coins_earned: int = 0
    daily_goal_met: bool = False


class WeeklyStatsResponse(ProgressBaseSchema):
    """Statistics for a week."""

    week_start: date
    week_end: date
    total_conversations: int = 0
    total_messages: int = 0
    total_practice_minutes: int = 0
    total_words_spoken: int = 0
    total_xp_earned: int = 0
    total_coins_earned: int = 0
    days_practiced: int = 0
    daily_stats: list[DailyStatsResponse] = Field(default_factory=list)


# ============================================
# History Schemas
# ============================================


class SkillHistoryPoint(ProgressBaseSchema):
    """Single point in skill history."""

    skill: str
    score: int
    recorded_at: datetime
    conversation_id: UUID | None = None


class SkillHistoryResponse(ProgressBaseSchema):
    """Skill score history over time."""

    skill: str
    history: list[SkillHistoryPoint] = Field(default_factory=list)
    trend: str = Field("stable", description="improving, declining, or stable")
    change_7d: int = Field(0, description="Score change in last 7 days")
    change_30d: int = Field(0, description="Score change in last 30 days")


# ============================================
# Summary Schemas
# ============================================


class ProgressSummary(ProgressBaseSchema):
    """
    Complete progress dashboard data.

    Contains all information for the main progress screen.
    """

    # User Info
    user_id: UUID
    display_name: str | None = None
    current_level: str = "A1"

    # Overall Stats
    total_conversations: int = 0
    total_practice_minutes: int = 0
    total_words_spoken: int = 0
    total_xp: int = 0
    total_coins: int = 0

    # Streaks
    streak: StreakResponse

    # All Skills
    skills: AllSkillsProgress

    # Today's Stats
    today_stats: DailyStatsResponse | None = None

    # Goal Progress
    daily_goal_minutes: int = 10
    daily_goal_progress: int = 0  # minutes practiced today
    daily_goal_met: bool = False


class LeaderboardEntry(ProgressBaseSchema):
    """Single leaderboard entry."""

    rank: int
    user_id: UUID
    display_name: str | None = None
    avatar_url: str | None = None
    score: int = 0
    is_current_user: bool = False


class LeaderboardResponse(ProgressBaseSchema):
    """Leaderboard data."""

    leaderboard_type: str = Field("weekly", description="weekly, monthly, all_time")
    period_start: date
    period_end: date
    entries: list[LeaderboardEntry] = Field(default_factory=list)
    current_user_rank: int | None = None
    total_participants: int = 0
