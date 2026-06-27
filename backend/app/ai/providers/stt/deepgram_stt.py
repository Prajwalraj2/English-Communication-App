"""
Deepgram Speech-to-Text Provider
================================

WHAT IT IS:
-----------
Implementation of STTProvider using Deepgram's Nova-2 model.
Provides both streaming and file-based transcription.

WHY DEEPGRAM:
-------------
1. Speed: ~300ms latency for real-time transcription
2. Accuracy: 90%+ accuracy, excellent for Indian accents
3. Features: Word timestamps, punctuation, speaker diarization
4. Pricing: $0.0043/minute (very affordable)

API DOCUMENTATION:
------------------
https://developers.deepgram.com/docs
"""

import asyncio
import structlog
from typing import AsyncIterator

from deepgram import DeepgramClient

from app.ai.interfaces.stt_interface import STTProvider, TranscriptionResult, WordInfo
from app.core.config import settings

logger = structlog.get_logger()


class DeepgramSTT(STTProvider):
    """
    Deepgram Speech-to-Text Provider.
    
    Uses Deepgram's Nova-2 model for fast, accurate transcription.
    Supports both real-time streaming and file-based transcription.
    """

    def __init__(self) -> None:
        """Initialize Deepgram client with API key."""
        if not settings.DEEPGRAM_API_KEY:
            raise ValueError("DEEPGRAM_API_KEY is required for DeepgramSTT")
        
        self.client = DeepgramClient(settings.DEEPGRAM_API_KEY)
        self.model = settings.DEEPGRAM_MODEL  # "nova-2"
        
        logger.info("DeepgramSTT initialized", model=self.model)

    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en",
        sample_rate: int = 16000,
    ) -> AsyncIterator[TranscriptionResult]:
        """
        Stream audio to Deepgram and yield transcription results.
        
        NOTE: Streaming requires WebSocket setup. For now, collect all
        audio and transcribe as a file for simplicity.
        """
        # Collect all audio chunks
        audio_chunks = []
        async for chunk in audio_stream:
            audio_chunks.append(chunk)
        
        if not audio_chunks:
            return
        
        # Transcribe collected audio
        audio_data = b"".join(audio_chunks)
        result = await self.transcribe_file(audio_data, language)
        
        if result.text:
            yield result

    async def transcribe_file(
        self,
        audio_data: bytes,
        language: str = "en",
    ) -> TranscriptionResult:
        """
        Transcribe a complete audio file using Deepgram's prerecorded API.
        
        Uses the v7 SDK API for transcription.
        """
        try:
            logger.debug(
                "Transcribing audio file",
                audio_size=len(audio_data),
                language=language,
            )

            # Send audio for transcription using v7 API
            response = await self.client.listen.asyncrest.v("1").transcribe_file(
                {"buffer": audio_data},
                model=self.model,
                language=language,
                punctuate=True,
                smart_format=True,
            )

            # Extract transcription from response
            if response.results and response.results.channels:
                channel = response.results.channels[0]
                if channel.alternatives:
                    alternative = channel.alternatives[0]
                    
                    # Build word info
                    words = []
                    if hasattr(alternative, 'words') and alternative.words:
                        words = [
                            WordInfo(
                                word=w.word,
                                start=w.start,
                                end=w.end,
                                confidence=getattr(w, 'confidence', 1.0),
                            )
                            for w in alternative.words
                        ]
                    
                    logger.info(
                        "Audio transcribed successfully",
                        text_length=len(alternative.transcript),
                    )
                    
                    return TranscriptionResult(
                        text=alternative.transcript,
                        is_final=True,
                        confidence=alternative.confidence if hasattr(alternative, 'confidence') else 0.95,
                        words=words,
                        language=language,
                    )

            # Empty result if no transcription
            logger.warning("No transcription result from Deepgram")
            return TranscriptionResult(
                text="",
                is_final=True,
                confidence=0.0,
                language=language,
            )

        except Exception as e:
            logger.error("Deepgram file transcription error", error=str(e))
            raise

    async def close(self) -> None:
        """Clean up Deepgram client resources."""
        logger.debug("DeepgramSTT closed")
