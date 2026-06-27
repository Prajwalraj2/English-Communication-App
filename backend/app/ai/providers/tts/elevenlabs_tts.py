"""
ElevenLabs Text-to-Speech Provider
==================================

WHAT IT IS:
-----------
Implementation of TTSProvider using ElevenLabs' voice synthesis.
Provides both complete and streaming audio generation.

WHY ELEVENLABS:
---------------
1. Quality: Most natural-sounding AI voices
2. Latency: Low latency streaming (~300ms first byte)
3. Variety: 100+ premium voices, voice cloning
4. Emotion: Expressive speech with emotional range

API DOCUMENTATION:
------------------
https://docs.elevenlabs.io/api-reference
"""

import structlog
from typing import AsyncIterator

from elevenlabs import AsyncElevenLabs, VoiceSettings

from app.ai.interfaces.tts_interface import TTSProvider, VoiceConfig, VoiceInfo
from app.core.config import settings

logger = structlog.get_logger()


# Default voices for the app
DEFAULT_VOICES = [
    VoiceInfo(
        voice_id="EXAVITQu4vr4xnSDxMaL",
        name="Sarah",
        gender="female",
        language="en",
        description="Warm, friendly female voice - perfect for conversation practice",
    ),
    VoiceInfo(
        voice_id="JBFqnCBsd6RMkjVDRZzb",
        name="George",
        gender="male",
        language="en",
        description="Professional male voice - great for business English",
    ),
    VoiceInfo(
        voice_id="onwK4e9ZLuTAKqWW03F9",
        name="Daniel",
        gender="male",
        language="en",
        description="British accent - ideal for IELTS preparation",
    ),
    VoiceInfo(
        voice_id="XrExE9yKIg1WjnnlVkGX",
        name="Lily",
        gender="female",
        language="en",
        description="Young, energetic female voice - casual conversations",
    ),
]


class ElevenLabsTTS(TTSProvider):
    """
    ElevenLabs Text-to-Speech Provider.
    
    Uses ElevenLabs' API for high-quality voice synthesis.
    Supports both complete and streaming audio generation.
    """

    def __init__(self) -> None:
        """Initialize ElevenLabs client with API key."""
        if not settings.ELEVENLABS_API_KEY:
            raise ValueError("ELEVENLABS_API_KEY is required for ElevenLabsTTS")
        
        self.client = AsyncElevenLabs(api_key=settings.ELEVENLABS_API_KEY)
        self.model = settings.ELEVENLABS_MODEL  # "eleven_turbo_v2_5"
        self.default_voice_id = settings.ELEVENLABS_VOICE_ID
        
        logger.info("ElevenLabsTTS initialized", model=self.model)

    async def synthesize(
        self,
        text: str,
        voice: VoiceConfig,
    ) -> bytes:
        """
        Synthesize complete audio from text.
        
        Downloads the full audio before returning.
        Use when you need complete audio (e.g., for caching).
        """
        try:
            # Configure voice settings
            voice_settings = VoiceSettings(
                stability=voice.stability,
                similarity_boost=voice.similarity_boost,
                speed=voice.speed,
            )

            # Generate audio - convert() returns an async generator directly
            audio_generator = self.client.text_to_speech.convert(
                voice_id=voice.voice_id or self.default_voice_id,
                text=text,
                model_id=self.model,
                voice_settings=voice_settings,
            )

            # Collect all audio chunks
            audio_chunks = []
            async for chunk in audio_generator:
                audio_chunks.append(chunk)
            
            audio_bytes = b"".join(audio_chunks)

            logger.debug(
                "ElevenLabs audio synthesized",
                voice=voice.voice_id,
                text_length=len(text),
                audio_size=len(audio_bytes),
            )

            return audio_bytes

        except Exception as e:
            logger.error("ElevenLabs synthesis error", error=str(e))
            raise

    async def synthesize_stream(
        self,
        text: str,
        voice: VoiceConfig,
    ) -> AsyncIterator[bytes]:
        """
        Stream audio chunks as they are generated.
        
        Yields audio chunks for immediate playback.
        Better UX as audio starts playing sooner.
        """
        try:
            # Configure voice settings
            voice_settings = VoiceSettings(
                stability=voice.stability,
                similarity_boost=voice.similarity_boost,
                speed=voice.speed,
            )

            # Stream audio generation - convert() returns async generator directly
            audio_stream = self.client.text_to_speech.convert(
                voice_id=voice.voice_id or self.default_voice_id,
                text=text,
                model_id=self.model,
                voice_settings=voice_settings,
            )

            chunk_count = 0
            async for chunk in audio_stream:
                chunk_count += 1
                yield chunk

            logger.debug(
                "ElevenLabs stream completed",
                voice=voice.voice_id,
                chunks=chunk_count,
            )

        except Exception as e:
            logger.error("ElevenLabs streaming error", error=str(e))
            raise

    def get_available_voices(self) -> list[VoiceInfo]:
        """
        Return list of recommended voices for the app.
        
        Returns a curated list of voices suitable for
        English conversation practice.
        """
        return DEFAULT_VOICES

    async def close(self) -> None:
        """Clean up ElevenLabs client resources."""
        logger.debug("ElevenLabsTTS closed")
