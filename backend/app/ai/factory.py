"""
AI Service Factory
==================

WHAT IT IS:
-----------
Factory pattern for creating AI service provider instances.
Centralizes provider creation and enables dependency injection.

WHY IT'S IMPORTANT:
-------------------
1. Single Point: All AI provider instantiation in one place
2. Configuration: Reads provider selection from settings
3. Caching: Reuses provider instances (singleton pattern)
4. Flexibility: Easy to switch providers via environment variables

USAGE:
------
```python
from app.ai.factory import AIServiceFactory

# Get providers
stt = AIServiceFactory.get_stt_provider()
llm = AIServiceFactory.get_llm_provider()
tts = AIServiceFactory.get_tts_provider()
```
"""

import structlog
from typing import TYPE_CHECKING

from app.core.config import settings

if TYPE_CHECKING:
    from app.ai.interfaces import STTProvider, LLMProvider, TTSProvider

logger = structlog.get_logger()


class AIServiceFactory:
    """
    Factory for creating AI service provider instances.
    
    Uses singleton pattern to reuse provider instances.
    Provider selection is based on environment configuration.
    """

    # Cached provider instances (singleton)
    _stt_instance: "STTProvider | None" = None
    _llm_instance: "LLMProvider | None" = None
    _tts_instance: "TTSProvider | None" = None

    @classmethod
    def get_stt_provider(cls, provider: str | None = None) -> "STTProvider":
        """
        Get Speech-to-Text provider instance.
        
        Args:
            provider: Override default provider (optional)
            
        Returns:
            STT provider instance
            
        Raises:
            ValueError: If provider is unknown
        """
        provider = provider or settings.STT_PROVIDER

        # Return cached instance if same provider
        if cls._stt_instance is not None:
            return cls._stt_instance

        if provider == "deepgram":
            from app.ai.providers.stt.deepgram_stt import DeepgramSTT
            cls._stt_instance = DeepgramSTT()
        elif provider == "whisper":
            # TODO: Implement WhisperSTT when needed
            raise NotImplementedError("Whisper STT not yet implemented")
        else:
            raise ValueError(f"Unknown STT provider: {provider}")

        logger.info("STT provider created", provider=provider)
        return cls._stt_instance

    @classmethod
    def get_llm_provider(cls, provider: str | None = None) -> "LLMProvider":
        """
        Get Language Model provider instance.
        
        Args:
            provider: Override default provider (optional)
            
        Returns:
            LLM provider instance
            
        Raises:
            ValueError: If provider is unknown
        """
        provider = provider or settings.LLM_PROVIDER

        # Return cached instance if same provider
        if cls._llm_instance is not None:
            return cls._llm_instance

        if provider == "openai":
            from app.ai.providers.llm.openai_llm import OpenAILLM
            cls._llm_instance = OpenAILLM()
        elif provider == "anthropic":
            # TODO: Implement AnthropicLLM when needed
            raise NotImplementedError("Anthropic LLM not yet implemented")
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")

        logger.info("LLM provider created", provider=provider)
        return cls._llm_instance

    @classmethod
    def get_tts_provider(cls, provider: str | None = None) -> "TTSProvider":
        """
        Get Text-to-Speech provider instance.
        
        Args:
            provider: Override default provider (optional)
            
        Returns:
            TTS provider instance
            
        Raises:
            ValueError: If provider is unknown
        """
        provider = provider or settings.TTS_PROVIDER

        # Return cached instance if same provider
        if cls._tts_instance is not None:
            return cls._tts_instance

        if provider == "elevenlabs":
            from app.ai.providers.tts.elevenlabs_tts import ElevenLabsTTS
            cls._tts_instance = ElevenLabsTTS()
        elif provider == "azure":
            # TODO: Implement AzureTTS when needed
            raise NotImplementedError("Azure TTS not yet implemented")
        else:
            raise ValueError(f"Unknown TTS provider: {provider}")

        logger.info("TTS provider created", provider=provider)
        return cls._tts_instance

    @classmethod
    async def close_all(cls) -> None:
        """
        Close all provider instances and release resources.
        
        Should be called during application shutdown.
        """
        if cls._stt_instance:
            await cls._stt_instance.close()
            cls._stt_instance = None

        if cls._llm_instance:
            await cls._llm_instance.close()
            cls._llm_instance = None

        if cls._tts_instance:
            await cls._tts_instance.close()
            cls._tts_instance = None

        logger.info("All AI providers closed")

    @classmethod
    def reset(cls) -> None:
        """
        Reset factory state (clear cached instances).
        
        Useful for testing or when configuration changes.
        """
        cls._stt_instance = None
        cls._llm_instance = None
        cls._tts_instance = None
        logger.debug("AI factory reset")


# Dependency injection helpers for FastAPI
def get_stt_provider() -> "STTProvider":
    """FastAPI dependency for STT provider."""
    return AIServiceFactory.get_stt_provider()


def get_llm_provider() -> "LLMProvider":
    """FastAPI dependency for LLM provider."""
    return AIServiceFactory.get_llm_provider()


def get_tts_provider() -> "TTSProvider":
    """FastAPI dependency for TTS provider."""
    return AIServiceFactory.get_tts_provider()
