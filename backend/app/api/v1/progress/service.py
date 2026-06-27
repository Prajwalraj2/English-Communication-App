"""
Progress Service
================

WHAT IT IS:
-----------
Business logic layer for user progress tracking.
Handles stats retrieval, streak management, and history.

WHY IT'S IMPORTANT:
-------------------
1. Motivation: Provides data that keeps users engaged
2. Personalization: Tracks level for AI adaptation
3. Gamification: Manages streaks and rewards
4. Analytics: Powers progress visualizations

WHAT IT DOES:
-------------
- Get progress summary for dashboard
- Update stats after conversations
- Manage streaks (check, update, freeze)
- Track skill history over time
"""

from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.progress.schemas import (
    AllSkillsProgress,
    DailyStatsResponse,
    ProgressSummary,
    SkillHistoryPoint,
    SkillHistoryResponse,
    SkillProgress,
    StreakResponse,
    WeeklyStatsResponse,
)
from app.db.models.progress import (
    DailyStats,
    SkillHistory,
    UserProgress,
    UserStreak,
)
from app.db.models.user import UserProfile

# Skills we track
SKILLS = ["overall", "pronunciation", "grammar", "vocabulary", "fluency", "listening"]


class ProgressService:
    """
    Progress Service

    Manages user learning progress tracking.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize service with database session."""
        self.session = session

    # ========================================
    # Progress Summary
    # ========================================

    async def get_progress_summary(self, user_id: UUID) -> ProgressSummary:
        """
        Get complete progress summary for dashboard.

        Aggregates all progress data into a single response.

        Args:
            user_id: User's ID

        Returns:
            ProgressSummary with all progress data
        """
        # Get profile for display name and daily goal
        profile_query = select(UserProfile).where(UserProfile.user_id == user_id)
        profile_result = await self.session.execute(profile_query)
        profile = profile_result.scalar_one_or_none()

        # Get streak
        streak = await self.get_streak(user_id)

        # Get all skills
        skills = await self.get_all_skills(user_id)

        # Get today's stats
        today_stats = await self.get_daily_stats(user_id, date.today())

        # Calculate totals from all daily stats
        totals_query = select(
            func.sum(DailyStats.conversations_count).label("total_conv"),
            func.sum(DailyStats.practice_minutes).label("total_min"),
            func.sum(DailyStats.words_spoken).label("total_words"),
            func.sum(DailyStats.xp_earned).label("total_xp"),
            func.sum(DailyStats.coins_earned).label("total_coins"),
        ).where(DailyStats.user_id == user_id)
        totals_result = await self.session.execute(totals_query)
        totals = totals_result.one()

        daily_goal_minutes = profile.daily_goal_minutes if profile else 10
        today_minutes = today_stats.practice_minutes if today_stats else 0

        return ProgressSummary(
            user_id=user_id,
            display_name=profile.display_name if profile else None,
            current_level=profile.current_level if profile else "A1",
            total_conversations=totals.total_conv or 0,
            total_practice_minutes=totals.total_min or 0,
            total_words_spoken=totals.total_words or 0,
            total_xp=totals.total_xp or 0,
            total_coins=totals.total_coins or 0,
            streak=streak,
            skills=skills,
            today_stats=today_stats,
            daily_goal_minutes=daily_goal_minutes,
            daily_goal_progress=today_minutes,
            daily_goal_met=today_minutes >= daily_goal_minutes,
        )

    # ========================================
    # Streak Methods
    # ========================================

    async def get_streak(self, user_id: UUID) -> StreakResponse:
        """Get user's streak information."""
        query = select(UserStreak).where(UserStreak.user_id == user_id)
        result = await self.session.execute(query)
        streak = result.scalar_one_or_none()

        if not streak:
            # Create default streak record
            streak = UserStreak(user_id=user_id)
            self.session.add(streak)
            await self.session.flush()

        # Check if streak is at risk
        today = date.today()
        yesterday = today - timedelta(days=1)
        streak_at_risk = streak.last_activity_date == yesterday and streak.current_streak > 0

        return StreakResponse(
            current_streak=streak.current_streak,
            longest_streak=streak.longest_streak,
            last_activity_date=streak.last_activity_date,
            streak_start_date=streak.streak_start_date,
            freeze_count=streak.freeze_count,
            freeze_used_date=streak.freeze_used_date,
            streak_at_risk=streak_at_risk,
        )

    async def update_streak(self, user_id: UUID) -> StreakResponse:
        """
        Update streak after user activity.

        Called after completing a conversation.
        """
        query = select(UserStreak).where(UserStreak.user_id == user_id)
        result = await self.session.execute(query)
        streak = result.scalar_one_or_none()

        if not streak:
            streak = UserStreak(user_id=user_id)
            self.session.add(streak)

        today = date.today()
        yesterday = today - timedelta(days=1)

        # If already practiced today, no update needed
        if streak.last_activity_date == today:
            return await self.get_streak(user_id)

        # Check if continuing streak or starting new
        if streak.last_activity_date == yesterday:
            # Continue streak
            streak.current_streak += 1
        elif streak.last_activity_date is None or streak.last_activity_date < yesterday:
            # Start new streak (check for freeze)
            if (
                streak.freeze_count > 0
                and streak.last_activity_date
                and (today - streak.last_activity_date).days <= 2
            ):
                # Use freeze to continue streak
                streak.freeze_count -= 1
                streak.freeze_used_date = yesterday
                streak.current_streak += 1
            else:
                # Start fresh
                streak.current_streak = 1
                streak.streak_start_date = today

        # Update last activity
        streak.last_activity_date = today

        # Update longest streak
        if streak.current_streak > streak.longest_streak:
            streak.longest_streak = streak.current_streak

        await self.session.flush()
        await self.session.commit()

        return await self.get_streak(user_id)

    # ========================================
    # Skill Progress Methods
    # ========================================

    async def get_all_skills(self, user_id: UUID) -> AllSkillsProgress:
        """Get progress for all skills."""
        query = select(UserProgress).where(UserProgress.user_id == user_id)
        result = await self.session.execute(query)
        progress_records = result.scalars().all()

        # Map to skills
        skill_map = {p.skill: p for p in progress_records}

        def get_skill(name: str) -> SkillProgress | None:
            if name in skill_map:
                return SkillProgress.model_validate(skill_map[name])
            return None

        return AllSkillsProgress(
            overall=get_skill("overall"),
            pronunciation=get_skill("pronunciation"),
            grammar=get_skill("grammar"),
            vocabulary=get_skill("vocabulary"),
            fluency=get_skill("fluency"),
            listening=get_skill("listening"),
        )

    async def get_skill_progress(
        self,
        user_id: UUID,
        skill: str,
    ) -> SkillProgress | None:
        """Get progress for a specific skill."""
        query = select(UserProgress).where(
            and_(
                UserProgress.user_id == user_id,
                UserProgress.skill == skill,
            )
        )
        result = await self.session.execute(query)
        progress = result.scalar_one_or_none()

        if not progress:
            return None

        return SkillProgress.model_validate(progress)

    async def update_skill_progress(
        self,
        user_id: UUID,
        skill: str,
        score: int,
        session_minutes: int = 0,
    ) -> SkillProgress:
        """
        Update skill progress after a conversation.

        Args:
            user_id: User's ID
            skill: Skill to update
            score: New score from conversation
            session_minutes: Practice time

        Returns:
            Updated SkillProgress
        """
        query = select(UserProgress).where(
            and_(
                UserProgress.user_id == user_id,
                UserProgress.skill == skill,
            )
        )
        result = await self.session.execute(query)
        progress = result.scalar_one_or_none()

        if not progress:
            # Create new progress record
            progress = UserProgress(
                user_id=user_id,
                skill=skill,
                score=score,
                level=self._score_to_level(score),
                best_score=score,
                total_sessions=1,
                total_practice_minutes=session_minutes,
                last_practiced_at=datetime.now(UTC),
            )
            self.session.add(progress)
        else:
            # Update existing
            # Use weighted average for score (70% current, 30% new)
            progress.score = int(progress.score * 0.7 + score * 0.3)
            progress.level = self._score_to_level(progress.score)
            progress.best_score = max(progress.best_score, score)
            progress.total_sessions += 1
            progress.total_practice_minutes += session_minutes
            progress.last_practiced_at = datetime.now(UTC)

        await self.session.flush()
        await self.session.commit()

        return SkillProgress.model_validate(progress)

    def _score_to_level(self, score: int) -> str:
        """Convert score to CEFR level."""
        if score >= 90:
            return "C2"
        elif score >= 80:
            return "C1"
        elif score >= 70:
            return "B2"
        elif score >= 55:
            return "B1"
        elif score >= 40:
            return "A2"
        else:
            return "A1"

    # ========================================
    # Daily Stats Methods
    # ========================================

    async def get_daily_stats(
        self,
        user_id: UUID,
        stats_date: date,
    ) -> DailyStatsResponse | None:
        """Get stats for a specific day."""
        query = select(DailyStats).where(
            and_(
                DailyStats.user_id == user_id,
                DailyStats.stats_date == stats_date,
            )
        )
        result = await self.session.execute(query)
        stats = result.scalar_one_or_none()

        if not stats:
            return None

        return DailyStatsResponse.model_validate(stats)

    async def get_weekly_stats(
        self,
        user_id: UUID,
        week_start: date | None = None,
    ) -> WeeklyStatsResponse:
        """Get stats for a week."""
        if week_start is None:
            # Get current week (Monday start)
            today = date.today()
            week_start = today - timedelta(days=today.weekday())

        week_end = week_start + timedelta(days=6)

        query = (
            select(DailyStats)
            .where(
                and_(
                    DailyStats.user_id == user_id,
                    DailyStats.stats_date >= week_start,
                    DailyStats.stats_date <= week_end,
                )
            )
            .order_by(DailyStats.stats_date)
        )
        result = await self.session.execute(query)
        daily_stats = result.scalars().all()

        # Aggregate
        total_conv = sum(s.conversations_count for s in daily_stats)
        total_msg = sum(s.messages_count for s in daily_stats)
        total_min = sum(s.practice_minutes for s in daily_stats)
        total_words = sum(s.words_spoken for s in daily_stats)
        total_xp = sum(s.xp_earned for s in daily_stats)
        total_coins = sum(s.coins_earned for s in daily_stats)

        return WeeklyStatsResponse(
            week_start=week_start,
            week_end=week_end,
            total_conversations=total_conv,
            total_messages=total_msg,
            total_practice_minutes=total_min,
            total_words_spoken=total_words,
            total_xp_earned=total_xp,
            total_coins_earned=total_coins,
            days_practiced=len(daily_stats),
            daily_stats=[DailyStatsResponse.model_validate(s) for s in daily_stats],
        )

    async def update_daily_stats(
        self,
        user_id: UUID,
        conversations: int = 0,
        messages: int = 0,
        minutes: int = 0,
        words: int = 0,
        xp: int = 0,
        coins: int = 0,
        scores: dict | None = None,
    ) -> DailyStatsResponse:
        """
        Update today's stats.

        Called after conversations to increment counters.
        """
        today = date.today()

        query = select(DailyStats).where(
            and_(
                DailyStats.user_id == user_id,
                DailyStats.stats_date == today,
            )
        )
        result = await self.session.execute(query)
        stats = result.scalar_one_or_none()

        if not stats:
            stats = DailyStats(
                user_id=user_id,
                stats_date=today,
            )
            self.session.add(stats)

        # Increment counters
        stats.conversations_count += conversations
        stats.messages_count += messages
        stats.practice_minutes += minutes
        stats.words_spoken += words
        stats.xp_earned += xp
        stats.coins_earned += coins

        # Update scores if provided
        if scores:
            if "pronunciation" in scores:
                stats.avg_pronunciation_score = scores["pronunciation"]
            if "grammar" in scores:
                stats.avg_grammar_score = scores["grammar"]
            if "vocabulary" in scores:
                stats.avg_vocabulary_score = scores["vocabulary"]
            if "fluency" in scores:
                stats.avg_fluency_score = scores["fluency"]

        # Check daily goal
        profile_query = select(UserProfile).where(UserProfile.user_id == user_id)
        profile_result = await self.session.execute(profile_query)
        profile = profile_result.scalar_one_or_none()
        daily_goal = profile.daily_goal_minutes if profile else 10

        stats.daily_goal_met = stats.practice_minutes >= daily_goal

        await self.session.flush()
        await self.session.commit()

        return DailyStatsResponse.model_validate(stats)

    # ========================================
    # History Methods
    # ========================================

    async def get_skill_history(
        self,
        user_id: UUID,
        skill: str,
        days: int = 30,
    ) -> SkillHistoryResponse:
        """Get skill score history for charting."""
        since = datetime.now(UTC) - timedelta(days=days)

        query = (
            select(SkillHistory)
            .where(
                and_(
                    SkillHistory.user_id == user_id,
                    SkillHistory.skill == skill,
                    SkillHistory.recorded_at >= since,
                )
            )
            .order_by(SkillHistory.recorded_at)
        )
        result = await self.session.execute(query)
        history = result.scalars().all()

        # Calculate trends
        if len(history) >= 2:
            first_score = history[0].score
            last_score = history[-1].score
            change = last_score - first_score

            if change > 5:
                trend = "improving"
            elif change < -5:
                trend = "declining"
            else:
                trend = "stable"
        else:
            trend = "stable"
            change = 0

        return SkillHistoryResponse(
            skill=skill,
            history=[
                SkillHistoryPoint(
                    skill=h.skill,
                    score=h.score,
                    recorded_at=h.recorded_at,
                    conversation_id=h.conversation_id,
                )
                for h in history
            ],
            trend=trend,
            change_7d=change if days <= 7 else 0,
            change_30d=change if days <= 30 else 0,
        )

    async def record_skill_score(
        self,
        user_id: UUID,
        skill: str,
        score: int,
        conversation_id: UUID | None = None,
    ) -> None:
        """Record a skill score point in history."""
        history = SkillHistory(
            user_id=user_id,
            skill=skill,
            score=score,
            conversation_id=conversation_id,
        )
        self.session.add(history)
        await self.session.flush()

    # ========================================
    # Comprehensive Update After Conversation
    # ========================================

    async def update_after_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID,
        word_count: int,
        duration_seconds: int,
        scores: dict,
    ) -> dict:
        """
        Update all progress after a conversation turn.

        This is the main entry point called by ConversationService.
        It updates:
        - Daily stats (conversations, messages, words, time)
        - Skill progress (grammar, vocabulary, fluency, pronunciation)
        - Skill history (for charts)
        - Streak (consecutive practice days)
        - XP earned

        Args:
            user_id: User's ID
            conversation_id: Current conversation ID
            word_count: Words spoken by user in this message
            duration_seconds: Approximate duration of this turn
            scores: Dict with grammar_score, vocabulary_score, fluency_score, pronunciation_score

        Returns:
            Dict with xp_earned, streak_updated, daily_goal_met
        """
        import structlog
        logger = structlog.get_logger()

        # Calculate XP based on activity
        base_xp = 10  # Base XP for any conversation turn
        word_bonus = word_count // 10  # +1 XP per 10 words
        time_bonus = duration_seconds // 60  # +1 XP per minute

        # Score bonuses
        avg_score = (
            scores.get("grammar_score", 0) +
            scores.get("vocabulary_score", 0) +
            scores.get("fluency_score", 0)
        ) // 3

        if avg_score >= 90:
            score_bonus = 15
        elif avg_score >= 80:
            score_bonus = 10
        elif avg_score >= 70:
            score_bonus = 5
        else:
            score_bonus = 0

        xp_earned = base_xp + word_bonus + time_bonus + score_bonus
        coins_earned = xp_earned // 5  # 1 coin per 5 XP

        practice_minutes = max(1, duration_seconds // 60)  # Minimum 1 minute

        # 1. Update daily stats
        await self.update_daily_stats(
            user_id=user_id,
            conversations=0,  # Will be updated separately when conversation ends
            messages=1,
            minutes=practice_minutes,
            words=word_count,
            xp=xp_earned,
            coins=coins_earned,
            scores={
                "pronunciation": scores.get("pronunciation_score", 0),
                "grammar": scores.get("grammar_score", 0),
                "vocabulary": scores.get("vocabulary_score", 0),
                "fluency": scores.get("fluency_score", 0),
            },
        )

        # 2. Update skill progress for each skill
        skill_mapping = {
            "grammar": scores.get("grammar_score", 0),
            "vocabulary": scores.get("vocabulary_score", 0),
            "fluency": scores.get("fluency_score", 0),
            "pronunciation": scores.get("pronunciation_score", 0),
        }

        for skill, score in skill_mapping.items():
            if score > 0:
                await self.update_skill_progress(
                    user_id=user_id,
                    skill=skill,
                    score=score,
                    session_minutes=practice_minutes,
                )

                # Record in history
                await self.record_skill_score(
                    user_id=user_id,
                    skill=skill,
                    score=score,
                    conversation_id=conversation_id,
                )

        # Calculate and update overall score
        valid_scores = [s for s in skill_mapping.values() if s > 0]
        if valid_scores:
            overall_score = sum(valid_scores) // len(valid_scores)
            await self.update_skill_progress(
                user_id=user_id,
                skill="overall",
                score=overall_score,
                session_minutes=practice_minutes,
            )

        # 3. Update streak
        streak = await self.update_streak(user_id)

        # 4. Get daily goal status
        today_stats = await self.get_daily_stats(user_id, date.today())
        daily_goal_met = today_stats.daily_goal_met if today_stats else False

        logger.info(
            "Progress updated after conversation",
            user_id=str(user_id),
            conversation_id=str(conversation_id),
            xp_earned=xp_earned,
            streak=streak.current_streak,
            daily_goal_met=daily_goal_met,
        )

        return {
            "xp_earned": xp_earned,
            "coins_earned": coins_earned,
            "current_streak": streak.current_streak,
            "daily_goal_met": daily_goal_met,
            "skills_updated": list(skill_mapping.keys()),
        }

    async def update_conversation_completed(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> None:
        """
        Mark a conversation as completed in daily stats.

        Called when conversation ends (not after every message).
        """
        await self.update_daily_stats(
            user_id=user_id,
            conversations=1,
        )
