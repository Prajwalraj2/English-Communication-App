"""
LangGraph Conversation State
============================

WHAT IT IS:
-----------
TypedDict definitions for conversation state that flows through LangGraph.
This is the single source of truth for all conversation data.

WHY IT'S IMPORTANT:
-------------------
1. Type Safety: All state fields are typed
2. Predictability: Clear structure for state updates
3. Debugging: Easy to inspect state at any point
4. Persistence: State can be saved/restored via checkpointing

STATE FLOW:
-----------
Initial State → [Process Input] → [Generate Response] → [Send Response] → Loop
                                          ↓
                                    [Assessment] → [Feedback]
"""

from dataclasses import dataclass, field
from datetime import datetime, UTC
from enum import Enum
from typing import TypedDict, Annotated
from uuid import uuid4

from langchain_core.messages import BaseMessage


class ConversationType(str, Enum):
    """Types of conversation sessions."""
    FREE_TALK = "free_talk"           # Open conversation
    SCENARIO = "scenario"              # Role-play scenario
    IMPROMPTU = "impromptu"           # Impromptu speaking
    READ_ALOUD = "read_aloud"         # Reading practice
    DAILY_CHALLENGE = "daily_challenge"  # Daily challenge


class ConversationStatus(str, Enum):
    """Current status of the conversation."""
    ACTIVE = "active"                 # Conversation in progress
    WAITING_USER = "waiting_user"     # Waiting for user input
    WAITING_AI = "waiting_ai"         # AI is processing
    PROCESSING = "processing"         # Processing in progress
    COMPLETED = "completed"           # Conversation ended normally
    ERROR = "error"                   # Error occurred


class UserLevel(str, Enum):
    """CEFR language proficiency levels."""
    A1 = "A1"  # Beginner
    A2 = "A2"  # Elementary
    B1 = "B1"  # Intermediate
    B2 = "B2"  # Upper Intermediate
    C1 = "C1"  # Advanced
    C2 = "C2"  # Proficient


@dataclass
class UserContext:
    """
    User-specific context for personalization.
    
    Loaded from user profile and preferences at conversation start.
    Used to customize AI responses and assessment.
    """
    user_id: str
    display_name: str
    native_language: str = "hi"  # Hindi default for Indian users
    current_level: UserLevel = UserLevel.A2
    target_level: UserLevel = UserLevel.B1
    daily_goal_minutes: int = 10
    voice_speed: float = 1.0
    voice_gender: str = "female"  # "male" or "female"
    voice_id: str | None = None   # Specific voice ID if set
    correction_style: str = "balanced"  # immediate, balanced, end_only

    # Session statistics (updated during conversation)
    session_messages: int = 0
    session_words_spoken: int = 0
    session_start_time: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class ScenarioContext:
    """
    Context for scenario-based conversations.
    
    Loaded when user selects a specific practice scenario.
    Provides structured conversation flow and vocabulary.
    """
    scenario_id: str
    scenario_name: str
    system_prompt: str
    initial_message: str
    difficulty: str = "intermediate"
    vocabulary: list[dict] = field(default_factory=list)
    sample_prompts: list[str] = field(default_factory=list)
    context_variables: dict = field(default_factory=dict)


@dataclass
class AssessmentResult:
    """
    Result from speech assessment.
    
    Contains scores and detailed feedback for:
    - Pronunciation
    - Grammar
    - Vocabulary
    - Fluency
    """
    message_id: str

    # Pronunciation (0-100)
    pronunciation_score: int = 0
    pronunciation_issues: list[dict] = field(default_factory=list)

    # Grammar (0-100)
    grammar_score: int = 0
    grammar_errors: list[dict] = field(default_factory=list)

    # Vocabulary (0-100)
    vocabulary_score: int = 0
    vocabulary_level: str = "A2"
    advanced_words_used: list[str] = field(default_factory=list)
    suggested_upgrades: list[dict] = field(default_factory=list)

    # Fluency (0-100)
    fluency_score: int = 0
    words_per_minute: int = 0
    filler_words: dict = field(default_factory=dict)
    pause_count: int = 0


@dataclass
class PendingFeedback:
    """Feedback waiting to be sent to user."""
    message_id: str
    assessment: AssessmentResult
    text_feedback: str = ""
    suggestions: list[str] = field(default_factory=list)
    ready: bool = False


def _add_messages(left: list[BaseMessage], right: list[BaseMessage]) -> list[BaseMessage]:
    """Reducer function for message list - appends new messages."""
    return left + right


class ConversationState(TypedDict, total=False):
    """
    Main state object that flows through the LangGraph.
    
    This TypedDict defines all possible state fields.
    Not all fields are required (total=False).
    """

    # ========================================
    # Session Identification
    # ========================================
    session_id: str
    conversation_id: str

    # ========================================
    # Conversation Type and Status
    # ========================================
    conversation_type: ConversationType
    status: ConversationStatus

    # ========================================
    # Message History
    # ========================================
    # Uses LangGraph's message reducer pattern
    messages: Annotated[list[BaseMessage], _add_messages]

    # ========================================
    # Current Turn Data
    # ========================================
    current_user_input: str | None      # Transcribed text from user
    current_audio_data: bytes | None    # Raw audio bytes (if available)
    current_response: str | None        # AI response text
    current_response_audio: bytes | None  # AI response audio

    # ========================================
    # Context
    # ========================================
    user_context: UserContext
    scenario_context: ScenarioContext | None

    # ========================================
    # Assessment Pipeline
    # ========================================
    pending_assessments: list[str]      # Message IDs waiting for assessment
    assessment_results: list[AssessmentResult]
    pending_feedback: list[PendingFeedback]

    # ========================================
    # Conversation Metrics
    # ========================================
    turn_count: int
    total_words_user: int
    total_words_ai: int

    # ========================================
    # Error Handling
    # ========================================
    error: str | None
    retry_count: int

    # ========================================
    # Timestamps
    # ========================================
    created_at: str
    updated_at: str

    # ========================================
    # Response Package (for graph output)
    # ========================================
    response_package: dict | None  # Contains text, audio, feedback for delivery


def create_initial_state(
    session_id: str,
    conversation_id: str,
    user_context: UserContext,
    conversation_type: ConversationType = ConversationType.FREE_TALK,
    scenario_context: ScenarioContext | None = None,
) -> ConversationState:
    """
    Create initial conversation state.
    
    Called when starting a new conversation session.
    Sets up all required fields with default values.
    """
    now = datetime.now(UTC).isoformat()

    return ConversationState(
        session_id=session_id,
        conversation_id=conversation_id,
        conversation_type=conversation_type,
        status=ConversationStatus.ACTIVE,
        messages=[],
        current_user_input=None,
        current_audio_data=None,
        current_response=None,
        current_response_audio=None,
        user_context=user_context,
        scenario_context=scenario_context,
        pending_assessments=[],
        assessment_results=[],
        pending_feedback=[],
        turn_count=0,
        total_words_user=0,
        total_words_ai=0,
        error=None,
        retry_count=0,
        created_at=now,
        updated_at=now,
        response_package=None,
    )
