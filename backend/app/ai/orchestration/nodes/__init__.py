"""
LangGraph Node Implementations
==============================

WHAT IT IS:
-----------
Individual node functions that process conversation state.
Each node performs a specific task in the conversation pipeline.

NODES:
------
1. initialize_node: Set up conversation context
2. process_input_node: Handle user input (STT if audio)
3. generate_response_node: Generate AI response (LLM)
4. assess_speech_node: Assess user's speech quality
5. synthesize_audio_node: Convert response to speech (TTS)
6. send_response_node: Package response for delivery
7. finalize_node: Generate session summary
"""

from app.ai.orchestration.nodes.initialize import initialize_node
from app.ai.orchestration.nodes.process_input import process_input_node
from app.ai.orchestration.nodes.generate_response import generate_response_node
from app.ai.orchestration.nodes.assess_speech import assess_speech_node
from app.ai.orchestration.nodes.synthesize_audio import synthesize_audio_node
from app.ai.orchestration.nodes.send_response import send_response_node
from app.ai.orchestration.nodes.finalize import finalize_node

__all__ = [
    "initialize_node",
    "process_input_node",
    "generate_response_node",
    "assess_speech_node",
    "synthesize_audio_node",
    "send_response_node",
    "finalize_node",
]
