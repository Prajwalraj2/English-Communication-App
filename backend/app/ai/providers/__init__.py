"""
AI Provider Implementations
===========================

WHAT IT IS:
-----------
Concrete implementations of AI service interfaces.
Each provider connects to a specific AI service.

WHY IT'S IMPORTANT:
-------------------
1. Real Integration: Actual API calls to AI services
2. Error Handling: Provider-specific error handling
3. Optimization: Provider-specific optimizations

PROVIDERS:
----------
STT (Speech-to-Text):
- DeepgramSTT: Fast, accurate, real-time streaming

LLM (Language Model):
- OpenAILLM: GPT-4o, GPT-4-turbo

TTS (Text-to-Speech):
- ElevenLabsTTS: High-quality, natural-sounding voices
"""

from app.ai.providers.stt.deepgram_stt import DeepgramSTT
from app.ai.providers.llm.openai_llm import OpenAILLM
from app.ai.providers.tts.elevenlabs_tts import ElevenLabsTTS

__all__ = [
    "DeepgramSTT",
    "OpenAILLM",
    "ElevenLabsTTS",
]
