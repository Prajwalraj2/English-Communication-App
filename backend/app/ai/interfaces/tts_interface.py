"""
Text-to-Speech (TTS) Provider Interface
=======================================

WHAT IT IS:
-----------
Abstract interface for Text-to-Speech providers.
Defines the contract for synthesizing speech from text.

WHY IT'S IMPORTANT:
-------------------
1. Provider Agnostic: Switch between ElevenLabs, Azure, Google easily
2. Streaming Support: Stream audio chunks for faster playback start
3. Voice Configuration: Customizable voice settings per user

IMPLEMENTATIONS:
----------------
- ElevenLabsTTS: High-quality, natural-sounding voices
- AzureTTS: Microsoft Azure Neural TTS
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator


@dataclass
class VoiceConfig:
    """
    Voice configuration for TTS synthesis.
    
    Attributes:
        voice_id: Provider-specific voice identifier
        speed: Speech rate multiplier (1.0 = normal)
        pitch: Voice pitch adjustment (1.0 = normal)
        stability: Voice consistency (ElevenLabs specific)
        similarity_boost: Voice similarity (ElevenLabs specific)
    """
    voice_id: str
    speed: float = 1.0
    pitch: float = 1.0
    stability: float = 0.5
    similarity_boost: float = 0.75


@dataclass
class VoiceInfo:
    """
    Information about an available voice.
    
    Used for listing available voices to users.
    """
    voice_id: str
    name: str
    gender: str  # "male" or "female"
    language: str = "en"
    preview_url: str | None = None
    description: str | None = None


class TTSProvider(ABC):
    """
    Abstract interface for Text-to-Speech providers.
    
    All TTS implementations must provide both complete and
    streaming synthesis methods, plus voice listing.
    """

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice: VoiceConfig,
    ) -> bytes:
        """
        Synthesize complete audio from text.
        
        Used when we need the full audio before playback
        (e.g., for caching or file storage).
        
        Args:
            text: Text to convert to speech
            voice: Voice configuration settings
            
        Returns:
            Complete audio as bytes (MP3 or WAV format)
        """
        pass

    @abstractmethod
    async def synthesize_stream(
        self,
        text: str,
        voice: VoiceConfig,
    ) -> AsyncIterator[bytes]:
        """
        Stream audio chunks as they are generated.
        
        Used for real-time playback where we want to start
        playing audio before the full synthesis is complete.
        
        Args:
            text: Text to convert to speech
            voice: Voice configuration settings
            
        Yields:
            Audio chunks as bytes
        """
        pass

    @abstractmethod
    def get_available_voices(self) -> list[VoiceInfo]:
        """
        List available voices from this provider.
        
        Used to let users choose their preferred voice.
        
        Returns:
            List of available voices with metadata
        """
        pass

    @abstractmethod
    async def close(self) -> None:
        """
        Clean up resources (close HTTP clients, etc.).
        """
        pass
