"""
Conversation Service
====================

WHAT IT IS:
-----------
Business logic layer for conversation operations.
Handles creating, managing, and analyzing AI conversations.

WHY IT'S IMPORTANT:
-------------------
1. Core Feature: Conversations are the main user interaction
2. Business Rules: Enforces limits, validation, scoring logic
3. AI Integration: Interface point for AI services (placeholder)
4. Analytics: Tracks usage and performance metrics

WHAT IT DOES:
-------------
- Start new conversations with unique session IDs
- Add messages (user + AI responses)
- End conversations with summary generation
- List and filter conversation history
- Bookmark and annotate conversations
- Generate feedback (placeholder for AI integration)
"""

import secrets
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.v1.conversations.schemas import (
    AIResponse,
    ConversationCreate,
    ConversationEnd,
    ConversationListResponse,
    ConversationResponse,
    ConversationSummary,
    ConversationUpdate,
    ConversationWithMessages,
    FeedbackResponse,
    MessageCreate,
    MessageResponse,
)
from app.core.exceptions import NotFoundError, ValidationError
from app.db.models.conversation import (
    Conversation,
    ConversationMessage,
    FeedbackReport,
)


class ConversationService:
    """
    Conversation Service

    Manages the full lifecycle of AI practice conversations.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize service with database session."""
        self.session = session

    # ========================================
    # Session ID Generation
    # ========================================

    def _generate_session_id(self) -> str:
        """
        Generate unique session ID for WebSocket connections.

        Format: conv_{timestamp}_{random}
        Example: conv_1719408000_a1b2c3d4
        """
        timestamp = int(datetime.now(UTC).timestamp())
        random_part = secrets.token_hex(4)
        return f"conv_{timestamp}_{random_part}"

    # ========================================
    # Create Conversation
    # ========================================

    async def create_conversation(
        self,
        user_id: UUID,
        data: ConversationCreate,
    ) -> ConversationResponse:
        """
        Start a new conversation session.

        Creates conversation record and returns session details.
        The session_id is used for WebSocket connections.

        Args:
            user_id: Authenticated user's ID
            data: Conversation creation data

        Returns:
            ConversationResponse with session_id
        """
        conversation = Conversation(
            user_id=user_id,
            conversation_type=data.conversation_type,
            topic_id=data.topic_id,
            scenario_id=data.scenario_id,
            session_id=self._generate_session_id(),
            status="active",
            extra_data=data.extra_data,
        )

        self.session.add(conversation)
        await self.session.flush()
        await self.session.refresh(conversation)
        await self.session.commit()

        return ConversationResponse.model_validate(conversation)

    # ========================================
    # Get Conversation
    # ========================================

    async def get_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> ConversationResponse:
        """
        Get conversation by ID.

        Args:
            user_id: Authenticated user's ID (for ownership check)
            conversation_id: Conversation to retrieve

        Returns:
            ConversationResponse

        Raises:
            NotFoundError: If conversation doesn't exist or doesn't belong to user
        """
        query = select(Conversation).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise NotFoundError("Conversation")

        return ConversationResponse.model_validate(conversation)

    async def get_conversation_with_messages(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> ConversationWithMessages:
        """
        Get conversation with all messages.

        Args:
            user_id: Authenticated user's ID
            conversation_id: Conversation to retrieve

        Returns:
            ConversationWithMessages including message history
        """
        query = (
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(
                and_(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id,
                )
            )
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise NotFoundError("Conversation")

        return ConversationWithMessages(
            **ConversationResponse.model_validate(conversation).model_dump(),
            messages=[MessageResponse.model_validate(msg) for msg in conversation.messages],
        )

    # ========================================
    # Add Message
    # ========================================

    async def add_user_message(
        self,
        user_id: UUID,
        conversation_id: UUID,
        data: MessageCreate,
    ) -> AIResponse:
        """
        Add user message and generate AI response.

        This is the main conversation turn:
        1. Validate conversation is active
        2. Add user message
        3. Generate AI response (placeholder)
        4. Generate feedback (placeholder)
        5. Return AI response with feedback

        Args:
            user_id: Authenticated user's ID
            conversation_id: Active conversation
            data: User's message content

        Returns:
            AIResponse with assistant message and optional feedback
        """
        # Get and validate conversation
        query = select(Conversation).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise NotFoundError("Conversation")

        if conversation.status != "active":
            raise ValidationError("Conversation is not active")

        # Get current message count for sequence number
        msg_count_query = select(func.count(ConversationMessage.id)).where(
            ConversationMessage.conversation_id == conversation_id
        )
        msg_count_result = await self.session.execute(msg_count_query)
        current_count = msg_count_result.scalar() or 0

        # Add user message
        user_message = ConversationMessage(
            conversation_id=conversation_id,
            role="user",
            content=data.content,
            audio_url=data.audio_url,
            audio_duration_ms=data.audio_duration_ms,
            transcription_confidence=data.transcription_confidence,
            original_transcription=data.original_transcription,
            sequence_number=current_count + 1,
        )
        self.session.add(user_message)

        # Generate AI response (placeholder - will integrate LangGraph later)
        ai_content = self._generate_placeholder_response(data.content)

        ai_message = ConversationMessage(
            conversation_id=conversation_id,
            role="assistant",
            content=ai_content,
            sequence_number=current_count + 2,
            processing_time_ms=100,  # Placeholder
        )
        self.session.add(ai_message)

        # Update conversation stats
        word_count = len(data.content.split())
        conversation.message_count = current_count + 2
        conversation.user_message_count = (conversation.user_message_count or 0) + 1
        conversation.word_count = (conversation.word_count or 0) + word_count

        await self.session.flush()
        await self.session.refresh(user_message)
        await self.session.refresh(ai_message)

        # Generate feedback for user message (placeholder)
        feedback = await self._generate_placeholder_feedback(
            conversation_id,
            user_message.id,
            data.content,
        )

        await self.session.commit()

        return AIResponse(
            message=MessageResponse.model_validate(ai_message),
            feedback=feedback,
            audio_url=None,  # TTS URL would go here
            suggestions=[
                "Tell me more about that.",
                "What do you think?",
                "Can you give an example?",
            ],
        )

    def _generate_placeholder_response(self, user_input: str) -> str:
        """
        Generate placeholder AI response.

        TODO: Replace with actual LangGraph integration.
        """
        responses = [
            f"That's interesting! You mentioned '{user_input[:50]}...' - could you tell me more about that?",
            "Great point! Let me ask you a follow-up question about that.",
            "I understand. Can you elaborate on that thought?",
            "Excellent! Your English is improving. What else would you like to discuss?",
        ]
        import random

        return random.choice(responses)

    async def _generate_placeholder_feedback(
        self,
        conversation_id: UUID,
        message_id: UUID,
        _content: str,  # Prefixed with _ as unused until AI integration
    ) -> FeedbackResponse | None:
        """
        Generate placeholder feedback.

        TODO: Replace with actual AI feedback generation.
        """
        import random

        feedback = FeedbackReport(
            conversation_id=conversation_id,
            message_id=message_id,
            feedback_type="message",
            pronunciation={
                "score": random.randint(70, 95),
                "issues": [],
                "suggestions": ["Good pronunciation!"],
            },
            grammar={
                "score": random.randint(75, 98),
                "issues": [],
                "suggestions": ["Your grammar is correct."],
            },
            vocabulary={
                "score": random.randint(70, 90),
                "advanced_words": [],
                "suggestions": ["Try using more varied vocabulary."],
            },
            fluency={
                "score": random.randint(72, 92),
                "issues": [],
                "suggestions": ["Good flow!"],
            },
        )

        self.session.add(feedback)
        await self.session.flush()
        await self.session.refresh(feedback)

        return FeedbackResponse.model_validate(feedback)

    # ========================================
    # End Conversation
    # ========================================

    async def end_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID,
        data: ConversationEnd,
    ) -> ConversationResponse:
        """
        End an active conversation.

        Calculates duration, generates summary feedback, updates status.

        Args:
            user_id: Authenticated user's ID
            conversation_id: Conversation to end
            data: End options (generate_summary)

        Returns:
            Updated ConversationResponse
        """
        query = select(Conversation).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise NotFoundError("Conversation")

        if conversation.status != "active":
            raise ValidationError("Conversation is already ended")

        # Calculate duration
        now = datetime.now(UTC)
        duration = int((now - conversation.started_at).total_seconds())

        # Update conversation
        conversation.status = "completed"
        conversation.ended_at = now
        conversation.duration_seconds = duration

        # Generate summary scores (placeholder)
        import random

        conversation.overall_score = random.randint(75, 95)
        conversation.pronunciation_score = random.randint(70, 95)
        conversation.grammar_score = random.randint(75, 98)
        conversation.vocabulary_score = random.randint(70, 90)
        conversation.fluency_score = random.randint(72, 92)

        # Generate session summary feedback if requested
        if data.generate_summary:
            summary_feedback = FeedbackReport(
                conversation_id=conversation_id,
                message_id=None,
                feedback_type="session_summary",
                pronunciation={"score": conversation.pronunciation_score},
                grammar={"score": conversation.grammar_score},
                vocabulary={"score": conversation.vocabulary_score},
                fluency={"score": conversation.fluency_score},
                summary={
                    "overall_score": conversation.overall_score,
                    "strengths": ["Good vocabulary usage", "Clear pronunciation"],
                    "areas_to_improve": ["Work on complex sentences"],
                    "recommended_topics": ["Business English", "Idioms"],
                },
                text_feedback="Great practice session! Keep up the good work.",
            )
            self.session.add(summary_feedback)

        await self.session.flush()
        await self.session.refresh(conversation)
        await self.session.commit()

        return ConversationResponse.model_validate(conversation)

    # ========================================
    # List Conversations
    # ========================================

    async def list_conversations(
        self,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20,
        conversation_type: str | None = None,
        status: str | None = None,
        is_bookmarked: bool | None = None,
    ) -> ConversationListResponse:
        """
        List user's conversations with pagination and filters.

        Args:
            user_id: Authenticated user's ID
            page: Page number (1-indexed)
            page_size: Items per page
            conversation_type: Filter by type
            status: Filter by status
            is_bookmarked: Filter bookmarked only

        Returns:
            ConversationListResponse with pagination info
        """
        # Build base query
        conditions = [Conversation.user_id == user_id]

        if conversation_type:
            conditions.append(Conversation.conversation_type == conversation_type)
        if status:
            conditions.append(Conversation.status == status)
        if is_bookmarked is not None:
            conditions.append(Conversation.is_bookmarked == is_bookmarked)

        # Count total
        count_query = select(func.count(Conversation.id)).where(and_(*conditions))
        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0

        # Get page
        offset = (page - 1) * page_size
        query = (
            select(Conversation)
            .where(and_(*conditions))
            .order_by(Conversation.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(query)
        conversations = result.scalars().all()

        return ConversationListResponse(
            conversations=[ConversationSummary.model_validate(conv) for conv in conversations],
            total=total,
            page=page,
            page_size=page_size,
            has_more=(offset + len(conversations)) < total,
        )

    # ========================================
    # Update Conversation
    # ========================================

    async def update_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID,
        data: ConversationUpdate,
    ) -> ConversationResponse:
        """
        Update conversation metadata (notes, bookmark).

        Args:
            user_id: Authenticated user's ID
            conversation_id: Conversation to update
            data: Fields to update

        Returns:
            Updated ConversationResponse
        """
        query = select(Conversation).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise NotFoundError("Conversation")

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(conversation, field, value)

        await self.session.flush()
        await self.session.refresh(conversation)
        await self.session.commit()

        return ConversationResponse.model_validate(conversation)

    # ========================================
    # Delete Conversation
    # ========================================

    async def delete_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> bool:
        """
        Delete a conversation and all related data.

        Args:
            user_id: Authenticated user's ID
            conversation_id: Conversation to delete

        Returns:
            True if deleted
        """
        query = select(Conversation).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        result = await self.session.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise NotFoundError("Conversation")

        await self.session.delete(conversation)
        await self.session.commit()

        return True

    # ========================================
    # Get Messages
    # ========================================

    async def get_messages(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> list[MessageResponse]:
        """
        Get all messages in a conversation.

        Args:
            user_id: Authenticated user's ID
            conversation_id: Conversation to get messages from

        Returns:
            List of MessageResponse ordered by sequence
        """
        # Verify ownership
        conv_query = select(Conversation.id).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        conv_result = await self.session.execute(conv_query)
        if not conv_result.scalar_one_or_none():
            raise NotFoundError("Conversation")

        # Get messages
        query = (
            select(ConversationMessage)
            .where(ConversationMessage.conversation_id == conversation_id)
            .order_by(ConversationMessage.sequence_number)
        )
        result = await self.session.execute(query)
        messages = result.scalars().all()

        return [MessageResponse.model_validate(msg) for msg in messages]

    # ========================================
    # Get Feedback
    # ========================================

    async def get_session_feedback(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> FeedbackResponse | None:
        """
        Get session summary feedback for a conversation.

        Args:
            user_id: Authenticated user's ID
            conversation_id: Conversation to get feedback for

        Returns:
            FeedbackResponse if exists, None otherwise
        """
        # Verify ownership
        conv_query = select(Conversation.id).where(
            and_(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        conv_result = await self.session.execute(conv_query)
        if not conv_result.scalar_one_or_none():
            raise NotFoundError("Conversation")

        # Get summary feedback
        query = select(FeedbackReport).where(
            and_(
                FeedbackReport.conversation_id == conversation_id,
                FeedbackReport.feedback_type == "session_summary",
            )
        )
        result = await self.session.execute(query)
        feedback = result.scalar_one_or_none()

        if not feedback:
            return None

        return FeedbackResponse.model_validate(feedback)
