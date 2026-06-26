"""
Conversations API Router
========================

WHAT IT IS:
-----------
FastAPI router for AI conversation management endpoints.
Handles the full lifecycle of practice conversations.

WHY IT'S IMPORTANT:
-------------------
This is the CORE feature of the app - where users practice English.
Endpoints enable:
1. Starting new conversations
2. Exchanging messages with AI
3. Receiving feedback
4. Reviewing conversation history

WHAT IT DOES:
-------------
- POST /conversations - Start new conversation
- GET /conversations - List user's conversations
- GET /conversations/{id} - Get conversation details
- GET /conversations/{id}/messages - Get all messages
- POST /conversations/{id}/messages - Send message, get AI response
- POST /conversations/{id}/end - End conversation
- PATCH /conversations/{id} - Update notes/bookmark
- DELETE /conversations/{id} - Delete conversation
- GET /conversations/{id}/feedback - Get session feedback

All endpoints require authentication.
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.conversations.schemas import (
    AIResponse,
    ConversationCreate,
    ConversationEnd,
    ConversationListResponse,
    ConversationResponse,
    ConversationUpdate,
    ConversationWithMessages,
    FeedbackResponse,
    MessageCreate,
    MessageResponse,
)
from app.api.v1.conversations.service import ConversationService
from app.db.session import get_db
from app.dependencies import CurrentUserId
from app.schemas.responses import SuccessResponse

# Create router
router = APIRouter(prefix="/conversations", tags=["Conversations"])


# ========================================
# Dependency: Conversation Service
# ========================================


async def get_conversation_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConversationService:
    """Dependency injection for ConversationService."""
    return ConversationService(db)


ConversationServiceDep = Annotated[ConversationService, Depends(get_conversation_service)]


# ========================================
# Create Conversation
# ========================================


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Start new conversation",
    description="""
    Start a new AI conversation session.

    **Conversation Types:**
    - `free_talk` - Open conversation on any topic
    - `scenario` - Role-play scenario (provide scenario_id)
    - `impromptu` - Surprise topic for spontaneous practice
    - `read_aloud` - Reading and pronunciation practice
    - `daily_challenge` - Daily themed conversation

    **Returns:** Conversation with unique `session_id` for WebSocket connection.

    **Requires:** Valid access token
    """,
)
async def create_conversation(
    user_id: CurrentUserId,
    data: ConversationCreate,
    service: ConversationServiceDep,
) -> ConversationResponse:
    """Start a new conversation."""
    return await service.create_conversation(user_id, data)


# ========================================
# List Conversations
# ========================================


@router.get(
    "",
    response_model=ConversationListResponse,
    summary="List conversations",
    description="""
    Get paginated list of user's conversations.

    **Filters:**
    - `conversation_type` - Filter by type
    - `status` - Filter by status (active, completed, abandoned)
    - `is_bookmarked` - Show only bookmarked

    **Sorting:** Most recent first

    **Requires:** Valid access token
    """,
)
async def list_conversations(
    user_id: CurrentUserId,
    service: ConversationServiceDep,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    conversation_type: str | None = Query(None, description="Filter by type"),
    conv_status: str | None = Query(None, alias="status", description="Filter by status"),
    is_bookmarked: bool | None = Query(None, description="Filter bookmarked"),
) -> ConversationListResponse:
    """List user's conversations with filters."""
    return await service.list_conversations(
        user_id=user_id,
        page=page,
        page_size=page_size,
        conversation_type=conversation_type,
        status=conv_status,
        is_bookmarked=is_bookmarked,
    )


# ========================================
# Get Conversation
# ========================================


@router.get(
    "/{conversation_id}",
    response_model=ConversationWithMessages,
    summary="Get conversation with messages",
    description="""
    Get conversation details including all messages.

    **Use this for:**
    - Resuming a conversation
    - Reviewing conversation history
    - Conversation detail screen

    **Requires:** Valid access token
    """,
)
async def get_conversation(
    user_id: CurrentUserId,
    conversation_id: UUID,
    service: ConversationServiceDep,
) -> ConversationWithMessages:
    """Get conversation with all messages."""
    return await service.get_conversation_with_messages(user_id, conversation_id)


# ========================================
# Get Messages
# ========================================


@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
    summary="Get conversation messages",
    description="""
    Get all messages in a conversation.

    **Returns:** Ordered list of messages by sequence number

    **Requires:** Valid access token
    """,
)
async def get_messages(
    user_id: CurrentUserId,
    conversation_id: UUID,
    service: ConversationServiceDep,
) -> list[MessageResponse]:
    """Get all messages in conversation."""
    return await service.get_messages(user_id, conversation_id)


# ========================================
# Send Message
# ========================================


@router.post(
    "/{conversation_id}/messages",
    response_model=AIResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send message and get AI response",
    description="""
    Send a message in an active conversation.

    **What happens:**
    1. User message is saved
    2. AI generates response
    3. Feedback is generated for user message
    4. AI response is returned with feedback

    **Request Body:**
    - `content` - Text content (required)
    - `audio_url` - S3 URL if voice message
    - `audio_duration_ms` - Audio duration
    - `transcription_confidence` - STT confidence

    **Returns:**
    - AI assistant's response message
    - Feedback on user's message (pronunciation, grammar, etc.)
    - Audio URL for TTS (if enabled)
    - Suggested follow-up responses

    **Requires:** Valid access token, active conversation
    """,
)
async def send_message(
    user_id: CurrentUserId,
    conversation_id: UUID,
    data: MessageCreate,
    service: ConversationServiceDep,
) -> AIResponse:
    """Send message and get AI response."""
    return await service.add_user_message(user_id, conversation_id, data)


# ========================================
# End Conversation
# ========================================


@router.post(
    "/{conversation_id}/end",
    response_model=ConversationResponse,
    summary="End conversation",
    description="""
    End an active conversation.

    **What happens:**
    1. Duration is calculated
    2. Overall scores are computed
    3. Session summary feedback is generated (optional)
    4. Status changes to 'completed'

    **Options:**
    - `generate_summary` - Generate AI summary feedback (default: true)

    **Requires:** Valid access token, active conversation
    """,
)
async def end_conversation(
    user_id: CurrentUserId,
    conversation_id: UUID,
    data: ConversationEnd,
    service: ConversationServiceDep,
) -> ConversationResponse:
    """End active conversation."""
    return await service.end_conversation(user_id, conversation_id, data)


# ========================================
# Update Conversation
# ========================================


@router.patch(
    "/{conversation_id}",
    response_model=ConversationResponse,
    summary="Update conversation",
    description="""
    Update conversation metadata.

    **Updatable fields:**
    - `user_notes` - Personal notes about the conversation
    - `is_bookmarked` - Bookmark for later review

    **Requires:** Valid access token
    """,
)
async def update_conversation(
    user_id: CurrentUserId,
    conversation_id: UUID,
    data: ConversationUpdate,
    service: ConversationServiceDep,
) -> ConversationResponse:
    """Update conversation metadata."""
    return await service.update_conversation(user_id, conversation_id, data)


# ========================================
# Delete Conversation
# ========================================


@router.delete(
    "/{conversation_id}",
    response_model=SuccessResponse,
    summary="Delete conversation",
    description="""
    Delete a conversation and all related data.

    **Warning:** This permanently deletes:
    - The conversation record
    - All messages
    - All feedback reports

    **Requires:** Valid access token
    """,
)
async def delete_conversation(
    user_id: CurrentUserId,
    conversation_id: UUID,
    service: ConversationServiceDep,
) -> SuccessResponse:
    """Delete conversation."""
    await service.delete_conversation(user_id, conversation_id)
    return SuccessResponse(message="Conversation deleted successfully")


# ========================================
# Get Session Feedback
# ========================================


@router.get(
    "/{conversation_id}/feedback",
    response_model=FeedbackResponse | None,
    summary="Get session feedback",
    description="""
    Get the session summary feedback for a completed conversation.

    **Contains:**
    - Overall scores (pronunciation, grammar, vocabulary, fluency)
    - Strengths and areas to improve
    - Recommended topics for practice
    - Text summary

    **Note:** Only available for completed conversations with `generate_summary=true`

    **Requires:** Valid access token
    """,
)
async def get_session_feedback(
    user_id: CurrentUserId,
    conversation_id: UUID,
    service: ConversationServiceDep,
) -> FeedbackResponse | None:
    """Get session summary feedback."""
    return await service.get_session_feedback(user_id, conversation_id)
