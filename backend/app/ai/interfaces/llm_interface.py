"""
Language Model (LLM) Provider Interface
=======================================

WHAT IT IS:
-----------
Abstract interface for Large Language Model providers.
Defines the contract for generating AI responses.

WHY IT'S IMPORTANT:
-------------------
1. Provider Agnostic: Switch between OpenAI GPT, Anthropic Claude easily
2. Streaming Support: Token-by-token streaming for perceived low latency
3. Structured Messages: Clear message format for conversation history

IMPLEMENTATIONS:
----------------
- OpenAILLM: GPT-4o, GPT-4-turbo
- AnthropicLLM: Claude 3.5 Sonnet
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator, Literal


@dataclass
class Message:
    """
    A message in the conversation history.
    
    Follows the standard chat message format used by
    most LLM providers (OpenAI, Anthropic, etc.).
    
    Attributes:
        role: Who sent the message (system, user, assistant)
        content: The message text
    """
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass
class TokenUsage:
    """
    Token usage statistics for billing and monitoring.
    """
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class LLMResponse:
    """
    Response from the language model.
    
    Attributes:
        content: The generated text response
        finish_reason: Why generation stopped (stop, length, etc.)
        usage: Token usage statistics
        model: The model that generated the response
    """
    content: str
    finish_reason: str | None = None
    usage: TokenUsage = field(default_factory=TokenUsage)
    model: str | None = None


class LLMProvider(ABC):
    """
    Abstract interface for Language Model providers.
    
    All LLM implementations must provide both complete and
    streaming response generation methods.
    """

    @abstractmethod
    async def generate(
        self,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> LLMResponse:
        """
        Generate a complete response from the language model.
        
        Used when we need the full response before proceeding
        (e.g., for TTS synthesis).
        
        Args:
            messages: Conversation history including system prompt
            temperature: Randomness (0.0 = deterministic, 1.0 = creative)
            max_tokens: Maximum tokens in response
            
        Returns:
            Complete LLM response with content and metadata
        """
        pass

    @abstractmethod
    async def generate_stream(
        self,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> AsyncIterator[str]:
        """
        Stream response tokens as they are generated.
        
        Used for real-time display where we want to show
        text as it's being generated for better UX.
        
        Args:
            messages: Conversation history including system prompt
            temperature: Randomness (0.0 = deterministic, 1.0 = creative)
            max_tokens: Maximum tokens in response
            
        Yields:
            Individual tokens/chunks as strings
        """
        pass

    @abstractmethod
    async def close(self) -> None:
        """
        Clean up resources (close HTTP clients, etc.).
        """
        pass
