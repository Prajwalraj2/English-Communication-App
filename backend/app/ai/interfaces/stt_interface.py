"""
Speech-to-Text (STT) Provider Interface
=======================================

WHAT IT IS:
-----------
Abstract interface for Speech-to-Text providers.
Defines the contract that all STT implementations must follow.

WHY IT'S IMPORTANT:
-------------------
1. Provider Agnostic: Switch between Deepgram, Whisper, Azure easily
2. Streaming Support: Real-time transcription for low latency
3. Type Safety: Clear data structures for transcription results

IMPLEMENTATIONS:
----------------
- DeepgramSTT: Fast, accurate, real-time streaming
- WhisperSTT: OpenAI's Whisper model
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator


@dataclass
class WordInfo:
    """
    Word-level transcription information.
    
    Used for highlighting words in real-time and
    for pronunciation assessment alignment.
    """
    word: str
    start: float  # Start time in seconds
    end: float    # End time in seconds
    confidence: float = 1.0


@dataclass
class TranscriptionResult:
    """
    Result from speech transcription.
    
    Attributes:
        text: The transcribed text
        is_final: True if this is the final result for this audio segment
        confidence: Confidence score (0.0 to 1.0)
        words: Optional word-level timestamps for detailed analysis
        language: Detected language code (e.g., "en")
    """
    text: str
    is_final: bool
    confidence: float
    words: list[WordInfo] = field(default_factory=list)
    language: str = "en"


class STTProvider(ABC):
    """
    Abstract interface for Speech-to-Text providers.
    
    All STT implementations must provide both streaming and
    file-based transcription methods.
    """

    @abstractmethod
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en",
        sample_rate: int = 16000,
    ) -> AsyncIterator[TranscriptionResult]:
        """
        Stream audio and yield transcription results in real-time.
        
        Used for live conversation where we need instant feedback
        as the user speaks.
        
        Args:
            audio_stream: Async iterator yielding audio chunks
            language: Target language code (default: English)
            sample_rate: Audio sample rate in Hz
            
        Yields:
            TranscriptionResult objects as speech is recognized
        """
        pass

    @abstractmethod
    async def transcribe_file(
        self,
        audio_data: bytes,
        language: str = "en",
    ) -> TranscriptionResult:
        """
        Transcribe a complete audio file.
        
        Used for processing recorded audio or when streaming
        is not needed.
        
        Args:
            audio_data: Complete audio file as bytes
            language: Target language code
            
        Returns:
            Complete transcription result
        """
        pass

    @abstractmethod
    async def close(self) -> None:
        """
        Clean up resources (close connections, etc.).
        
        Should be called when the provider is no longer needed.
        """
        pass
