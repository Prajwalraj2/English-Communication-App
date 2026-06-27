"""
AI Provider Interfaces
======================

WHAT IT IS:
-----------
Abstract base classes defining contracts for AI service providers.
All concrete implementations must inherit from these interfaces.

WHY IT'S IMPORTANT:
-------------------
1. Abstraction: Separates interface from implementation
2. Flexibility: Easy to swap providers (OpenAI → Anthropic)
3. Testing: Easy to mock for unit tests
4. Type Safety: Clear contracts with type hints

INTERFACES:
-----------
- STTProvider: Speech-to-Text transcription
- LLMProvider: Language model response generation
- TTSProvider: Text-to-Speech synthesis
"""

from app.ai.interfaces.stt_interface import STTProvider, TranscriptionResult
from app.ai.interfaces.llm_interface import LLMProvider, LLMResponse, Message
from app.ai.interfaces.tts_interface import TTSProvider, VoiceConfig

__all__ = [
    "STTProvider",
    "TranscriptionResult",
    "LLMProvider",
    "LLMResponse",
    "Message",
    "TTSProvider",
    "VoiceConfig",
]
