"""
Content API Router
==================

WHAT IT IS:
-----------
FastAPI router for learning content endpoints.
Provides read-only access to Topics, Scenarios, Vocabulary, and Challenges.

WHY IT'S IMPORTANT:
-------------------
Content is what users practice with - this API enables:
1. Browsing topics and scenarios
2. Starting scenario-based conversations
3. Learning vocabulary
4. Daily challenge engagement

WHAT IT DOES:
-------------
- GET /topics - List all topics
- GET /topics/{slug} - Get topic with scenarios
- GET /scenarios - List scenarios with filters
- GET /scenarios/{id} - Get scenario details
- GET /vocabulary - List vocabulary lists
- GET /vocabulary/{id} - Get vocabulary with words
- GET /challenges/today - Get today's challenge

Most endpoints are public (no auth required).
"""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.content.schemas import (
    DailyChallengeResponse,
    ScenarioDetail,
    ScenarioListResponse,
    TopicListResponse,
    TopicWithScenarios,
    VocabularyListListResponse,
    VocabularyListResponse,
)
from app.api.v1.content.service import ContentService
from app.db.session import get_db

# Create router
router = APIRouter(prefix="/content", tags=["Content"])


# ========================================
# Dependency: Content Service
# ========================================


async def get_content_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ContentService:
    """Dependency injection for ContentService."""
    return ContentService(db)


ContentServiceDep = Annotated[ContentService, Depends(get_content_service)]


# ========================================
# Topic Endpoints
# ========================================


@router.get(
    "/topics",
    response_model=TopicListResponse,
    summary="List all topics",
    description="""
    Get all available practice topics.

    **Topics include:**
    - Business English
    - Travel & Tourism
    - Daily Life
    - Academic English
    - And more...

    **Filters:**
    - `include_premium` - Include topics requiring subscription
    - `active_only` - Only show active topics

    **No authentication required.**
    """,
)
async def list_topics(
    service: ContentServiceDep,
    include_premium: bool = Query(True, description="Include premium topics"),
    active_only: bool = Query(True, description="Only active topics"),
) -> TopicListResponse:
    """List all topics with scenario counts."""
    return await service.list_topics(
        include_premium=include_premium,
        active_only=active_only,
    )


@router.get(
    "/topics/{slug}",
    response_model=TopicWithScenarios,
    summary="Get topic by slug",
    description="""
    Get topic details with all its scenarios.

    **Use this to:**
    - Display topic detail page
    - Show available scenarios for practice

    **No authentication required.**
    """,
)
async def get_topic_by_slug(
    slug: str,
    service: ContentServiceDep,
) -> TopicWithScenarios:
    """Get topic by URL slug with scenarios."""
    return await service.get_topic_by_slug(slug)


# ========================================
# Scenario Endpoints
# ========================================


@router.get(
    "/scenarios",
    response_model=ScenarioListResponse,
    summary="List scenarios",
    description="""
    List practice scenarios with filters.

    **Filters:**
    - `topic_id` - Filter by topic
    - `difficulty` - beginner, intermediate, advanced
    - `cefr_level` - A1, A2, B1, B2, C1, C2
    - `include_premium` - Include premium scenarios

    **Pagination:** Use `page` and `page_size`

    **No authentication required.**
    """,
)
async def list_scenarios(
    service: ContentServiceDep,
    topic_id: UUID | None = Query(None, description="Filter by topic"),
    difficulty: str | None = Query(None, description="beginner/intermediate/advanced"),
    cefr_level: str | None = Query(None, description="CEFR level (A1-C2)"),
    include_premium: bool = Query(True, description="Include premium"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
) -> ScenarioListResponse:
    """List scenarios with filters and pagination."""
    return await service.list_scenarios(
        topic_id=topic_id,
        difficulty=difficulty,
        cefr_level=cefr_level,
        include_premium=include_premium,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/scenarios/{scenario_id}",
    response_model=ScenarioDetail,
    summary="Get scenario by ID",
    description="""
    Get full scenario details for practice.

    **Includes:**
    - AI system prompt and initial message
    - Sample user prompts
    - Related vocabulary
    - Topic information

    **Note:** Increments the scenario's play count.

    **No authentication required.**
    """,
)
async def get_scenario(
    scenario_id: UUID,
    service: ContentServiceDep,
) -> ScenarioDetail:
    """Get scenario details by ID."""
    return await service.get_scenario(scenario_id)


@router.get(
    "/topics/{topic_slug}/scenarios/{scenario_slug}",
    response_model=ScenarioDetail,
    summary="Get scenario by slugs",
    description="""
    Get scenario by topic and scenario URL slugs.

    **Example:** `/topics/business/scenarios/job-interview`

    **No authentication required.**
    """,
)
async def get_scenario_by_slug(
    topic_slug: str,
    scenario_slug: str,
    service: ContentServiceDep,
) -> ScenarioDetail:
    """Get scenario by topic and scenario slugs."""
    return await service.get_scenario_by_slug(topic_slug, scenario_slug)


# ========================================
# Vocabulary Endpoints
# ========================================


@router.get(
    "/vocabulary",
    response_model=VocabularyListListResponse,
    summary="List vocabulary lists",
    description="""
    Get all vocabulary lists for learning.

    **Filters:**
    - `difficulty` - beginner, intermediate, advanced
    - `cefr_level` - A1, A2, B1, B2, C1, C2

    **No authentication required.**
    """,
)
async def list_vocabulary_lists(
    service: ContentServiceDep,
    difficulty: str | None = Query(None, description="Filter by difficulty"),
    cefr_level: str | None = Query(None, description="Filter by CEFR level"),
) -> VocabularyListListResponse:
    """List vocabulary lists."""
    return await service.list_vocabulary_lists(
        difficulty=difficulty,
        cefr_level=cefr_level,
    )


@router.get(
    "/vocabulary/{list_id}",
    response_model=VocabularyListResponse,
    summary="Get vocabulary list",
    description="""
    Get vocabulary list with all words.

    **Each word includes:**
    - Word and pronunciation
    - Definition and example sentence
    - Audio URL (if available)

    **No authentication required.**
    """,
)
async def get_vocabulary_list(
    list_id: UUID,
    service: ContentServiceDep,
) -> VocabularyListResponse:
    """Get vocabulary list by ID."""
    return await service.get_vocabulary_list(list_id)


@router.get(
    "/vocabulary/slug/{slug}",
    response_model=VocabularyListResponse,
    summary="Get vocabulary list by slug",
    description="""
    Get vocabulary list by URL slug.

    **No authentication required.**
    """,
)
async def get_vocabulary_list_by_slug(
    slug: str,
    service: ContentServiceDep,
) -> VocabularyListResponse:
    """Get vocabulary list by slug."""
    return await service.get_vocabulary_list_by_slug(slug)


# ========================================
# Daily Challenge Endpoints
# ========================================


@router.get(
    "/challenges/today",
    response_model=DailyChallengeResponse | None,
    summary="Get today's challenge",
    description="""
    Get today's daily challenge.

    **Challenge types:**
    - `topic` - Practice a specific topic
    - `vocabulary` - Learn new words
    - `pronunciation` - Speaking practice
    - `grammar` - Grammar exercises

    **Rewards:**
    - XP points for completion
    - Coins for completion

    **Returns null if no challenge for today.**

    **No authentication required.**
    """,
)
async def get_today_challenge(
    service: ContentServiceDep,
) -> DailyChallengeResponse | None:
    """Get today's daily challenge."""
    return await service.get_today_challenge()


@router.get(
    "/challenges/{challenge_date}",
    response_model=DailyChallengeResponse,
    summary="Get challenge by date",
    description="""
    Get daily challenge for a specific date.

    **Format:** YYYY-MM-DD

    **No authentication required.**
    """,
)
async def get_challenge_by_date(
    challenge_date: date,
    service: ContentServiceDep,
) -> DailyChallengeResponse:
    """Get challenge for a specific date."""
    return await service.get_challenge_by_date(challenge_date)
