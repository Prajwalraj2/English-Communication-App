"""
Conversation Database Models
============================

WHAT IT IS:
-----------
SQLAlchemy ORM models for AI conversation sessions and messages.
This is the CORE feature of the English Communication App.

WHY IT'S IMPORTANT:
-------------------
1. Conversations are the primary user interaction point
2. Messages store the actual learning content (user speech + AI responses)
3. Feedback provides learning insights and progress tracking
4. Session data enables analytics, resumption, and review

WHAT IT DOES:
-------------
- Conversation: A practice session between user and AI
- ConversationMessage: Individual messages within a conversation
- FeedbackReport: AI-generated feedback on pronunciation, grammar, etc.

Relationships:
- User -> many Conversations
- Conversation -> many Messages
- Conversation -> many FeedbackReports
- Message -> optional FeedbackReport
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Conversation(Base):
    """
    Conversation Model - AI Practice Session

    WHY IT'S IMPORTANT:
    -------------------
    Each conversation represents a complete practice session.
    Stores session metadata, scores, and links to messages/feedback.

    CONVERSATION TYPES:
    - free_talk: Open conversation on any topic
    - scenario: Role-play scenario (e.g., job interview, ordering food)
    - impromptu: Surprise topic for spontaneous practice
    - read_aloud: Reading and pronunciation practice
    - daily_challenge: Daily themed conversation

    STATUS FLOW:
    active -> completed (normal end)
    active -> abandoned (user left without ending)
    """

    __tablename__ = "conversations"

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
    # Note: topic_id and scenario_id don't have FK constraints yet
    # because Topic/Scenario models aren't created. Add FK when Content module is built.
    topic_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        index=True,
    )
    scenario_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        index=True,
    )

    # Session Identification
    conversation_type: Mapped[str] = mapped_column(
        String(30),
        default="free_talk",
        doc="Type: free_talk, scenario, impromptu, read_aloud, daily_challenge",
    )
    session_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        doc="Unique session identifier for WebSocket connections",
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        index=True,
        doc="Status: active, completed, abandoned",
    )

    # Timing
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    duration_seconds: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        doc="Total conversation duration",
    )

    # Message Statistics
    message_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Total messages (user + AI)",
    )
    user_message_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="User messages only",
    )
    word_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        doc="Total words spoken by user",
    )

    # Performance Scores (0-100)
    overall_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        doc="Weighted average of all scores",
    )
    pronunciation_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    grammar_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    vocabulary_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    fluency_score: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # Additional Data
    extra_data: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Flexible metadata (AI model used, device info, etc.)",
    )
    user_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="User's personal notes about this conversation",
    )
    is_bookmarked: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        doc="User bookmarked for later review",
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

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages: Mapped[list["ConversationMessage"]] = relationship(
        "ConversationMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.sequence_number",
    )
    feedback_reports: Mapped[list["FeedbackReport"]] = relationship(
        "FeedbackReport",
        back_populates="conversation",
        cascade="all, delete-orphan",
    )

    # Indexes for common queries
    __table_args__ = (
        Index("idx_conversations_user_created", "user_id", "created_at"),
        Index("idx_conversations_type_status", "conversation_type", "status"),
    )

    def __repr__(self) -> str:
        return f"<Conversation(id={self.id}, type={self.conversation_type}, status={self.status})>"


class ConversationMessage(Base):
    """
    Conversation Message Model - Individual Messages

    WHY IT'S IMPORTANT:
    -------------------
    Each message is a single turn in the conversation.
    Stores user speech transcription or AI response text.
    Links to audio files and feedback for detailed analysis.

    MESSAGE ROLES:
    - user: User's spoken/typed message
    - assistant: AI's response
    - system: System messages (conversation start, errors, etc.)
    """

    __tablename__ = "conversation_messages"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Key
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Message Content
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        doc="Role: user, assistant, system",
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        doc="Message text content",
    )

    # Audio Data (for voice messages)
    audio_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="S3 URL of audio recording",
    )
    audio_duration_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        doc="Audio duration in milliseconds",
    )

    # Transcription Data
    transcription_confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        doc="STT confidence score (0-1)",
    )
    original_transcription: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Raw transcription before any corrections",
    )

    # Ordering
    sequence_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        doc="Order in conversation (1, 2, 3...)",
    )

    # Timing
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        doc="When message was sent",
    )
    processing_time_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        doc="Time to process (STT + AI + TTS)",
    )

    # Extra Data
    extra_data: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Extra data (AI model, tokens used, etc.)",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    # Relationships
    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        back_populates="messages",
    )
    feedback: Mapped["FeedbackReport | None"] = relationship(
        "FeedbackReport",
        back_populates="message",
        uselist=False,
    )

    # Index for ordered retrieval
    __table_args__ = (Index("idx_messages_conv_seq", "conversation_id", "sequence_number"),)

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, role={self.role}, seq={self.sequence_number})>"


class FeedbackReport(Base):
    """
    Feedback Report Model - AI-Generated Learning Feedback

    WHY IT'S IMPORTANT:
    -------------------
    Provides detailed analysis of user's speech/writing.
    Powers the learning insights and progress tracking.
    Can be per-message or session summary.

    FEEDBACK TYPES:
    - message: Feedback for a single user message
    - session_summary: End-of-conversation overall feedback

    SCORE FIELDS (JSONB):
    Each contains: score (0-100), issues[], suggestions[]
    """

    __tablename__ = "feedback_reports"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # Foreign Keys
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    message_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("conversation_messages.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        doc="Null for session_summary feedback",
    )

    # Feedback Type
    feedback_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        doc="Type: message, session_summary",
    )

    # Detailed Scores (JSONB for flexibility)
    pronunciation: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Pronunciation analysis: score, issues, suggestions",
    )
    grammar: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Grammar analysis: score, issues, corrections",
    )
    vocabulary: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Vocabulary usage: score, advanced_words, suggestions",
    )
    fluency: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Fluency metrics: score, pace, filler_words",
    )

    # Summary (for session_summary type)
    summary: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        doc="Overall session summary: strengths, areas_to_improve",
    )
    text_feedback: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Human-readable feedback text",
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    # Relationships
    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        back_populates="feedback_reports",
    )
    message: Mapped["ConversationMessage | None"] = relationship(
        "ConversationMessage",
        back_populates="feedback",
    )

    def __repr__(self) -> str:
        return f"<Feedback(id={self.id}, type={self.feedback_type})>"
