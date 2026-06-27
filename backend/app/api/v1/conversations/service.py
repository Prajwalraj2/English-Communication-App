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
3. AI Integration: Uses LangGraph for conversation orchestration
4. Analytics: Tracks usage and performance metrics

WHAT IT DOES:
-------------
- Start new conversations with unique session IDs
- Add messages (user + AI responses via LangGraph)
- End conversations with summary generation
- List and filter conversation history
- Bookmark and annotate conversations
- Generate real-time feedback using AI assessment
"""

import secrets
import structlog
import time
from datetime import UTC, datetime
from uuid import UUID
from typing import Any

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

# AI Integration imports
from app.ai.orchestration.graph import get_conversation_graph
from app.ai.orchestration.states import (
    ConversationState,
    ConversationType as AIConversationType,
    ScenarioContext,
    UserContext,
    UserLevel,
    create_initial_state,
)

# Content models for scenario loading
from app.db.models.content import Scenario

# Storage Service import
from app.services.storage import get_storage_service

# Progress Service import
from app.api.v1.progress.service import ProgressService

logger = structlog.get_logger()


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
        Add user message and generate AI response using LangGraph.

        This is the main conversation turn:
        1. Validate conversation is active
        2. Add user message to database
        3. Generate AI response using LangGraph orchestration
        4. Generate assessment feedback
        5. Store AI response and feedback
        6. Return AI response with feedback

        Args:
            user_id: Authenticated user's ID
            conversation_id: Active conversation
            data: User's message content

        Returns:
            AIResponse with assistant message and feedback
        """
        import time
        start_time = time.time()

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

        # Get or create conversation state for AI processing
        ai_state = await self._get_or_create_ai_state(conversation, user_id)

        # Process turn through LangGraph
        ai_result = await self._process_ai_turn(ai_state, data.content, data.audio_data)

        processing_time_ms = int((time.time() - start_time) * 1000)

        # Extract AI response
        ai_content = ai_result.get("response_text", "I understand. Please continue.")
        ai_audio = ai_result.get("response_audio")
        feedback_data = ai_result.get("feedback")

        # Upload audio to R2 storage if available
        audio_url = None
        if ai_audio:
            storage = get_storage_service()
            # Generate a temporary message ID for storage
            temp_message_id = f"msg_{int(time.time() * 1000)}_{secrets.token_hex(4)}"
            audio_url = await storage.upload_audio(
                audio_bytes=ai_audio,
                conversation_id=str(conversation_id),
                message_id=temp_message_id,
            )
            logger.info(
                "Audio uploaded to R2",
                conversation_id=str(conversation_id),
                audio_url=audio_url,
            )

        # Create AI message
        ai_message = ConversationMessage(
            conversation_id=conversation_id,
            role="assistant",
            content=ai_content,
            audio_url=audio_url,  # Store the R2 URL
            sequence_number=current_count + 2,
            processing_time_ms=processing_time_ms,
            extra_data={
                "model": "gpt-4o",
                "has_audio": audio_url is not None,
            },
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

        # Store feedback in database
        feedback = await self._store_feedback(
            conversation_id,
            user_message.id,
            feedback_data,
        )

        # Store conversation state for next turn
        conversation.extra_data = conversation.extra_data or {}
        conversation.extra_data["ai_state"] = self._serialize_ai_state(ai_result.get("state", {}))

        await self.session.commit()

        # Update user progress (streak, skills, daily stats, XP)
        progress_result = await self._update_user_progress(
            user_id=user_id,
            conversation_id=conversation_id,
            word_count=word_count,
            processing_time_ms=processing_time_ms,
            feedback_data=feedback_data,
        )

        logger.info(
            "AI response generated",
            conversation_id=str(conversation_id),
            processing_time_ms=processing_time_ms,
            has_feedback=feedback is not None,
            xp_earned=progress_result.get("xp_earned", 0),
            streak=progress_result.get("current_streak", 0),
        )

        return AIResponse(
            message=MessageResponse.model_validate(ai_message),
            feedback=feedback,
            audio_url=audio_url,  # R2 CDN URL for audio playback
            suggestions=self._generate_suggestions(feedback_data),
        )

    async def _get_or_create_ai_state(
        self,
        conversation: Conversation,
        user_id: UUID,
    ) -> ConversationState:
        """
        Get existing AI state from conversation or create new one.
        
        Maintains conversation context across turns.
        """
        # Check for existing state in conversation extra_data
        existing_state = None
        if conversation.extra_data and "ai_state" in conversation.extra_data:
            existing_state = self._deserialize_ai_state(conversation.extra_data["ai_state"])
            if existing_state:
                return existing_state

        # Create new state for this conversation
        user_context = UserContext(
            user_id=str(user_id),
            display_name="Learner",  # TODO: Get from user profile
            native_language="hi",
            current_level=UserLevel.B1,  # TODO: Get from user preferences
            correction_style="balanced",
            voice_speed=1.0,
            voice_gender="female",
        )

        # Map conversation type
        conv_type_map = {
            "free_talk": AIConversationType.FREE_TALK,
            "scenario": AIConversationType.SCENARIO,
            "impromptu": AIConversationType.IMPROMPTU,
            "read_aloud": AIConversationType.READ_ALOUD,
            "daily_challenge": AIConversationType.DAILY_CHALLENGE,
        }
        ai_conv_type = conv_type_map.get(
            conversation.conversation_type,
            AIConversationType.FREE_TALK
        )

        # Load scenario if specified
        scenario_context = None
        if conversation.scenario_id:
            scenario_context = await self._load_scenario_context(conversation.scenario_id)
            if scenario_context:
                ai_conv_type = AIConversationType.SCENARIO

        return create_initial_state(
            session_id=conversation.session_id,
            conversation_id=str(conversation.id),
            user_context=user_context,
            conversation_type=ai_conv_type,
            scenario_context=scenario_context,
        )

    async def _load_scenario_context(
        self,
        scenario_id: UUID,
    ) -> ScenarioContext | None:
        """
        Load scenario from database and create ScenarioContext.
        
        This enables the AI to use scenario-specific system prompts
        and initial messages for role-play conversations.
        """
        try:
            query = select(Scenario).where(Scenario.id == scenario_id)
            result = await self.session.execute(query)
            scenario = result.scalar_one_or_none()
            
            if not scenario:
                logger.warning(
                    "Scenario not found",
                    scenario_id=str(scenario_id),
                )
                return None
            
            return ScenarioContext(
                scenario_id=str(scenario.id),
                scenario_name=scenario.name,
                system_prompt=scenario.system_prompt,
                initial_message=scenario.initial_message or "",
                difficulty=scenario.difficulty or "intermediate",
                vocabulary=scenario.vocabulary or [],
                sample_prompts=scenario.sample_prompts or [],
                context_variables=scenario.context or {},
            )
        except Exception as e:
            logger.error(
                "Failed to load scenario",
                scenario_id=str(scenario_id),
                error=str(e),
            )
            return None

    async def _process_ai_turn(
        self,
        state: ConversationState,
        user_input: str,
        audio_data: bytes | None = None,
    ) -> dict[str, Any]:
        """
        Process a conversation turn through LangGraph.
        
        Handles STT (if audio), LLM response generation, assessment, and TTS.
        """
        try:
            graph = get_conversation_graph()
            
            result = await graph.process_turn(
                state=state,
                user_input=user_input,
                audio_data=audio_data,
            )
            
            return result
            
        except Exception as e:
            logger.error(
                "AI processing failed, using fallback",
                error=str(e),
            )
            # Fallback to simple response if AI fails
            return {
                "response_text": self._generate_fallback_response(user_input),
                "response_audio": None,
                "feedback": None,
                "state": state,
            }

    def _generate_fallback_response(self, user_input: str) -> str:
        """Generate fallback response if AI fails."""
        import random
        responses = [
            "That's interesting! Could you tell me more about that?",
            "Great point! What else would you like to share?",
            "I understand. Can you elaborate on that thought?",
            "Excellent! Your English is improving. What else would you like to discuss?",
        ]
        return random.choice(responses)

    async def _store_feedback(
        self,
        conversation_id: UUID,
        message_id: UUID,
        feedback_data: dict | None,
    ) -> FeedbackResponse | None:
        """
        Store AI-generated feedback in database.
        
        Converts LangGraph feedback format to FeedbackReport.
        """
        if not feedback_data:
            return None

        feedback = FeedbackReport(
            conversation_id=conversation_id,
            message_id=message_id,
            feedback_type="message",
            pronunciation={
                "score": feedback_data.get("pronunciation", 80),
                "issues": [],
                "suggestions": [],
            },
            grammar={
                "score": feedback_data.get("grammar", 80),
                "errors": feedback_data.get("grammar_errors", []),
                "suggestions": [],
            },
            vocabulary={
                "score": feedback_data.get("vocabulary", 80),
                "advanced_words": [],
                "suggestions": feedback_data.get("vocabulary_suggestions", []),
            },
            fluency={
                "score": feedback_data.get("fluency", 80),
                "issues": [],
                "suggestions": [],
            },
            text_feedback=feedback_data.get("text_feedback", ""),
        )

        self.session.add(feedback)
        await self.session.flush()
        await self.session.refresh(feedback)

        return FeedbackResponse.model_validate(feedback)

    def _generate_suggestions(self, feedback_data: dict | None) -> list[str]:
        """Generate conversation suggestions based on feedback."""
        suggestions = feedback_data.get("suggestions", []) if feedback_data else []
        
        # Add default suggestions if none provided
        if not suggestions:
            suggestions = [
                "Tell me more about that.",
                "What do you think?",
                "Can you give an example?",
            ]
        
        return suggestions[:3]  # Return top 3

    async def _update_user_progress(
        self,
        user_id: UUID,
        conversation_id: UUID,
        word_count: int,
        processing_time_ms: int,
        feedback_data: dict | None,
    ) -> dict:
        """
        Update user progress after each conversation turn.
        
        Updates:
        - Daily stats (messages, words, time, XP)
        - Skill progress (grammar, vocabulary, fluency)
        - Skill history (for charts)
        - Streak (consecutive practice days)
        """
        # Extract scores from feedback
        scores = {}
        if feedback_data:
            scores = {
                "grammar_score": feedback_data.get("grammar", 0),
                "vocabulary_score": feedback_data.get("vocabulary", 0),
                "fluency_score": feedback_data.get("fluency", 0),
                "pronunciation_score": feedback_data.get("pronunciation", 0),
            }
        
        # Estimate duration from processing time (assume user took ~3x processing time)
        estimated_duration = (processing_time_ms * 3) // 1000  # Convert to seconds
        
        try:
            # Use ProgressService for the update
            progress_service = ProgressService(self.session)
            result = await progress_service.update_after_conversation(
                user_id=user_id,
                conversation_id=conversation_id,
                word_count=word_count,
                duration_seconds=estimated_duration,
                scores=scores,
            )
            return result
        except Exception as e:
            logger.error(
                "Failed to update progress",
                user_id=str(user_id),
                conversation_id=str(conversation_id),
                error=str(e),
            )
            # Return empty result on error - don't fail the whole request
            return {
                "xp_earned": 0,
                "current_streak": 0,
                "daily_goal_met": False,
            }

    def _serialize_ai_state(self, state: dict) -> dict:
        """Serialize AI state for database storage."""
        from datetime import datetime
        from enum import Enum
        
        def serialize_value(val):
            """Recursively serialize a value to JSON-compatible format."""
            if val is None:
                return None
            if isinstance(val, Enum):
                return val.value
            if isinstance(val, datetime):
                return val.isoformat()
            if isinstance(val, (str, int, float, bool)):
                return val
            if isinstance(val, dict):
                return {k: serialize_value(v) for k, v in val.items()}
            if isinstance(val, (list, tuple)):
                return [serialize_value(item) for item in val]
            if hasattr(val, "__dict__"):
                return serialize_value(val.__dict__)
            return str(val)  # Fallback to string
        
        # Remove non-serializable fields
        serializable = {}
        for key, value in state.items():
            if key.startswith("_"):
                continue  # Skip internal fields
            if key == "messages":
                # Convert LangChain messages to simple dicts
                serializable["messages"] = [
                    {"role": getattr(m, "type", "user"), "content": m.content}
                    for m in value
                ] if value else []
            elif key in ("current_audio_data", "current_response_audio"):
                continue  # Skip binary data
            elif key in ("user_context", "scenario_context"):
                # Convert dataclass to dict
                if value:
                    serializable[key] = serialize_value(value.__dict__) if hasattr(value, "__dict__") else serialize_value(value)
            elif key == "assessment_results":
                # Convert assessment results
                serializable[key] = [
                    serialize_value(a.__dict__) if hasattr(a, "__dict__") else serialize_value(a)
                    for a in value
                ] if value else []
            elif key == "pending_feedback":
                # Convert pending feedback
                serializable[key] = [
                    serialize_value(f.__dict__) if hasattr(f, "__dict__") else serialize_value(f)
                    for f in value
                ] if value else []
            else:
                serializable[key] = serialize_value(value)
        return serializable

    def _deserialize_ai_state(self, state_data: dict) -> ConversationState | None:
        """Deserialize AI state from database."""
        if not state_data:
            return None
        
        try:
            from datetime import datetime
            from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
            from app.ai.orchestration.states import (
                ConversationType as AIConversationType,
                ConversationStatus,
                UserLevel,
            )
            
            # Reconstruct messages
            messages = []
            for msg in state_data.get("messages", []):
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role == "system":
                    messages.append(SystemMessage(content=content))
                elif role == "ai" or role == "assistant":
                    messages.append(AIMessage(content=content))
                else:
                    messages.append(HumanMessage(content=content))
            
            state_data["messages"] = messages
            
            # Reconstruct enums from string values
            if "conversation_type" in state_data and isinstance(state_data["conversation_type"], str):
                state_data["conversation_type"] = AIConversationType(state_data["conversation_type"])
            
            if "status" in state_data and isinstance(state_data["status"], str):
                state_data["status"] = ConversationStatus(state_data["status"])
            
            # Reconstruct user context
            if "user_context" in state_data and isinstance(state_data["user_context"], dict):
                user_ctx = state_data["user_context"]
                
                # Convert enum strings back to enums
                if "current_level" in user_ctx and isinstance(user_ctx["current_level"], str):
                    user_ctx["current_level"] = UserLevel(user_ctx["current_level"])
                if "target_level" in user_ctx and isinstance(user_ctx["target_level"], str):
                    user_ctx["target_level"] = UserLevel(user_ctx["target_level"])
                
                # Convert datetime strings back to datetime
                if "session_start_time" in user_ctx and isinstance(user_ctx["session_start_time"], str):
                    user_ctx["session_start_time"] = datetime.fromisoformat(user_ctx["session_start_time"])
                
                state_data["user_context"] = UserContext(**user_ctx)
            
            return ConversationState(**state_data)
        except Exception as e:
            logger.warning("Failed to deserialize AI state", error=str(e))
            return None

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

        # Update progress: increment conversations_count in daily stats
        try:
            progress_service = ProgressService(self.session)
            await progress_service.update_conversation_completed(
                user_id=user_id,
                conversation_id=conversation_id,
            )
            logger.info(
                "Conversation completed - progress updated",
                conversation_id=str(conversation_id),
                duration_seconds=duration,
            )
        except Exception as e:
            logger.error(
                "Failed to update progress on conversation end",
                conversation_id=str(conversation_id),
                error=str(e),
            )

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
