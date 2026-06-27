"""
Generate Response Node
======================

WHAT IT DOES:
-------------
Generates AI response using LLM provider.
Considers user level and conversation context.

RESPONSIBILITIES:
-----------------
1. Call LLM with conversation history
2. Adjust response complexity for user level
3. Add AI message to conversation history
4. Update response metrics
"""

from datetime import datetime, UTC
import structlog

from langchain_core.messages import AIMessage

from app.ai.orchestration.states import ConversationState, UserLevel
from app.ai.interfaces.llm_interface import Message
from app.ai.factory import AIServiceFactory

logger = structlog.get_logger()


def get_max_tokens_for_level(level: UserLevel) -> int:
    """
    Adjust response length based on user level.
    
    Beginners get shorter responses, advanced get longer.
    """
    level_tokens = {
        UserLevel.A1: 60,    # Very short, simple
        UserLevel.A2: 80,    # Short
        UserLevel.B1: 120,   # Medium
        UserLevel.B2: 160,   # Longer
        UserLevel.C1: 200,   # Full responses
        UserLevel.C2: 250,   # Complex responses
    }
    return level_tokens.get(level, 120)


async def generate_response_node(state: ConversationState) -> dict:
    """
    Generate AI response using LLM.
    
    Uses conversation history and context to generate
    appropriate response for user's level.
    """
    try:
        llm_provider = AIServiceFactory.get_llm_provider()
        user_ctx = state["user_context"]

        # Convert LangChain messages to our Message format
        messages = []
        for msg in state.get("messages", []):
            if hasattr(msg, "type"):
                role = "assistant" if msg.type == "ai" else msg.type
                if role == "human":
                    role = "user"
            else:
                role = getattr(msg, "role", "user")

            messages.append(Message(
                role=role,
                content=msg.content,
            ))

        # Get appropriate max tokens for user level
        max_tokens = get_max_tokens_for_level(user_ctx.current_level)

        logger.debug(
            "Generating LLM response",
            session_id=state["session_id"],
            message_count=len(messages),
            max_tokens=max_tokens,
        )

        # Generate response
        response = await llm_provider.generate(
            messages=messages,
            temperature=0.7,
            max_tokens=max_tokens,
        )

        response_text = response.content
        word_count = len(response_text.split())

        # Create AI message
        ai_message = AIMessage(
            content=response_text,
            additional_kwargs={
                "word_count": word_count,
                "model": response.model,
                "tokens_used": response.usage.total_tokens if response.usage else 0,
            }
        )

        logger.info(
            "LLM response generated",
            session_id=state["session_id"],
            word_count=word_count,
            tokens=response.usage.total_tokens if response.usage else 0,
        )

        return {
            "messages": [ai_message],
            "current_response": response_text,
            "total_words_ai": state.get("total_words_ai", 0) + word_count,
            "updated_at": datetime.now(UTC).isoformat(),
        }

    except Exception as e:
        logger.error(
            "LLM generation failed",
            session_id=state["session_id"],
            error=str(e),
        )
        return {
            "error": f"Response generation failed: {str(e)}",
            "retry_count": state.get("retry_count", 0) + 1,
        }
