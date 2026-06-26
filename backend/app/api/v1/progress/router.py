"""
Progress API Router
===================

WHAT IT IS:
-----------
FastAPI router for user progress tracking endpoints.
Provides access to stats, streaks, and learning history.

WHY IT'S IMPORTANT:
-------------------
Progress tracking is essential for:
1. Motivation: Shows users their improvement
2. Engagement: Streaks drive daily practice
3. Personalization: Adapts AI to user level
4. Goals: Tracks daily practice targets

WHAT IT DOES:
-------------
- GET /progress - Complete progress summary
- GET /progress/skills - All skill scores
- GET /progress/skills/{skill} - Single skill detail
- GET /progress/streak - Current streak info
- GET /progress/today - Today's statistics
- GET /progress/week - Weekly statistics
- GET /progress/history/{skill} - Skill score history

All endpoints require authentication.
"""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.progress.schemas import (
    AllSkillsProgress,
    DailyStatsResponse,
    ProgressSummary,
    SkillHistoryResponse,
    SkillProgress,
    StreakResponse,
    WeeklyStatsResponse,
)
from app.api.v1.progress.service import ProgressService
from app.db.session import get_db
from app.dependencies import CurrentUserId

# Create router
router = APIRouter(prefix="/progress", tags=["Progress"])


# ========================================
# Dependency: Progress Service
# ========================================


async def get_progress_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProgressService:
    """Dependency injection for ProgressService."""
    return ProgressService(db)


ProgressServiceDep = Annotated[ProgressService, Depends(get_progress_service)]


# ========================================
# Summary Endpoint
# ========================================


@router.get(
    "",
    response_model=ProgressSummary,
    summary="Get progress summary",
    description="""
    Get complete progress dashboard data.

    **Includes:**
    - Overall statistics (conversations, practice time, XP)
    - Current streak information
    - All skill scores and levels
    - Today's practice stats
    - Daily goal progress

    **Use for:** Main progress/dashboard screen

    **Requires:** Valid access token
    """,
)
async def get_progress_summary(
    user_id: CurrentUserId,
    service: ProgressServiceDep,
) -> ProgressSummary:
    """Get complete progress summary."""
    return await service.get_progress_summary(user_id)


# ========================================
# Streak Endpoints
# ========================================


@router.get(
    "/streak",
    response_model=StreakResponse,
    summary="Get streak info",
    description="""
    Get current streak information.

    **Includes:**
    - Current streak count
    - Longest streak ever
    - Last activity date
    - Available freezes
    - Whether streak is at risk

    **Requires:** Valid access token
    """,
)
async def get_streak(
    user_id: CurrentUserId,
    service: ProgressServiceDep,
) -> StreakResponse:
    """Get user's streak information."""
    return await service.get_streak(user_id)


# ========================================
# Skill Endpoints
# ========================================


@router.get(
    "/skills",
    response_model=AllSkillsProgress,
    summary="Get all skills",
    description="""
    Get progress for all tracked skills.

    **Skills tracked:**
    - overall: Combined score
    - pronunciation: Speech clarity
    - grammar: Grammar accuracy
    - vocabulary: Word usage
    - fluency: Natural speaking
    - listening: Comprehension

    **Requires:** Valid access token
    """,
)
async def get_all_skills(
    user_id: CurrentUserId,
    service: ProgressServiceDep,
) -> AllSkillsProgress:
    """Get progress for all skills."""
    return await service.get_all_skills(user_id)


@router.get(
    "/skills/{skill}",
    response_model=SkillProgress | None,
    summary="Get skill progress",
    description="""
    Get progress for a specific skill.

    **Valid skills:** overall, pronunciation, grammar, vocabulary, fluency, listening

    **Requires:** Valid access token
    """,
)
async def get_skill_progress(
    user_id: CurrentUserId,
    skill: str,
    service: ProgressServiceDep,
) -> SkillProgress | None:
    """Get progress for a specific skill."""
    return await service.get_skill_progress(user_id, skill)


# ========================================
# Stats Endpoints
# ========================================


@router.get(
    "/today",
    response_model=DailyStatsResponse | None,
    summary="Get today's stats",
    description="""
    Get practice statistics for today.

    **Includes:**
    - Conversations and messages count
    - Practice time and words spoken
    - Average scores for each skill
    - XP and coins earned
    - Daily goal status

    **Returns null if no activity today.**

    **Requires:** Valid access token
    """,
)
async def get_today_stats(
    user_id: CurrentUserId,
    service: ProgressServiceDep,
) -> DailyStatsResponse | None:
    """Get today's statistics."""
    return await service.get_daily_stats(user_id, date.today())


@router.get(
    "/daily/{stats_date}",
    response_model=DailyStatsResponse | None,
    summary="Get stats for date",
    description="""
    Get practice statistics for a specific date.

    **Format:** YYYY-MM-DD

    **Requires:** Valid access token
    """,
)
async def get_daily_stats(
    user_id: CurrentUserId,
    stats_date: date,
    service: ProgressServiceDep,
) -> DailyStatsResponse | None:
    """Get statistics for a specific date."""
    return await service.get_daily_stats(user_id, stats_date)


@router.get(
    "/week",
    response_model=WeeklyStatsResponse,
    summary="Get weekly stats",
    description="""
    Get aggregated statistics for a week.

    **Parameters:**
    - `week_start` - Optional, defaults to current week (Monday)

    **Includes:**
    - Total conversations, messages, practice time
    - Total XP and coins earned
    - Days practiced count
    - Daily breakdown

    **Requires:** Valid access token
    """,
)
async def get_weekly_stats(
    user_id: CurrentUserId,
    service: ProgressServiceDep,
    week_start: date | None = Query(None, description="Week start date (Monday)"),
) -> WeeklyStatsResponse:
    """Get weekly statistics."""
    return await service.get_weekly_stats(user_id, week_start)


# ========================================
# History Endpoints
# ========================================


@router.get(
    "/history/{skill}",
    response_model=SkillHistoryResponse,
    summary="Get skill history",
    description="""
    Get skill score history for charts/graphs.

    **Parameters:**
    - `skill` - Skill to get history for
    - `days` - Number of days to include (default: 30)

    **Includes:**
    - Score data points over time
    - Trend (improving/declining/stable)
    - Score change over period

    **Requires:** Valid access token
    """,
)
async def get_skill_history(
    user_id: CurrentUserId,
    skill: str,
    service: ProgressServiceDep,
    days: int = Query(30, ge=7, le=365, description="Days of history"),
) -> SkillHistoryResponse:
    """Get skill score history."""
    return await service.get_skill_history(user_id, skill, days)
