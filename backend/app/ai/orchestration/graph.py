"""
LangGraph Conversation Graph
============================

WHAT IT IS:
-----------
Main conversation graph definition using LangGraph.
Orchestrates all nodes into a coherent conversation flow.

WHY LANGGRAPH:
--------------
1. State Management: Automatic state persistence
2. Parallel Execution: Response + Assessment run together
3. Streaming: Native streaming support
4. Recovery: Checkpoint-based error recovery

GRAPH FLOW:
-----------
[START] → [Initialize] → [Process Input] → [Generate Response] → [Synthesize Audio] → [Send Response] → [Loop or End]
                                    ↓                                      ↑
                            [Assess Speech] ─────────────────────────────────┘
"""

import structlog
from typing import Any

from langgraph.graph import StateGraph, END

from app.ai.orchestration.states import (
    ConversationState,
    ConversationStatus,
    UserContext,
    ScenarioContext,
    ConversationType,
    create_initial_state,
)
from app.ai.orchestration.nodes import (
    initialize_node,
    process_input_node,
    generate_response_node,
    assess_speech_node,
    synthesize_audio_node,
    send_response_node,
    finalize_node,
)
from app.ai.orchestration.edges import should_continue

logger = structlog.get_logger()


class ConversationGraph:
    """
    LangGraph-based conversation orchestrator.
    
    Manages the conversation flow from initialization
    through response generation and finalization.
    
    This is a simplified graph that processes one turn at a time
    (suitable for HTTP API). For WebSocket streaming, a more
    complex graph with parallel execution would be used.
    """

    def __init__(self):
        """Initialize the conversation graph."""
        self.graph = self._build_graph()
        self.compiled = self.graph.compile()
        logger.info("ConversationGraph initialized")

    def _build_graph(self) -> StateGraph:
        """
        Build the conversation state graph.
        
        Creates nodes and edges for the conversation flow.
        """
        # Create graph with state type
        graph = StateGraph(ConversationState)

        # ========================================
        # Add Nodes
        # ========================================

        # Initialization
        graph.add_node("initialize", initialize_node)

        # Main conversation flow
        graph.add_node("process_input", process_input_node)
        graph.add_node("generate_response", generate_response_node)
        graph.add_node("assess_speech", assess_speech_node)
        graph.add_node("synthesize_audio", synthesize_audio_node)
        graph.add_node("send_response", send_response_node)

        # Finalization
        graph.add_node("finalize", finalize_node)

        # ========================================
        # Add Edges
        # ========================================

        # Entry point is initialization
        graph.set_entry_point("initialize")

        # After initialization, go to process_input
        # (In a full implementation, this would check if initial message needed)
        graph.add_edge("initialize", "process_input")

        # Process input leads to generate response
        graph.add_edge("process_input", "generate_response")

        # Generate response leads to assess speech (could be parallel in full impl)
        graph.add_edge("generate_response", "assess_speech")

        # Assess speech leads to synthesize audio
        graph.add_edge("assess_speech", "synthesize_audio")

        # Synthesize audio leads to send response
        graph.add_edge("synthesize_audio", "send_response")

        # After send response, check if should continue
        graph.add_conditional_edges(
            "send_response",
            should_continue,
            {
                "continue": END,  # End this turn, ready for next input
                "end": "finalize",
            }
        )

        # Finalize leads to END
        graph.add_edge("finalize", END)

        return graph

    async def start_conversation(
        self,
        session_id: str,
        conversation_id: str,
        user_id: str,
        display_name: str,
        conversation_type: ConversationType = ConversationType.FREE_TALK,
        user_level: str = "A2",
        native_language: str = "hi",
        correction_style: str = "balanced",
        voice_speed: float = 1.0,
        voice_gender: str = "female",
        scenario_context: ScenarioContext | None = None,
    ) -> dict:
        """
        Start a new conversation session.
        
        Initializes the conversation state and runs the initialize node.
        Returns the initial state for the conversation.
        """
        from app.ai.orchestration.states import UserLevel

        # Create user context
        user_context = UserContext(
            user_id=user_id,
            display_name=display_name,
            native_language=native_language,
            current_level=UserLevel(user_level) if user_level else UserLevel.A2,
            correction_style=correction_style,
            voice_speed=voice_speed,
            voice_gender=voice_gender,
        )

        # Create initial state
        state = create_initial_state(
            session_id=session_id,
            conversation_id=conversation_id,
            user_context=user_context,
            conversation_type=conversation_type,
            scenario_context=scenario_context,
        )

        logger.info(
            "Starting conversation",
            session_id=session_id,
            conversation_type=conversation_type,
            user_level=user_level,
        )

        # Run just the initialize node
        result = await initialize_node(state)

        # Merge result into state
        state.update(result)

        return dict(state)

    async def process_turn(
        self,
        state: ConversationState,
        user_input: str | None = None,
        audio_data: bytes | None = None,
    ) -> dict[str, Any]:
        """
        Process a single conversation turn.
        
        Takes user input (text or audio), generates AI response,
        and returns the response package with feedback.
        
        Args:
            state: Current conversation state
            user_input: User's text input (if text-based)
            audio_data: User's audio input (if voice-based)
            
        Returns:
            Dictionary with:
            - response_text: AI's text response
            - response_audio: AI's audio response (bytes or None)
            - feedback: Assessment feedback dictionary
            - state: Updated conversation state
        """
        # Update state with new input
        state["current_user_input"] = user_input
        state["current_audio_data"] = audio_data
        state["status"] = ConversationStatus.PROCESSING

        logger.info(
            "Processing conversation turn",
            session_id=state["session_id"],
            has_text=user_input is not None,
            has_audio=audio_data is not None,
        )

        try:
            # Run the graph
            final_state = await self.compiled.ainvoke(state)

            # Extract response package (defined in ConversationState)
            response_package = final_state.get("response_package", {})

            return {
                "response_text": response_package.get("text", ""),
                "response_audio": response_package.get("audio"),
                "feedback": response_package.get("feedback"),
                "turn_count": final_state.get("turn_count", 0),
                "state": dict(final_state),
            }

        except Exception as e:
            logger.error(
                "Turn processing failed",
                session_id=state["session_id"],
                error=str(e),
            )
            raise

    async def end_conversation(
        self,
        state: ConversationState,
    ) -> dict[str, Any]:
        """
        End a conversation and get final summary.
        
        Runs the finalize node to generate session summary.
        
        Args:
            state: Current conversation state
            
        Returns:
            Dictionary with session summary including scores
        """
        logger.info(
            "Ending conversation",
            session_id=state["session_id"],
            turn_count=state.get("turn_count", 0),
        )

        # Run finalize node
        result = await finalize_node(state)

        # Extract summary
        summary = result.get("_session_summary", {})

        return {
            "summary": summary,
            "final_status": result.get("status", ConversationStatus.COMPLETED),
        }


# Singleton instance
_graph_instance: ConversationGraph | None = None


def get_conversation_graph() -> ConversationGraph:
    """Get singleton conversation graph instance."""
    global _graph_instance
    if _graph_instance is None:
        _graph_instance = ConversationGraph()
    return _graph_instance
