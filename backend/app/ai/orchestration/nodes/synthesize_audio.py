"""
Synthesize Audio Node
=====================

WHAT IT DOES:
-------------
Converts AI response text to speech using TTS provider.
Uses user's preferred voice settings.

RESPONSIBILITIES:
-----------------
1. Get TTS provider
2. Configure voice based on user preferences
3. Synthesize audio from response text
4. Store audio bytes in state
"""

from datetime import datetime, UTC
import structlog

from app.ai.orchestration.states import ConversationState
from app.ai.interfaces.tts_interface import VoiceConfig
from app.ai.factory import AIServiceFactory

logger = structlog.get_logger()


async def synthesize_audio_node(state: ConversationState) -> dict:
    """
    Convert AI response text to speech.
    
    Uses user's voice preferences for natural-sounding audio.
    """
    response_text = state.get("current_response", "")

    if not response_text:
        return {}  # No response to synthesize

    user_ctx = state["user_context"]

    try:
        tts_provider = AIServiceFactory.get_tts_provider()

        # Configure voice based on user preferences
        voice_config = VoiceConfig(
            voice_id=user_ctx.voice_id or "EXAVITQu4vr4xnSDxMaL",  # Default to Sarah
            speed=user_ctx.voice_speed,
            stability=0.5,
            similarity_boost=0.75,
        )

        logger.debug(
            "Synthesizing audio",
            session_id=state["session_id"],
            text_length=len(response_text),
            voice_id=voice_config.voice_id,
        )

        # Synthesize audio
        audio_bytes = await tts_provider.synthesize(
            text=response_text,
            voice=voice_config,
        )

        logger.info(
            "Audio synthesized",
            session_id=state["session_id"],
            audio_size=len(audio_bytes),
        )

        return {
            "current_response_audio": audio_bytes,
            "updated_at": datetime.now(UTC).isoformat(),
        }

    except Exception as e:
        logger.error(
            "TTS synthesis failed",
            session_id=state["session_id"],
            error=str(e),
        )
        # Don't fail - response can be text-only
        return {}
