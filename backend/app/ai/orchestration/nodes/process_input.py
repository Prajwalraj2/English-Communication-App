"""
Process Input Node
==================

WHAT IT DOES:
-------------
Processes user input - either text or audio.
If audio, transcribes using STT provider.

RESPONSIBILITIES:
-----------------
1. Handle text input directly
2. Transcribe audio input using STT
3. Add user message to conversation history
4. Queue message for assessment
5. Update session statistics
"""

from datetime import datetime, UTC
from uuid import uuid4
import structlog

from langchain_core.messages import HumanMessage

from app.ai.orchestration.states import ConversationState, ConversationStatus
from app.ai.factory import AIServiceFactory

logger = structlog.get_logger()


async def process_input_node(state: ConversationState) -> dict:
    """
    Process user input through STT if audio, or directly if text.
    
    Creates HumanMessage and queues for assessment.
    """
    # Check for input
    user_input = state.get("current_user_input")
    audio_data = state.get("current_audio_data")

    # If we have audio but no text, transcribe it
    if audio_data and not user_input:
        try:
            stt_provider = AIServiceFactory.get_stt_provider()
            
            logger.debug(
                "Transcribing audio",
                session_id=state["session_id"],
                audio_size=len(audio_data),
            )

            # Transcribe the audio
            result = await stt_provider.transcribe_file(
                audio_data=audio_data,
                language="en",
            )

            user_input = result.text

            logger.info(
                "Audio transcribed",
                session_id=state["session_id"],
                text=user_input[:100] if user_input else "",
                confidence=result.confidence,
            )

        except Exception as e:
            logger.error(
                "STT transcription failed",
                session_id=state["session_id"],
                error=str(e),
            )
            return {
                "error": f"Transcription failed: {str(e)}",
                "status": ConversationStatus.ERROR,
            }

    # Handle no input case
    if not user_input:
        logger.warning(
            "No input provided",
            session_id=state["session_id"],
        )
        return {
            "error": "No input provided",
            "status": ConversationStatus.ERROR,
        }

    # Create message ID for tracking
    message_id = str(uuid4())

    # Count words for statistics
    word_count = len(user_input.split())

    # Create human message with metadata
    human_message = HumanMessage(
        content=user_input,
        id=message_id,
        additional_kwargs={
            "word_count": word_count,
            "has_audio": audio_data is not None,
        }
    )

    # Update user context stats
    user_ctx = state["user_context"]
    user_ctx.session_messages += 1
    user_ctx.session_words_spoken += word_count

    logger.info(
        "User input processed",
        session_id=state["session_id"],
        message_id=message_id,
        word_count=word_count,
    )

    return {
        "messages": [human_message],
        "current_user_input": user_input,
        "current_audio_data": None,  # Clear audio after processing
        "pending_assessments": state.get("pending_assessments", []) + [message_id],
        "total_words_user": state.get("total_words_user", 0) + word_count,
        "turn_count": state.get("turn_count", 0) + 1,
        "status": ConversationStatus.PROCESSING,
        "user_context": user_ctx,
        "updated_at": datetime.now(UTC).isoformat(),
    }
