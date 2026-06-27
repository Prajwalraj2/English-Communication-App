"""
LangGraph Edge Conditions
=========================

WHAT IT IS:
-----------
Edge condition functions that determine graph routing.
These functions decide which node to execute next.

WHY IT'S IMPORTANT:
-------------------
1. Flow Control: Determines conversation flow
2. Conditional Logic: Different paths based on state
3. Error Handling: Routes to recovery or end on errors
"""

from app.ai.orchestration.states import (
    ConversationState,
    ConversationType,
    ConversationStatus,
)


def should_send_initial(state: ConversationState) -> str:
    """
    Decide whether to send an initial AI message.
    
    Scenarios and challenges have predefined openings,
    free talk waits for user to start.
    
    Returns:
        "send_initial" or "wait_input"
    """
    conv_type = state["conversation_type"]
    scenario_ctx = state.get("scenario_context")

    # Scenarios with initial messages
    if conv_type == ConversationType.SCENARIO and scenario_ctx:
        if scenario_ctx.initial_message:
            return "send_initial"

    # Daily challenges have initial prompts
    if conv_type == ConversationType.DAILY_CHALLENGE:
        return "send_initial"

    # Impromptu speaking has topic prompts
    if conv_type == ConversationType.IMPROMPTU:
        return "send_initial"

    # Free talk waits for user to start
    return "wait_input"


def should_continue(state: ConversationState) -> str:
    """
    Decide whether to continue the conversation or end it.
    
    Checks for explicit end, errors, or natural end conditions.
    
    Returns:
        "continue" or "end"
    """
    status = state.get("status")

    # Explicit completion
    if status == ConversationStatus.COMPLETED:
        return "end"

    # Error state - check retry count
    if status == ConversationStatus.ERROR:
        retry_count = state.get("retry_count", 0)
        if retry_count >= 3:
            return "end"  # Too many retries
        return "continue"  # Try again

    # Check for very long conversations (optional safety limit)
    turn_count = state.get("turn_count", 0)
    if turn_count >= 100:  # Arbitrary limit for safety
        return "end"

    # Check for goodbye signals
    messages = state.get("messages", [])
    if messages:
        # Find the last AI message
        for msg in reversed(messages):
            msg_type = getattr(msg, "type", None)
            if msg_type == "ai":
                content = msg.content.lower()
                goodbye_phrases = [
                    "goodbye", "bye", "see you", "take care",
                    "until next time", "farewell", "have a great day"
                ]
                if any(phrase in content for phrase in goodbye_phrases):
                    return "end"
                break

    return "continue"


def route_after_error(state: ConversationState) -> str:
    """
    Route after an error occurs.
    
    Checks if error is retryable or fatal.
    
    Returns:
        "retry" or "end"
    """
    retry_count = state.get("retry_count", 0)
    error = state.get("error", "")

    # Transient errors that can be retried
    transient_errors = ["timeout", "rate limit", "temporary", "connection"]
    if any(e in error.lower() for e in transient_errors):
        if retry_count < 3:
            return "retry"

    # Fatal errors end the conversation
    return "end"
