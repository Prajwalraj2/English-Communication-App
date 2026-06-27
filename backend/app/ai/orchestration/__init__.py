"""
LangGraph Conversation Orchestration
====================================

WHAT IT IS:
-----------
LangGraph-based state machine for managing AI conversation flow.
Orchestrates STT, LLM, TTS, and assessment in a structured pipeline.

WHY LANGGRAPH:
--------------
1. State Management: Full conversation state tracking
2. Parallel Processing: Response + Assessment run simultaneously
3. Streaming: Native support for real-time token streaming
4. Recovery: Checkpoint-based recovery from failures
5. Flexibility: Easy to modify conversation flow

ARCHITECTURE:
-------------
User Audio → [STT] → [Context] → [LLM] → [TTS] → AI Audio
                         ↓          ↓
                   [Assessment] ──→ [Feedback]
"""

from app.ai.orchestration.states import (
    ConversationState,
    UserContext,
    ScenarioContext,
    AssessmentResult,
    create_initial_state,
)
from app.ai.orchestration.graph import ConversationGraph

__all__ = [
    "ConversationState",
    "UserContext",
    "ScenarioContext",
    "AssessmentResult",
    "create_initial_state",
    "ConversationGraph",
]
