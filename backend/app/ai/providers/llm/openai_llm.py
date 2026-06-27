"""
OpenAI Language Model Provider
==============================

WHAT IT IS:
-----------
Implementation of LLMProvider using OpenAI's GPT models.
Provides both complete and streaming response generation.

WHY OPENAI:
-----------
1. Quality: GPT-4o is state-of-the-art for conversation
2. Speed: Fast response times (~500ms first token)
3. Features: Function calling, JSON mode, vision
4. Reliability: 99.9% uptime, enterprise-grade

API DOCUMENTATION:
------------------
https://platform.openai.com/docs/api-reference
"""

import structlog
from typing import AsyncIterator

from openai import AsyncOpenAI

from app.ai.interfaces.llm_interface import LLMProvider, LLMResponse, Message, TokenUsage
from app.core.config import settings

logger = structlog.get_logger()


class OpenAILLM(LLMProvider):
    """
    OpenAI Language Model Provider.
    
    Uses OpenAI's GPT-4o model for generating AI responses.
    Supports both complete and streaming response generation.
    """

    def __init__(self) -> None:
        """Initialize OpenAI client with API key."""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required for OpenAILLM")
        
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL  # "gpt-4o"
        self.default_temperature = settings.OPENAI_TEMPERATURE
        self.default_max_tokens = settings.OPENAI_MAX_TOKENS
        
        logger.info("OpenAILLM initialized", model=self.model)

    def _convert_messages(self, messages: list[Message]) -> list[dict]:
        """Convert Message objects to OpenAI message format."""
        return [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

    async def generate(
        self,
        messages: list[Message],
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> LLMResponse:
        """
        Generate a complete response from GPT-4o.
        
        Waits for the full response before returning.
        Use this when you need the complete text (e.g., for TTS).
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=self._convert_messages(messages),
                temperature=temperature or self.default_temperature,
                max_tokens=max_tokens or self.default_max_tokens,
            )

            # Extract response content
            choice = response.choices[0]
            content = choice.message.content or ""

            # Build usage statistics
            usage = TokenUsage()
            if response.usage:
                usage = TokenUsage(
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                )

            logger.debug(
                "OpenAI response generated",
                model=self.model,
                tokens=usage.total_tokens,
                finish_reason=choice.finish_reason,
            )

            return LLMResponse(
                content=content,
                finish_reason=choice.finish_reason,
                usage=usage,
                model=response.model,
            )

        except Exception as e:
            logger.error("OpenAI generation error", error=str(e))
            raise

    async def generate_stream(
        self,
        messages: list[Message],
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """
        Stream response tokens from GPT-4o.
        
        Yields tokens as they are generated for real-time display.
        Better UX as users see text appearing progressively.
        """
        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=self._convert_messages(messages),
                temperature=temperature or self.default_temperature,
                max_tokens=max_tokens or self.default_max_tokens,
                stream=True,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    yield content

            logger.debug("OpenAI stream completed", model=self.model)

        except Exception as e:
            logger.error("OpenAI streaming error", error=str(e))
            raise

    async def close(self) -> None:
        """Clean up OpenAI client resources."""
        await self.client.close()
        logger.debug("OpenAILLM closed")
