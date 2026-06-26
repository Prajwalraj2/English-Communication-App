"""
Content Service
===============

WHAT IT IS:
-----------
Business logic layer for learning content operations.
Handles fetching and filtering Topics, Scenarios, Vocabulary, and Challenges.

WHY IT'S IMPORTANT:
-------------------
1. Content Discovery: Helps users find practice materials
2. Filtering: Supports difficulty, CEFR level, premium filtering
3. Analytics: Tracks scenario usage (times_played)
4. Daily Engagement: Serves daily challenges

WHAT IT DOES:
-------------
- List and filter topics with scenarios
- Get scenario details for practice
- List vocabulary for learning
- Get today's daily challenge
"""

from datetime import date
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.v1.content.schemas import (
    DailyChallengeResponse,
    ScenarioDetail,
    ScenarioListResponse,
    ScenarioResponse,
    ScenarioSummary,
    TopicListResponse,
    TopicResponse,
    TopicSummary,
    TopicWithScenarios,
    VocabularyListListResponse,
    VocabularyListResponse,
    VocabularyListSummary,
)
from app.core.exceptions import NotFoundError
from app.db.models.content import (
    DailyChallenge,
    Scenario,
    Topic,
    VocabularyList,
)


class ContentService:
    """
    Content Service

    Provides read-only access to learning content.
    Admin endpoints for content management would be separate.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize service with database session."""
        self.session = session

    # ========================================
    # Topic Methods
    # ========================================

    async def list_topics(
        self,
        include_premium: bool = True,
        active_only: bool = True,
    ) -> TopicListResponse:
        """
        List all topics.

        Args:
            include_premium: Include premium topics
            active_only: Only show active topics

        Returns:
            TopicListResponse with topic summaries
        """
        conditions = []

        if active_only:
            conditions.append(Topic.is_active == True)  # noqa: E712
        if not include_premium:
            conditions.append(Topic.is_premium == False)  # noqa: E712

        # Count scenarios per topic
        scenario_count_subq = (
            select(
                Scenario.topic_id,
                func.count(Scenario.id).label("scenario_count"),
            )
            .where(Scenario.is_active == True)  # noqa: E712
            .group_by(Scenario.topic_id)
            .subquery()
        )

        query = (
            select(Topic, scenario_count_subq.c.scenario_count)
            .outerjoin(scenario_count_subq, Topic.id == scenario_count_subq.c.topic_id)
            .order_by(Topic.display_order, Topic.name)
        )

        if conditions:
            query = query.where(and_(*conditions))

        result = await self.session.execute(query)
        rows = result.all()

        topics = [
            TopicSummary(
                id=row.Topic.id,
                name=row.Topic.name,
                slug=row.Topic.slug,
                icon=row.Topic.icon,
                color=row.Topic.color,
                is_premium=row.Topic.is_premium,
                scenario_count=row.scenario_count or 0,
            )
            for row in rows
        ]

        return TopicListResponse(topics=topics, total=len(topics))

    async def get_topic(self, topic_id: UUID) -> TopicResponse:
        """Get topic by ID."""
        query = select(Topic).where(Topic.id == topic_id)
        result = await self.session.execute(query)
        topic = result.scalar_one_or_none()

        if not topic:
            raise NotFoundError("Topic")

        return TopicResponse.model_validate(topic)

    async def get_topic_by_slug(self, slug: str) -> TopicWithScenarios:
        """
        Get topic by slug with its scenarios.

        Args:
            slug: Topic URL slug

        Returns:
            TopicWithScenarios including scenario list
        """
        query = select(Topic).options(selectinload(Topic.scenarios)).where(Topic.slug == slug)
        result = await self.session.execute(query)
        topic = result.scalar_one_or_none()

        if not topic:
            raise NotFoundError("Topic")

        return TopicWithScenarios(
            id=topic.id,
            name=topic.name,
            slug=topic.slug,
            description=topic.description,
            icon=topic.icon,
            color=topic.color,
            is_premium=topic.is_premium,
            is_active=topic.is_active,
            display_order=topic.display_order,
            created_at=topic.created_at,
            updated_at=topic.updated_at,
            scenarios=[ScenarioSummary.model_validate(s) for s in topic.scenarios if s.is_active],
        )

    # ========================================
    # Scenario Methods
    # ========================================

    async def list_scenarios(
        self,
        topic_id: UUID | None = None,
        difficulty: str | None = None,
        cefr_level: str | None = None,
        include_premium: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> ScenarioListResponse:
        """
        List scenarios with filters.

        Args:
            topic_id: Filter by topic
            difficulty: Filter by difficulty level
            cefr_level: Filter by CEFR level
            include_premium: Include premium scenarios
            page: Page number
            page_size: Items per page

        Returns:
            ScenarioListResponse with pagination
        """
        conditions = [Scenario.is_active == True]  # noqa: E712

        if topic_id:
            conditions.append(Scenario.topic_id == topic_id)
        if difficulty:
            conditions.append(Scenario.difficulty == difficulty)
        if cefr_level:
            conditions.append(Scenario.cefr_level == cefr_level)
        if not include_premium:
            conditions.append(Scenario.is_premium == False)  # noqa: E712

        # Count total
        count_query = select(func.count(Scenario.id)).where(and_(*conditions))
        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0

        # Get page
        offset = (page - 1) * page_size
        query = (
            select(Scenario)
            .where(and_(*conditions))
            .order_by(Scenario.display_order, Scenario.name)
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(query)
        scenarios = result.scalars().all()

        return ScenarioListResponse(
            scenarios=[ScenarioSummary.model_validate(s) for s in scenarios],
            total=total,
            page=page,
            page_size=page_size,
            has_more=(offset + len(scenarios)) < total,
        )

    async def get_scenario(self, scenario_id: UUID) -> ScenarioDetail:
        """
        Get scenario by ID with topic info.

        Also increments times_played counter.
        """
        query = (
            select(Scenario).options(selectinload(Scenario.topic)).where(Scenario.id == scenario_id)
        )
        result = await self.session.execute(query)
        scenario = result.scalar_one_or_none()

        if not scenario:
            raise NotFoundError("Scenario")

        # Increment play count
        scenario.times_played = (scenario.times_played or 0) + 1
        await self.session.flush()
        await self.session.commit()

        return ScenarioDetail(
            **ScenarioResponse.model_validate(scenario).model_dump(),
            topic=TopicSummary(
                id=scenario.topic.id,
                name=scenario.topic.name,
                slug=scenario.topic.slug,
                icon=scenario.topic.icon,
                color=scenario.topic.color,
                is_premium=scenario.topic.is_premium,
                scenario_count=0,
            )
            if scenario.topic
            else None,
        )

    async def get_scenario_by_slug(
        self,
        topic_slug: str,
        scenario_slug: str,
    ) -> ScenarioDetail:
        """Get scenario by topic and scenario slugs."""
        query = (
            select(Scenario)
            .join(Topic)
            .options(selectinload(Scenario.topic))
            .where(
                and_(
                    Topic.slug == topic_slug,
                    Scenario.slug == scenario_slug,
                )
            )
        )
        result = await self.session.execute(query)
        scenario = result.scalar_one_or_none()

        if not scenario:
            raise NotFoundError("Scenario")

        # Increment play count
        scenario.times_played = (scenario.times_played or 0) + 1
        await self.session.flush()
        await self.session.commit()

        return ScenarioDetail(
            **ScenarioResponse.model_validate(scenario).model_dump(),
            topic=TopicSummary(
                id=scenario.topic.id,
                name=scenario.topic.name,
                slug=scenario.topic.slug,
                icon=scenario.topic.icon,
                color=scenario.topic.color,
                is_premium=scenario.topic.is_premium,
                scenario_count=0,
            )
            if scenario.topic
            else None,
        )

    # ========================================
    # Vocabulary Methods
    # ========================================

    async def list_vocabulary_lists(
        self,
        difficulty: str | None = None,
        cefr_level: str | None = None,
    ) -> VocabularyListListResponse:
        """
        List vocabulary lists with filters.

        Args:
            difficulty: Filter by difficulty
            cefr_level: Filter by CEFR level

        Returns:
            VocabularyListListResponse
        """
        conditions = [VocabularyList.is_active == True]  # noqa: E712

        if difficulty:
            conditions.append(VocabularyList.difficulty == difficulty)
        if cefr_level:
            conditions.append(VocabularyList.cefr_level == cefr_level)

        query = select(VocabularyList).where(and_(*conditions)).order_by(VocabularyList.name)
        result = await self.session.execute(query)
        lists = result.scalars().all()

        return VocabularyListListResponse(
            vocabulary_lists=[
                VocabularyListSummary(
                    id=v.id,
                    name=v.name,
                    slug=v.slug,
                    difficulty=v.difficulty,
                    cefr_level=v.cefr_level,
                    word_count=len(v.words) if v.words else 0,
                )
                for v in lists
            ],
            total=len(lists),
        )

    async def get_vocabulary_list(self, list_id: UUID) -> VocabularyListResponse:
        """Get vocabulary list by ID with all words."""
        query = select(VocabularyList).where(VocabularyList.id == list_id)
        result = await self.session.execute(query)
        vocab_list = result.scalar_one_or_none()

        if not vocab_list:
            raise NotFoundError("Vocabulary list")

        return VocabularyListResponse(
            id=vocab_list.id,
            name=vocab_list.name,
            slug=vocab_list.slug,
            description=vocab_list.description,
            difficulty=vocab_list.difficulty,
            cefr_level=vocab_list.cefr_level,
            words=vocab_list.words or [],
            word_count=len(vocab_list.words) if vocab_list.words else 0,
            is_active=vocab_list.is_active,
            created_at=vocab_list.created_at,
            updated_at=vocab_list.updated_at,
        )

    async def get_vocabulary_list_by_slug(self, slug: str) -> VocabularyListResponse:
        """Get vocabulary list by slug."""
        query = select(VocabularyList).where(VocabularyList.slug == slug)
        result = await self.session.execute(query)
        vocab_list = result.scalar_one_or_none()

        if not vocab_list:
            raise NotFoundError("Vocabulary list")

        return VocabularyListResponse(
            id=vocab_list.id,
            name=vocab_list.name,
            slug=vocab_list.slug,
            description=vocab_list.description,
            difficulty=vocab_list.difficulty,
            cefr_level=vocab_list.cefr_level,
            words=vocab_list.words or [],
            word_count=len(vocab_list.words) if vocab_list.words else 0,
            is_active=vocab_list.is_active,
            created_at=vocab_list.created_at,
            updated_at=vocab_list.updated_at,
        )

    # ========================================
    # Daily Challenge Methods
    # ========================================

    async def get_today_challenge(self) -> DailyChallengeResponse | None:
        """
        Get today's daily challenge.

        Returns:
            DailyChallengeResponse if exists, None otherwise
        """
        today = date.today()
        query = select(DailyChallenge).where(
            and_(
                DailyChallenge.challenge_date == today,
                DailyChallenge.is_active == True,  # noqa: E712
            )
        )
        result = await self.session.execute(query)
        challenge = result.scalar_one_or_none()

        if not challenge:
            return None

        return DailyChallengeResponse.model_validate(challenge)

    async def get_challenge_by_date(
        self,
        challenge_date: date,
    ) -> DailyChallengeResponse:
        """Get challenge for a specific date."""
        query = select(DailyChallenge).where(DailyChallenge.challenge_date == challenge_date)
        result = await self.session.execute(query)
        challenge = result.scalar_one_or_none()

        if not challenge:
            raise NotFoundError("Daily challenge")

        return DailyChallengeResponse.model_validate(challenge)
