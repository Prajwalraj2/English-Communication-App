"""
Conversation Schemas
====================

WHAT IT IS:
-----------
Pydantic schemas for conversation-related API requests and responses.
Defines data shapes for creating, reading, and managing conversations.

WHY IT'S IMPORTANT:
-------------------
1. Input Validation: Ensures conversation data integrity
2. API Documentation: Auto-generates OpenAPI specs
3. Type Safety: Compile-time checks and IDE support
4. Response Consistency: Standardized conversation data format

WHAT IT DOES:
-------------
- ConversationCreate: Start a new conversation
- ConversationResponse: Full conversation data
- MessageCreate: Add a message to conversation
- MessageResponse: Message with metadata
- FeedbackResponse: AI-generated feedback data
"""

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

# ============================================
# Enums
# ============================================


class ConversationType(str, Enum):
    """Types of conversations available."""

    FREE_TALK = "free_talk"
    SCENARIO = "scenario"
    IMPROMPTU = "impromptu"
    READ_ALOUD = "read_aloud"
    DAILY_CHALLENGE = "daily_challenge"


class ConversationStatus(str, Enum):
    """Conversation lifecycle states."""

    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class MessageRole(str, Enum):
    """Who sent the message."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# ============================================
# Base Configuration
# ============================================


class ConversationBaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        use_enum_values=True,
    )


# ============================================
# Message Schemas
# ============================================


class MessageCreate(ConversationBaseSchema):
    """
    Create a new message in a conversation.

    Used when user sends a text/voice message.
    For voice messages, either provide audio_url (pre-uploaded to S3)
    or audio_base64 (for direct audio upload).
    """

    content: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Message text content (can be transcription for voice)",
    )
    audio_url: str | None = Field(
        None,
        description="S3 URL if voice message was pre-uploaded",
    )
    audio_base64: str | None = Field(
        None,
        description="Base64-encoded audio data for direct upload",
    )
    audio_duration_ms: int | None = Field(
        None,
        ge=0,
        description="Audio duration in milliseconds",
    )
    original_transcription: str | None = Field(
        None,
        description="Raw STT transcription before corrections",
    )
    transcription_confidence: float | None = Field(
        None,
        ge=0,
        le=1,
        description="STT confidence score (0-1)",
    )

    @property
    def audio_data(self) -> bytes | None:
        """Decode base64 audio to bytes if provided."""
        if self.audio_base64:
            import base64
            return base64.b64decode(self.audio_base64)
        return None


class MessageResponse(ConversationBaseSchema):
    """
    Message data returned from API.

    Includes all message metadata and optional feedback.
    """

    id: UUID
    conversation_id: UUID
    role: str
    content: str
    audio_url: str | None = None
    audio_duration_ms: int | None = None
    transcription_confidence: float | None = None
    original_transcription: str | None = None
    sequence_number: int
    timestamp: datetime
    processing_time_ms: int | None = None
    extra_data: dict = Field(default_factory=dict)
    created_at: datetime


class MessageWithFeedback(MessageResponse):
    """Message with inline feedback (for user messages)."""

    feedback: "FeedbackResponse | None" = None


# ============================================
# Feedback Schemas
# ============================================


class FeedbackScores(ConversationBaseSchema):
    """Individual skill feedback structure."""

    score: int | None = Field(None, ge=0, le=100)
    issues: list[dict] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class FeedbackResponse(ConversationBaseSchema):
    """
    AI-generated feedback on user's speech/writing.

    Contains detailed analysis of pronunciation, grammar,
    vocabulary usage, and fluency.
    """

    id: UUID
    conversation_id: UUID
    message_id: UUID | None = None
    feedback_type: str
    pronunciation: dict = Field(default_factory=dict)
    grammar: dict = Field(default_factory=dict)
    vocabulary: dict = Field(default_factory=dict)
    fluency: dict = Field(default_factory=dict)
    summary: dict = Field(default_factory=dict)
    text_feedback: str | None = None
    created_at: datetime


# ============================================
# Conversation Schemas
# ============================================


class ConversationCreate(ConversationBaseSchema):
    """
    Start a new conversation.

    Minimal data needed to begin a practice session.
    """

    conversation_type: ConversationType = Field(
        default=ConversationType.FREE_TALK,
        description="Type of conversation",
    )
    topic_id: UUID | None = Field(
        None,
        description="Optional topic to focus on",
    )
    scenario_id: UUID | None = Field(
        None,
        description="Optional scenario for role-play",
    )
    extra_data: dict = Field(
        default_factory=dict,
        description="Additional data (device info, etc.)",
    )


class ConversationResponse(ConversationBaseSchema):
    """
    Full conversation data.

    Returned when fetching conversation details.
    """

    id: UUID
    user_id: UUID
    topic_id: UUID | None = None
    scenario_id: UUID | None = None
    conversation_type: str
    session_id: str
    status: str

    # Timing
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: int | None = None

    # Statistics
    message_count: int = 0
    user_message_count: int = 0
    word_count: int = 0

    # Scores (0-100)
    overall_score: int | None = None
    pronunciation_score: int | None = None
    grammar_score: int | None = None
    vocabulary_score: int | None = None
    fluency_score: int | None = None

    # User actions
    user_notes: str | None = None
    is_bookmarked: bool = False

    # Extra Data
    extra_data: dict = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class ConversationWithMessages(ConversationResponse):
    """Conversation with all messages included."""

    messages: list[MessageResponse] = Field(default_factory=list)


class ConversationSummary(ConversationBaseSchema):
    """
    Minimal conversation info for lists.

    Used in conversation history, recent sessions, etc.
    """

    id: UUID
    conversation_type: str
    status: str
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: int | None = None
    message_count: int = 0
    overall_score: int | None = None
    is_bookmarked: bool = False


# ============================================
# Conversation Update Schemas
# ============================================


class ConversationUpdate(ConversationBaseSchema):
    """Update conversation metadata."""

    user_notes: str | None = Field(
        None,
        max_length=1000,
        description="Personal notes about this conversation",
    )
    is_bookmarked: bool | None = None


class ConversationEnd(ConversationBaseSchema):
    """Data sent when ending a conversation."""

    generate_summary: bool = Field(
        default=True,
        description="Generate AI summary feedback",
    )


# ============================================
# List/Pagination Schemas
# ============================================


class ConversationListResponse(ConversationBaseSchema):
    """Paginated list of conversations."""

    conversations: list[ConversationSummary]
    total: int
    page: int
    page_size: int
    has_more: bool


class ConversationFilters(ConversationBaseSchema):
    """Filters for conversation list."""

    conversation_type: ConversationType | None = None
    status: ConversationStatus | None = None
    is_bookmarked: bool | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None


# ============================================
# AI Response Schema
# ============================================


class AIResponse(ConversationBaseSchema):
    """
    AI assistant's response to user message.

    Returned after processing user input.
    """

    message: MessageResponse
    feedback: FeedbackResponse | None = None
    audio_url: str | None = Field(
        None,
        description="TTS audio URL for AI response",
    )
    suggestions: list[str] = Field(
        default_factory=list,
        description="Suggested follow-up responses",
    )
