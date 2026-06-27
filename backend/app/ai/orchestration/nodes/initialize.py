"""
Initialize Node
===============

WHAT IT DOES:
-------------
Sets up conversation context with appropriate system prompt.
This is the first node executed when a conversation starts.

RESPONSIBILITIES:
-----------------
1. Build system prompt based on conversation type and user level
2. Add system message to conversation history
3. Set initial conversation status
"""

from datetime import datetime, UTC
import structlog

from langchain_core.messages import SystemMessage

from app.ai.orchestration.states import (
    ConversationState,
    ConversationStatus,
    ConversationType,
)
from app.ai.orchestration.prompts import get_system_prompt, get_scenario_system_prompt

logger = structlog.get_logger()


async def initialize_node(state: ConversationState) -> dict:
    """
    Initialize the conversation with appropriate context.
    
    Builds system prompt based on:
    - Conversation type (free_talk, scenario, etc.)
    - User level (A1-C2)
    - User preferences (correction style, etc.)
    - Scenario context (if applicable)
    """
    user_ctx = state["user_context"]
    scenario_ctx = state.get("scenario_context")
    conv_type = state["conversation_type"]

    logger.info(
        "Initializing conversation",
        session_id=state["session_id"],
        conversation_type=conv_type,
        user_level=user_ctx.current_level,
    )

    # Build system prompt based on conversation type
    if conv_type == ConversationType.SCENARIO and scenario_ctx:
        # Use scenario-specific system prompt
        system_prompt = get_scenario_system_prompt(
            scenario_name=scenario_ctx.scenario_name,
            scenario_prompt=scenario_ctx.system_prompt,
            user_level=user_ctx.current_level,
            native_language=user_ctx.native_language,
            correction_style=user_ctx.correction_style,
            display_name=user_ctx.display_name,
        )
    else:
        # Use standard system prompt
        system_prompt = get_system_prompt(
            conversation_type=conv_type,
            user_level=user_ctx.current_level,
            native_language=user_ctx.native_language,
            correction_style=user_ctx.correction_style,
            display_name=user_ctx.display_name,
        )

    # Create system message
    system_message = SystemMessage(content=system_prompt)

    logger.debug(
        "Conversation initialized",
        session_id=state["session_id"],
        prompt_length=len(system_prompt),
    )

    return {
        "messages": [system_message],
        "status": ConversationStatus.WAITING_USER,
        "updated_at": datetime.now(UTC).isoformat(),
    }
