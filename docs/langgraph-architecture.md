# LangGraph Architecture - Deep Dive

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026
> **LangGraph Version**: 0.1.x

---

## Table of Contents

1. [LangGraph Fundamentals](#1-langgraph-fundamentals)
2. [Conversation State Design](#2-conversation-state-design)
3. [Graph Architecture](#3-graph-architecture)
4. [Node Implementations](#4-node-implementations)
5. [Edge Conditions & Routing](#5-edge-conditions--routing)
6. [Memory & Persistence](#6-memory--persistence)
7. [Streaming Integration](#7-streaming-integration)
8. [Error Handling & Recovery](#8-error-handling--recovery)
9. [Production Patterns](#9-production-patterns)
10. [Complete Implementation](#10-complete-implementation)

---

## 1. LangGraph Fundamentals

### 1.1 Core Concepts

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           LANGGRAPH CORE CONCEPTS                                │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────┐
│       STATE         │  The data that flows through the graph
│                     │  - Typed (TypedDict or Pydantic)
│  - messages         │  - Immutable per step
│  - user_context     │  - Passed to every node
│  - current_scenario │  - Updated by nodes
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│       NODES         │  Functions that process/transform state
│                     │  - Receive current state
│  - process_input    │  - Return state updates
│  - generate_resp    │  - Can be sync or async
│  - assess_speech    │  - Can call external APIs
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│       EDGES         │  Define flow between nodes
│                     │  - Normal edges (A → B)
│  - conditional      │  - Conditional edges (A → B or C)
│  - parallel         │  - Parallel edges (A → B and C)
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│    CHECKPOINTER     │  Persistence layer
│                     │  - Save state after each step
│  - Redis            │  - Enable resume/recovery
│  - PostgreSQL       │  - Support time-travel debugging
└─────────────────────┘
```

### 1.2 Why LangGraph for Conversations

```
Traditional Chatbot:
  User → LLM → Response → User → LLM → Response...
  (Stateless, no control, no parallel processing)

LangGraph Conversation:
  User Speech → [STT] → [Context Builder] → [LLM] → [TTS] → Response
                              ↓                ↓
                        [Assessment] ←─────────┘
                              ↓
                        [Feedback] → User
  (Stateful, explicit flow, parallel processing)
```

### 1.3 LangGraph vs Other Approaches

| Approach | State | Parallel | Recovery | Streaming | Best For |
|----------|-------|----------|----------|-----------|----------|
| Simple Chain | ❌ | ❌ | ❌ | Partial | Q&A bots |
| ReAct Agent | Limited | ❌ | ❌ | Partial | Tool use |
| **LangGraph** | ✅ Full | ✅ Native | ✅ Native | ✅ Full | **Production apps** |

---

## 2. Conversation State Design

### 2.1 State Structure

```python
# app/ai/orchestration/states.py

from typing import TypedDict, Annotated, Optional, Literal
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langgraph.graph import add_messages
from langchain_core.messages import BaseMessage

# Enums for type safety
class ConversationType(str, Enum):
    FREE_TALK = "free_talk"
    SCENARIO = "scenario"
    IMPROMPTU = "impromptu"
    READ_ALOUD = "read_aloud"
    DAILY_CHALLENGE = "daily_challenge"

class ConversationStatus(str, Enum):
    ACTIVE = "active"
    WAITING_USER = "waiting_user"
    WAITING_AI = "waiting_ai"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"

class UserLevel(str, Enum):
    A1 = "A1"  # Beginner
    A2 = "A2"  # Elementary
    B1 = "B1"  # Intermediate
    B2 = "B2"  # Upper Intermediate
    C1 = "C1"  # Advanced
    C2 = "C2"  # Proficient


# Sub-state objects
@dataclass
class UserContext:
    """User-specific context for personalization"""
    user_id: str
    display_name: str
    native_language: str = "hi"  # Hindi default
    current_level: UserLevel = UserLevel.A2
    target_level: UserLevel = UserLevel.B1
    daily_goal_minutes: int = 10
    voice_speed: float = 1.0
    voice_gender: str = "female"
    correction_style: str = "balanced"  # immediate, balanced, end_only

    # Session stats
    session_messages: int = 0
    session_words_spoken: int = 0
    session_start_time: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ScenarioContext:
    """Context for scenario-based conversations"""
    scenario_id: str
    scenario_name: str
    system_prompt: str
    initial_message: str
    difficulty: str
    vocabulary: list[dict] = field(default_factory=list)
    sample_prompts: list[str] = field(default_factory=list)
    context_variables: dict = field(default_factory=dict)


@dataclass
class AssessmentResult:
    """Result from speech assessment"""
    message_id: str

    # Pronunciation
    pronunciation_score: int = 0
    pronunciation_issues: list[dict] = field(default_factory=list)
    # Example: [{"word": "thought", "expected": "θɔːt", "actual": "tɔːt", "type": "th_sound"}]

    # Grammar
    grammar_score: int = 0
    grammar_errors: list[dict] = field(default_factory=list)
    # Example: [{"original": "I goes", "corrected": "I go", "rule": "subject_verb_agreement"}]

    # Vocabulary
    vocabulary_score: int = 0
    vocabulary_level: str = "A2"
    advanced_words_used: list[str] = field(default_factory=list)
    suggested_upgrades: list[dict] = field(default_factory=list)

    # Fluency
    fluency_score: int = 0
    words_per_minute: int = 0
    filler_words: dict = field(default_factory=dict)  # {"um": 3, "uh": 2}
    pause_count: int = 0


@dataclass
class PendingFeedback:
    """Feedback waiting to be sent to user"""
    message_id: str
    assessment: AssessmentResult
    text_feedback: str = ""
    suggestions: list[str] = field(default_factory=list)
    ready: bool = False


# Main Conversation State
class ConversationState(TypedDict):
    """
    Main state object that flows through the LangGraph.
    This is the single source of truth for the conversation.
    """

    # Session identification
    session_id: str
    conversation_id: str

    # Conversation type and status
    conversation_type: ConversationType
    status: ConversationStatus

    # Message history (uses LangGraph's add_messages reducer)
    messages: Annotated[list[BaseMessage], add_messages]

    # Current turn data
    current_user_input: Optional[str]  # Transcribed text
    current_audio_url: Optional[str]   # Audio file URL
    current_response: Optional[str]    # AI response text
    current_response_audio: Optional[bytes]  # AI response audio

    # Context
    user_context: UserContext
    scenario_context: Optional[ScenarioContext]

    # Assessment pipeline
    pending_assessments: list[str]  # Message IDs waiting for assessment
    assessment_results: list[AssessmentResult]
    pending_feedback: list[PendingFeedback]

    # Conversation metrics
    turn_count: int
    total_words_user: int
    total_words_ai: int

    # Error handling
    error: Optional[str]
    retry_count: int

    # Metadata
    created_at: str
    updated_at: str


# State update helpers
def create_initial_state(
    session_id: str,
    conversation_id: str,
    user_context: UserContext,
    conversation_type: ConversationType = ConversationType.FREE_TALK,
    scenario_context: Optional[ScenarioContext] = None,
) -> ConversationState:
    """Create initial conversation state"""
    return ConversationState(
        session_id=session_id,
        conversation_id=conversation_id,
        conversation_type=conversation_type,
        status=ConversationStatus.ACTIVE,
        messages=[],
        current_user_input=None,
        current_audio_url=None,
        current_response=None,
        current_response_audio=None,
        user_context=user_context,
        scenario_context=scenario_context,
        pending_assessments=[],
        assessment_results=[],
        pending_feedback=[],
        turn_count=0,
        total_words_user=0,
        total_words_ai=0,
        error=None,
        retry_count=0,
        created_at=datetime.utcnow().isoformat(),
        updated_at=datetime.utcnow().isoformat(),
    )
```

### 2.2 State Flow Visualization

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           STATE FLOW THROUGH GRAPH                               │
└─────────────────────────────────────────────────────────────────────────────────┘

Initial State                    After User Input                After AI Response
─────────────────               ─────────────────               ─────────────────
session_id: "abc"               session_id: "abc"               session_id: "abc"
messages: []                    messages: [                     messages: [
                                  HumanMessage("...")             HumanMessage("...")
current_user_input: None        ]                                 AIMessage("...")
current_response: None          current_user_input: "Hello"     ]
                                current_response: None          current_user_input: None
turn_count: 0                   turn_count: 0                   current_response: "Hi!"
status: ACTIVE                  status: WAITING_AI              turn_count: 1
                                                                status: WAITING_USER
pending_assessments: []         pending_assessments: ["msg1"]   pending_assessments: []
assessment_results: []          assessment_results: []          assessment_results: [
                                                                  AssessmentResult(...)
                                                                ]
```

---

## 3. Graph Architecture

### 3.1 Main Conversation Graph

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        CONVERSATION GRAPH ARCHITECTURE                           │
└─────────────────────────────────────────────────────────────────────────────────┘

                                    ┌─────────────┐
                                    │   START     │
                                    └──────┬──────┘
                                           │
                                           ▼
                                    ┌─────────────┐
                                    │ initialize  │ ← Set up context, scenario
                                    └──────┬──────┘
                                           │
                                           ▼
                              ┌────────────────────────┐
                              │  should_send_initial?  │
                              └───────────┬────────────┘
                                          │
                         ┌────────────────┼────────────────┐
                         │ (scenario)     │ (free_talk)    │
                         ▼                ▼                │
                  ┌─────────────┐  ┌─────────────┐        │
                  │ send_initial│  │   (skip)    │        │
                  │  _message   │  └─────────────┘        │
                  └──────┬──────┘                         │
                         │                                │
                         └────────────────┬───────────────┘
                                          │
                                          ▼
                    ┌──────────────────────────────────────────┐
                    │            MAIN CONVERSATION LOOP         │
                    │  ┌────────────────────────────────────┐  │
                    │  │                                    │  │
                    │  │         ┌─────────────┐            │  │
                    │  │         │ wait_input  │◄───────────┼──┼───┐
                    │  │         └──────┬──────┘            │  │   │
                    │  │                │                   │  │   │
                    │  │                ▼                   │  │   │
                    │  │         ┌─────────────┐            │  │   │
                    │  │         │process_input│            │  │   │
                    │  │         │   (STT)     │            │  │   │
                    │  │         └──────┬──────┘            │  │   │
                    │  │                │                   │  │   │
                    │  │     ┌──────────┴──────────┐        │  │   │
                    │  │     │ (parallel)          │        │  │   │
                    │  │     ▼                     ▼        │  │   │
                    │  │ ┌─────────────┐   ┌─────────────┐  │  │   │
                    │  │ │  generate   │   │   assess    │  │  │   │
                    │  │ │  response   │   │   speech    │  │  │   │
                    │  │ │   (LLM)     │   │             │  │  │   │
                    │  │ └──────┬──────┘   └──────┬──────┘  │  │   │
                    │  │        │                 │         │  │   │
                    │  │        │     ┌───────────┘         │  │   │
                    │  │        ▼     ▼                     │  │   │
                    │  │     ┌─────────────┐                │  │   │
                    │  │     │   merge     │                │  │   │
                    │  │     │  results    │                │  │   │
                    │  │     └──────┬──────┘                │  │   │
                    │  │            │                       │  │   │
                    │  │            ▼                       │  │   │
                    │  │     ┌─────────────┐                │  │   │
                    │  │     │ synthesize  │                │  │   │
                    │  │     │   (TTS)     │                │  │   │
                    │  │     └──────┬──────┘                │  │   │
                    │  │            │                       │  │   │
                    │  │            ▼                       │  │   │
                    │  │     ┌─────────────┐                │  │   │
                    │  │     │send_response│                │  │   │
                    │  │     │ + feedback  │                │  │   │
                    │  │     └──────┬──────┘                │  │   │
                    │  │            │                       │  │   │
                    │  │            ▼                       │  │   │
                    │  │  ┌─────────────────────┐           │  │   │
                    │  │  │ should_continue?    │           │  │   │
                    │  │  └──────────┬──────────┘           │  │   │
                    │  │             │                      │  │   │
                    │  │      ┌──────┴──────┐               │  │   │
                    │  │      │             │               │  │   │
                    │  │  (continue)    (end)               │  │   │
                    │  │      │             │               │  │   │
                    │  │      └──────┬──────┘               │  │   │
                    │  │             │                      │  │   │
                    │  └─────────────┼──────────────────────┘  │   │
                    │                │                         │   │
                    └────────────────┼─────────────────────────┘   │
                                     │                             │
                                     └─────────────────────────────┘
                                                   │
                                                   ▼
                                            ┌─────────────┐
                                            │  finalize   │
                                            │  (summary)  │
                                            └──────┬──────┘
                                                   │
                                                   ▼
                                            ┌─────────────┐
                                            │     END     │
                                            └─────────────┘
```

### 3.2 Graph Definition

```python
# app/ai/orchestration/conversation_graph.py

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
from app.ai.orchestration.states import ConversationState, ConversationStatus
from app.ai.orchestration.nodes import (
    initialize_node,
    send_initial_message_node,
    process_input_node,
    generate_response_node,
    assess_speech_node,
    merge_results_node,
    synthesize_audio_node,
    send_response_node,
    finalize_node,
)
from app.ai.orchestration.edges import (
    should_send_initial,
    should_continue,
    route_after_input,
)


def create_conversation_graph() -> StateGraph:
    """
    Create the main conversation graph.
    This is the core orchestration logic for all conversations.
    """

    # Create the graph with our state type
    graph = StateGraph(ConversationState)

    # ============================================================
    # ADD NODES
    # ============================================================

    # Initialization
    graph.add_node("initialize", initialize_node)
    graph.add_node("send_initial_message", send_initial_message_node)

    # Main conversation loop
    graph.add_node("process_input", process_input_node)
    graph.add_node("generate_response", generate_response_node)
    graph.add_node("assess_speech", assess_speech_node)
    graph.add_node("merge_results", merge_results_node)
    graph.add_node("synthesize_audio", synthesize_audio_node)
    graph.add_node("send_response", send_response_node)

    # Finalization
    graph.add_node("finalize", finalize_node)

    # ============================================================
    # ADD EDGES
    # ============================================================

    # Entry point
    graph.set_entry_point("initialize")

    # After initialization, conditionally send initial message
    graph.add_conditional_edges(
        "initialize",
        should_send_initial,
        {
            "send_initial": "send_initial_message",
            "wait_input": "process_input",
        }
    )

    # After initial message, wait for input
    graph.add_edge("send_initial_message", "process_input")

    # After processing input, run response generation AND assessment in parallel
    # Using "fan-out" pattern
    graph.add_edge("process_input", "generate_response")
    graph.add_edge("process_input", "assess_speech")

    # Both parallel branches merge into merge_results
    graph.add_edge("generate_response", "merge_results")
    graph.add_edge("assess_speech", "merge_results")

    # After merging, synthesize audio
    graph.add_edge("merge_results", "synthesize_audio")

    # After synthesis, send response
    graph.add_edge("synthesize_audio", "send_response")

    # After sending response, decide whether to continue
    graph.add_conditional_edges(
        "send_response",
        should_continue,
        {
            "continue": "process_input",  # Loop back for next turn
            "end": "finalize",            # End conversation
        }
    )

    # Finalization leads to END
    graph.add_edge("finalize", END)

    return graph


def compile_graph(checkpointer=None):
    """Compile the graph with optional checkpointer for persistence"""
    graph = create_conversation_graph()

    if checkpointer:
        return graph.compile(checkpointer=checkpointer)

    return graph.compile()


# For streaming conversations with persistence
def create_production_graph(db_connection_string: str):
    """Create graph with PostgreSQL checkpointer for production"""
    checkpointer = PostgresSaver.from_conn_string(db_connection_string)
    return compile_graph(checkpointer=checkpointer)
```

### 3.3 Parallel Execution Pattern

```python
# The parallel pattern for response + assessment

"""
When user speaks:
1. We need to generate AI response (for conversation flow)
2. We need to assess their speech (for feedback)

These are INDEPENDENT and can run in PARALLEL.

LangGraph handles this automatically when you add edges like:
  process_input → generate_response
  process_input → assess_speech
  generate_response → merge_results
  assess_speech → merge_results

The graph executes both branches simultaneously and waits
for both to complete before moving to merge_results.
"""

# Visual representation:
#
#                    process_input
#                         │
#              ┌──────────┴──────────┐
#              │                     │
#              ▼                     ▼
#      generate_response       assess_speech
#       (~300-500ms)           (~400-600ms)
#              │                     │
#              └──────────┬──────────┘
#                         │
#                         ▼
#                   merge_results
#
# Total time: max(300-500, 400-600) ≈ 500-600ms
# NOT: 300-500 + 400-600 = 700-1100ms
```

---

## 4. Node Implementations

### 4.1 Initialize Node

```python
# app/ai/orchestration/nodes/initialize.py

from datetime import datetime
from langchain_core.messages import SystemMessage
from app.ai.orchestration.states import (
    ConversationState,
    ConversationStatus,
    ConversationType,
)
from app.ai.orchestration.prompts import get_system_prompt


async def initialize_node(state: ConversationState) -> dict:
    """
    Initialize the conversation with appropriate context.
    Sets up system prompt based on conversation type.
    """

    user_ctx = state["user_context"]
    scenario_ctx = state.get("scenario_context")
    conv_type = state["conversation_type"]

    # Build system prompt based on conversation type
    if conv_type == ConversationType.SCENARIO and scenario_ctx:
        system_prompt = scenario_ctx.system_prompt
    else:
        system_prompt = get_system_prompt(
            conversation_type=conv_type,
            user_level=user_ctx.current_level,
            native_language=user_ctx.native_language,
            correction_style=user_ctx.correction_style,
        )

    # Create system message
    system_message = SystemMessage(content=system_prompt)

    return {
        "messages": [system_message],
        "status": ConversationStatus.ACTIVE,
        "updated_at": datetime.utcnow().isoformat(),
    }
```

### 4.2 Process Input Node (STT Integration)

```python
# app/ai/orchestration/nodes/process_input.py

from datetime import datetime
from uuid import uuid4
from langchain_core.messages import HumanMessage
from app.ai.orchestration.states import ConversationState, ConversationStatus
from app.ai.factory import AIServiceFactory


async def process_input_node(state: ConversationState) -> dict:
    """
    Process user audio input through STT.
    This node receives raw audio and transcribes it.
    """

    # Get current input (audio URL or raw audio)
    audio_url = state.get("current_audio_url")

    if not audio_url:
        # No audio to process, might be text input
        user_input = state.get("current_user_input")
        if not user_input:
            return {"error": "No input provided"}
    else:
        # Transcribe audio using STT provider
        stt_provider = AIServiceFactory.get_stt_provider()

        try:
            transcription = await stt_provider.transcribe_file(
                audio_url=audio_url,
                language="en",
            )
            user_input = transcription.text
        except Exception as e:
            return {
                "error": f"STT failed: {str(e)}",
                "status": ConversationStatus.ERROR,
            }

    # Create message ID for tracking
    message_id = str(uuid4())

    # Count words
    word_count = len(user_input.split())

    # Create human message
    human_message = HumanMessage(
        content=user_input,
        id=message_id,
        additional_kwargs={
            "audio_url": audio_url,
            "word_count": word_count,
        }
    )

    # Update session stats
    user_ctx = state["user_context"]
    user_ctx.session_messages += 1
    user_ctx.session_words_spoken += word_count

    return {
        "messages": [human_message],
        "current_user_input": user_input,
        "pending_assessments": [message_id],  # Queue for assessment
        "total_words_user": state["total_words_user"] + word_count,
        "turn_count": state["turn_count"] + 1,
        "status": ConversationStatus.PROCESSING,
        "user_context": user_ctx,
        "updated_at": datetime.utcnow().isoformat(),
    }
```

### 4.3 Generate Response Node (LLM Integration)

```python
# app/ai/orchestration/nodes/generate_response.py

from datetime import datetime
from langchain_core.messages import AIMessage
from app.ai.orchestration.states import ConversationState
from app.ai.factory import AIServiceFactory
from app.ai.orchestration.prompts import build_conversation_prompt


async def generate_response_node(state: ConversationState) -> dict:
    """
    Generate AI response using LLM.
    This considers user level, conversation context, and scenario.
    """

    llm_provider = AIServiceFactory.get_llm_provider()

    # Build messages for LLM
    messages = state["messages"]
    user_ctx = state["user_context"]
    scenario_ctx = state.get("scenario_context")

    # Add context to the last message if needed
    context_note = build_context_note(user_ctx, scenario_ctx)

    try:
        # Generate response (non-streaming for node result)
        response = await llm_provider.generate(
            messages=messages,
            temperature=0.7,
            max_tokens=get_max_tokens_for_level(user_ctx.current_level),
        )

        response_text = response.content
        word_count = len(response_text.split())

        # Create AI message
        ai_message = AIMessage(
            content=response_text,
            additional_kwargs={
                "word_count": word_count,
            }
        )

        return {
            "messages": [ai_message],
            "current_response": response_text,
            "total_words_ai": state["total_words_ai"] + word_count,
            "updated_at": datetime.utcnow().isoformat(),
        }

    except Exception as e:
        return {
            "error": f"LLM failed: {str(e)}",
            "retry_count": state["retry_count"] + 1,
        }


def get_max_tokens_for_level(level: str) -> int:
    """Adjust response length based on user level"""
    level_tokens = {
        "A1": 50,   # Very short, simple
        "A2": 75,   # Short
        "B1": 100,  # Medium
        "B2": 150,  # Longer
        "C1": 200,  # Full responses
        "C2": 250,  # Complex responses
    }
    return level_tokens.get(level, 100)


def build_context_note(user_ctx, scenario_ctx) -> str:
    """Build context note for LLM"""
    notes = []

    notes.append(f"User level: {user_ctx.current_level}")
    notes.append(f"Native language: {user_ctx.native_language}")

    if scenario_ctx:
        notes.append(f"Scenario: {scenario_ctx.scenario_name}")

    return " | ".join(notes)
```

### 4.4 Assess Speech Node (Parallel Assessment)

```python
# app/ai/orchestration/nodes/assess_speech.py

import asyncio
from datetime import datetime
from app.ai.orchestration.states import ConversationState, AssessmentResult
from app.ai.factory import AIServiceFactory


async def assess_speech_node(state: ConversationState) -> dict:
    """
    Assess user's speech for pronunciation, grammar, vocabulary, and fluency.
    Runs multiple assessments in parallel for speed.
    """

    pending = state.get("pending_assessments", [])
    if not pending:
        return {}  # Nothing to assess

    message_id = pending[-1]  # Assess most recent
    user_input = state.get("current_user_input", "")
    audio_url = state.get("current_audio_url")

    if not user_input:
        return {}

    # Get assessment providers
    pronunciation_assessor = AIServiceFactory.get_pronunciation_assessor()
    grammar_checker = AIServiceFactory.get_grammar_checker()
    vocabulary_analyzer = AIServiceFactory.get_vocabulary_analyzer()
    fluency_analyzer = AIServiceFactory.get_fluency_analyzer()

    # Run all assessments in parallel
    try:
        results = await asyncio.gather(
            pronunciation_assessor.assess(audio_url, user_input) if audio_url else asyncio.sleep(0),
            grammar_checker.check(user_input),
            vocabulary_analyzer.analyze(user_input, state["user_context"].current_level),
            fluency_analyzer.analyze(audio_url) if audio_url else asyncio.sleep(0),
            return_exceptions=True,
        )

        pronunciation_result, grammar_result, vocabulary_result, fluency_result = results

        # Build assessment result
        assessment = AssessmentResult(
            message_id=message_id,

            # Pronunciation
            pronunciation_score=getattr(pronunciation_result, 'score', 0) if pronunciation_result else 0,
            pronunciation_issues=getattr(pronunciation_result, 'issues', []) if pronunciation_result else [],

            # Grammar
            grammar_score=getattr(grammar_result, 'score', 0) if grammar_result else 0,
            grammar_errors=getattr(grammar_result, 'errors', []) if grammar_result else [],

            # Vocabulary
            vocabulary_score=getattr(vocabulary_result, 'score', 0) if vocabulary_result else 0,
            vocabulary_level=getattr(vocabulary_result, 'level', 'A2') if vocabulary_result else 'A2',
            advanced_words_used=getattr(vocabulary_result, 'advanced_words', []) if vocabulary_result else [],
            suggested_upgrades=getattr(vocabulary_result, 'suggestions', []) if vocabulary_result else [],

            # Fluency
            fluency_score=getattr(fluency_result, 'score', 0) if fluency_result else 0,
            words_per_minute=getattr(fluency_result, 'wpm', 0) if fluency_result else 0,
            filler_words=getattr(fluency_result, 'fillers', {}) if fluency_result else {},
            pause_count=getattr(fluency_result, 'pauses', 0) if fluency_result else 0,
        )

        # Remove from pending, add to results
        new_pending = [p for p in pending if p != message_id]

        return {
            "pending_assessments": new_pending,
            "assessment_results": state.get("assessment_results", []) + [assessment],
            "updated_at": datetime.utcnow().isoformat(),
        }

    except Exception as e:
        # Don't fail the conversation if assessment fails
        # Just log and continue
        print(f"Assessment failed: {e}")
        return {
            "pending_assessments": [],  # Clear to avoid retry loop
        }
```

### 4.5 Merge Results Node

```python
# app/ai/orchestration/nodes/merge_results.py

from datetime import datetime
from app.ai.orchestration.states import ConversationState, PendingFeedback


async def merge_results_node(state: ConversationState) -> dict:
    """
    Merge results from parallel branches (response + assessment).
    Prepare feedback for sending to user.
    """

    # Get latest assessment if available
    assessments = state.get("assessment_results", [])
    response = state.get("current_response", "")

    pending_feedback = []

    if assessments:
        latest_assessment = assessments[-1]

        # Generate text feedback based on assessment
        text_feedback = generate_text_feedback(latest_assessment)
        suggestions = generate_suggestions(latest_assessment)

        feedback = PendingFeedback(
            message_id=latest_assessment.message_id,
            assessment=latest_assessment,
            text_feedback=text_feedback,
            suggestions=suggestions,
            ready=True,
        )
        pending_feedback.append(feedback)

    return {
        "pending_feedback": pending_feedback,
        "updated_at": datetime.utcnow().isoformat(),
    }


def generate_text_feedback(assessment: "AssessmentResult") -> str:
    """Generate human-readable feedback text"""

    feedback_parts = []

    # Pronunciation feedback
    if assessment.pronunciation_issues:
        issues = assessment.pronunciation_issues[:2]  # Top 2 issues
        words = [i["word"] for i in issues]
        feedback_parts.append(f"Watch your pronunciation of: {', '.join(words)}")

    # Grammar feedback
    if assessment.grammar_errors:
        error = assessment.grammar_errors[0]
        feedback_parts.append(
            f"Grammar tip: '{error['original']}' → '{error['corrected']}'"
        )

    # Vocabulary encouragement
    if assessment.advanced_words_used:
        feedback_parts.append(
            f"Great use of: {', '.join(assessment.advanced_words_used[:2])}"
        )

    return " | ".join(feedback_parts) if feedback_parts else ""


def generate_suggestions(assessment: "AssessmentResult") -> list[str]:
    """Generate improvement suggestions"""

    suggestions = []

    # Based on lowest score
    scores = [
        ("pronunciation", assessment.pronunciation_score),
        ("grammar", assessment.grammar_score),
        ("vocabulary", assessment.vocabulary_score),
        ("fluency", assessment.fluency_score),
    ]

    lowest = min(scores, key=lambda x: x[1] if x[1] > 0 else 100)

    if lowest[0] == "pronunciation" and lowest[1] < 70:
        suggestions.append("Try speaking more slowly for clearer pronunciation")
    elif lowest[0] == "grammar" and lowest[1] < 70:
        suggestions.append("Review subject-verb agreement rules")
    elif lowest[0] == "fluency" and lowest[1] < 70:
        suggestions.append("Take a breath before long sentences")

    return suggestions
```

### 4.6 Synthesize Audio Node (TTS Integration)

```python
# app/ai/orchestration/nodes/synthesize_audio.py

from datetime import datetime
from app.ai.orchestration.states import ConversationState
from app.ai.factory import AIServiceFactory


async def synthesize_audio_node(state: ConversationState) -> dict:
    """
    Convert AI response text to speech using TTS.
    """

    response_text = state.get("current_response", "")

    if not response_text:
        return {}

    user_ctx = state["user_context"]

    # Get TTS provider
    tts_provider = AIServiceFactory.get_tts_provider()

    try:
        # Synthesize audio with user's preferred voice settings
        audio_bytes = await tts_provider.synthesize(
            text=response_text,
            voice=VoiceConfig(
                voice_id=get_voice_id(user_ctx.voice_gender),
                speed=user_ctx.voice_speed,
            )
        )

        return {
            "current_response_audio": audio_bytes,
            "updated_at": datetime.utcnow().isoformat(),
        }

    except Exception as e:
        # Log but don't fail - response can be text-only
        print(f"TTS failed: {e}")
        return {}


def get_voice_id(gender: str) -> str:
    """Get appropriate voice ID based on preference"""
    voices = {
        "female": "EXAVITQu4vr4xnSDxMaL",  # ElevenLabs Sarah
        "male": "VR6AewLTigWG4xSOukaG",    # ElevenLabs Arnold
    }
    return voices.get(gender, voices["female"])
```

### 4.7 Send Response Node

```python
# app/ai/orchestration/nodes/send_response.py

from datetime import datetime
from app.ai.orchestration.states import ConversationState, ConversationStatus


async def send_response_node(state: ConversationState) -> dict:
    """
    Prepare final response package for sending to client.
    This is where we package response + feedback for WebSocket delivery.
    """

    response_text = state.get("current_response", "")
    response_audio = state.get("current_response_audio")
    pending_feedback = state.get("pending_feedback", [])

    # Package for sending (actual sending happens in WebSocket handler)
    response_package = {
        "text": response_text,
        "audio": response_audio,
        "feedback": [
            {
                "pronunciation": fb.assessment.pronunciation_score,
                "grammar": fb.assessment.grammar_score,
                "vocabulary": fb.assessment.vocabulary_score,
                "fluency": fb.assessment.fluency_score,
                "text_feedback": fb.text_feedback,
                "suggestions": fb.suggestions,
            }
            for fb in pending_feedback if fb.ready
        ] if pending_feedback else None,
    }

    # Clear current turn data, ready for next input
    return {
        "current_user_input": None,
        "current_audio_url": None,
        "current_response": None,
        "current_response_audio": None,
        "pending_feedback": [],
        "status": ConversationStatus.WAITING_USER,
        "updated_at": datetime.utcnow().isoformat(),
        # This is picked up by the WebSocket handler
        "_response_package": response_package,
    }
```

### 4.8 Finalize Node (Session Summary)

```python
# app/ai/orchestration/nodes/finalize.py

from datetime import datetime
from app.ai.orchestration.states import ConversationState, ConversationStatus
from app.ai.factory import AIServiceFactory


async def finalize_node(state: ConversationState) -> dict:
    """
    Generate final session summary when conversation ends.
    Calculates overall scores and generates improvement recommendations.
    """

    assessments = state.get("assessment_results", [])
    user_ctx = state["user_context"]
    messages = state["messages"]

    # Calculate aggregate scores
    if assessments:
        avg_pronunciation = sum(a.pronunciation_score for a in assessments) / len(assessments)
        avg_grammar = sum(a.grammar_score for a in assessments) / len(assessments)
        avg_vocabulary = sum(a.vocabulary_score for a in assessments) / len(assessments)
        avg_fluency = sum(a.fluency_score for a in assessments) / len(assessments)
        overall_score = (avg_pronunciation + avg_grammar + avg_vocabulary + avg_fluency) / 4
    else:
        avg_pronunciation = avg_grammar = avg_vocabulary = avg_fluency = overall_score = 0

    # Calculate IELTS band estimate
    ielts_band = estimate_ielts_band(overall_score)

    # Generate personalized summary using LLM
    llm_provider = AIServiceFactory.get_llm_provider()

    summary_prompt = f"""
    Analyze this English conversation practice session and provide a brief summary:

    - User Level: {user_ctx.current_level}
    - Turn Count: {state["turn_count"]}
    - Words Spoken: {state["total_words_user"]}
    - Average Scores:
      - Pronunciation: {avg_pronunciation:.0f}%
      - Grammar: {avg_grammar:.0f}%
      - Vocabulary: {avg_vocabulary:.0f}%
      - Fluency: {avg_fluency:.0f}%

    Provide:
    1. Two strengths observed
    2. Two areas for improvement
    3. One specific practice recommendation

    Keep it encouraging and actionable. 3-4 sentences total.
    """

    try:
        summary_response = await llm_provider.generate(
            messages=[{"role": "user", "content": summary_prompt}],
            temperature=0.7,
            max_tokens=200,
        )
        summary_text = summary_response.content
    except:
        summary_text = "Great practice session! Keep up the good work."

    # Build final summary
    session_summary = {
        "overall_score": round(overall_score),
        "pronunciation_score": round(avg_pronunciation),
        "grammar_score": round(avg_grammar),
        "vocabulary_score": round(avg_vocabulary),
        "fluency_score": round(avg_fluency),
        "ielts_band_estimate": ielts_band,
        "turn_count": state["turn_count"],
        "words_spoken": state["total_words_user"],
        "duration_seconds": calculate_duration(state),
        "summary_text": summary_text,
        "strengths": identify_strengths(assessments),
        "areas_to_improve": identify_weaknesses(assessments),
    }

    return {
        "status": ConversationStatus.COMPLETED,
        "_session_summary": session_summary,
        "updated_at": datetime.utcnow().isoformat(),
    }


def estimate_ielts_band(score: float) -> float:
    """Map percentage score to IELTS band estimate"""
    if score >= 90: return 8.5
    if score >= 80: return 7.5
    if score >= 70: return 6.5
    if score >= 60: return 5.5
    if score >= 50: return 4.5
    return 4.0


def calculate_duration(state: ConversationState) -> int:
    """Calculate session duration in seconds"""
    start = datetime.fromisoformat(state["created_at"])
    end = datetime.utcnow()
    return int((end - start).total_seconds())


def identify_strengths(assessments: list) -> list[str]:
    """Identify user's strengths from assessments"""
    if not assessments:
        return ["Completed the practice session"]

    strengths = []
    avg_scores = {
        "Pronunciation": sum(a.pronunciation_score for a in assessments) / len(assessments),
        "Grammar": sum(a.grammar_score for a in assessments) / len(assessments),
        "Vocabulary": sum(a.vocabulary_score for a in assessments) / len(assessments),
        "Fluency": sum(a.fluency_score for a in assessments) / len(assessments),
    }

    # Top 2 skills
    sorted_scores = sorted(avg_scores.items(), key=lambda x: x[1], reverse=True)
    for skill, score in sorted_scores[:2]:
        if score >= 60:
            strengths.append(f"Good {skill.lower()}")

    return strengths or ["Engaged actively in conversation"]


def identify_weaknesses(assessments: list) -> list[str]:
    """Identify areas for improvement"""
    if not assessments:
        return ["Continue practicing regularly"]

    weaknesses = []
    avg_scores = {
        "Pronunciation": sum(a.pronunciation_score for a in assessments) / len(assessments),
        "Grammar": sum(a.grammar_score for a in assessments) / len(assessments),
        "Vocabulary": sum(a.vocabulary_score for a in assessments) / len(assessments),
        "Fluency": sum(a.fluency_score for a in assessments) / len(assessments),
    }

    # Bottom 2 skills
    sorted_scores = sorted(avg_scores.items(), key=lambda x: x[1])
    for skill, score in sorted_scores[:2]:
        if score < 80:
            weaknesses.append(f"Practice {skill.lower()}")

    return weaknesses or ["Keep challenging yourself with harder topics"]
```

---

## 5. Edge Conditions & Routing

```python
# app/ai/orchestration/edges.py

from app.ai.orchestration.states import (
    ConversationState,
    ConversationType,
    ConversationStatus,
)


def should_send_initial(state: ConversationState) -> str:
    """
    Decide whether to send an initial AI message.
    Scenarios have a predefined opening, free talk waits for user.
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
    """

    status = state["status"]

    # Explicit end
    if status == ConversationStatus.COMPLETED:
        return "end"

    # Error state
    if status == ConversationStatus.ERROR:
        if state.get("retry_count", 0) >= 3:
            return "end"  # Too many retries
        return "continue"  # Try again

    # Check for natural end conditions
    turn_count = state["turn_count"]
    messages = state["messages"]

    # Very long conversation (optional limit)
    if turn_count >= 50:
        return "end"

    # Check if AI said goodbye (simple heuristic)
    if messages:
        last_ai_message = None
        for msg in reversed(messages):
            if hasattr(msg, 'type') and msg.type == 'ai':
                last_ai_message = msg.content.lower()
                break

        if last_ai_message:
            goodbye_phrases = ["goodbye", "bye", "see you", "take care", "until next time"]
            if any(phrase in last_ai_message for phrase in goodbye_phrases):
                return "end"

    return "continue"


def route_after_error(state: ConversationState) -> str:
    """Route after an error occurs"""

    retry_count = state.get("retry_count", 0)
    error = state.get("error", "")

    # Transient errors can be retried
    transient_errors = ["timeout", "rate limit", "temporary"]
    if any(e in error.lower() for e in transient_errors):
        if retry_count < 3:
            return "retry"

    # Fatal errors end the conversation
    return "end"
```

---

## 6. Memory & Persistence

### 6.1 Checkpointing with PostgreSQL

```python
# app/ai/orchestration/persistence.py

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.memory import MemorySaver
from app.core.config import settings


def get_checkpointer():
    """
    Get appropriate checkpointer based on environment.
    Production uses PostgreSQL, development uses memory.
    """

    if settings.ENVIRONMENT == "production":
        return PostgresSaver.from_conn_string(
            settings.DATABASE_URL,
            pool_size=10,
        )
    else:
        # In-memory for development/testing
        return MemorySaver()


# Usage in graph compilation
checkpointer = get_checkpointer()
graph = create_conversation_graph()
compiled_graph = graph.compile(checkpointer=checkpointer)
```

### 6.2 Conversation Memory (LangChain Integration)

```python
# app/ai/orchestration/memory.py

from langchain.memory import ConversationBufferWindowMemory
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage


class ConversationMemory:
    """
    Manage conversation memory with window limits.
    Prevents context from growing too large.
    """

    def __init__(self, window_size: int = 20):
        self.window_size = window_size

    def trim_messages(self, messages: list) -> list:
        """
        Keep only the most recent messages within window.
        Always preserve system message.
        """

        if len(messages) <= self.window_size:
            return messages

        # Separate system message
        system_messages = [m for m in messages if isinstance(m, SystemMessage)]
        other_messages = [m for m in messages if not isinstance(m, SystemMessage)]

        # Keep system + last N messages
        trimmed = system_messages + other_messages[-(self.window_size - len(system_messages)):]

        return trimmed

    def summarize_if_needed(self, messages: list, llm) -> list:
        """
        Summarize older messages if context is too long.
        More sophisticated than simple trimming.
        """

        if len(messages) <= self.window_size * 2:
            return messages

        # Separate system message
        system_msg = next((m for m in messages if isinstance(m, SystemMessage)), None)
        other_messages = [m for m in messages if not isinstance(m, SystemMessage)]

        # Split into old and recent
        split_point = len(other_messages) - self.window_size
        old_messages = other_messages[:split_point]
        recent_messages = other_messages[split_point:]

        # Summarize old messages
        summary = self._summarize_messages(old_messages, llm)

        # Create summary message
        summary_msg = SystemMessage(
            content=f"[Previous conversation summary: {summary}]"
        )

        # Reconstruct
        result = []
        if system_msg:
            result.append(system_msg)
        result.append(summary_msg)
        result.extend(recent_messages)

        return result

    def _summarize_messages(self, messages: list, llm) -> str:
        """Generate summary of messages"""

        conversation_text = "\n".join([
            f"{'User' if isinstance(m, HumanMessage) else 'AI'}: {m.content}"
            for m in messages
        ])

        prompt = f"""
        Summarize this conversation briefly (2-3 sentences):

        {conversation_text}
        """

        response = llm.invoke(prompt)
        return response.content
```

---

## 7. Streaming Integration

### 7.1 Streaming Graph Execution

```python
# app/ai/orchestration/streaming.py

from typing import AsyncIterator
from langgraph.pregel import Pregel
from app.ai.orchestration.states import ConversationState


async def stream_conversation(
    graph: Pregel,
    initial_state: ConversationState,
    thread_id: str,
) -> AsyncIterator[dict]:
    """
    Stream conversation graph execution.
    Yields events as they happen for real-time updates.
    """

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    async for event in graph.astream_events(
        initial_state,
        config=config,
        version="v2",
    ):
        event_type = event["event"]

        if event_type == "on_chain_start":
            # Node started
            node_name = event.get("name", "")
            yield {
                "type": "node_start",
                "node": node_name,
            }

        elif event_type == "on_chain_end":
            # Node completed
            node_name = event.get("name", "")
            output = event.get("data", {}).get("output", {})

            yield {
                "type": "node_end",
                "node": node_name,
                "output": output,
            }

        elif event_type == "on_llm_stream":
            # LLM token streaming
            chunk = event.get("data", {}).get("chunk", {})
            content = getattr(chunk, "content", "")

            if content:
                yield {
                    "type": "llm_token",
                    "content": content,
                }

        elif event_type == "on_chain_error":
            # Error occurred
            error = event.get("data", {}).get("error", "Unknown error")
            yield {
                "type": "error",
                "error": str(error),
            }


async def stream_with_websocket(
    graph: Pregel,
    state: ConversationState,
    websocket,
    thread_id: str,
):
    """
    Stream graph execution directly to WebSocket.
    """

    async for event in stream_conversation(graph, state, thread_id):
        event_type = event["type"]

        if event_type == "llm_token":
            # Stream AI response tokens
            await websocket.send_json({
                "type": "response_stream",
                "content": event["content"],
            })

        elif event_type == "node_end":
            node = event["node"]

            if node == "process_input":
                # Transcription complete
                output = event["output"]
                await websocket.send_json({
                    "type": "transcript",
                    "text": output.get("current_user_input", ""),
                    "is_final": True,
                })

            elif node == "send_response":
                # Full response ready
                output = event["output"]
                package = output.get("_response_package", {})

                await websocket.send_json({
                    "type": "response",
                    "text": package.get("text", ""),
                    "audio": package.get("audio"),  # Base64
                    "feedback": package.get("feedback"),
                })

            elif node == "finalize":
                # Conversation ended
                output = event["output"]
                summary = output.get("_session_summary", {})

                await websocket.send_json({
                    "type": "summary",
                    "data": summary,
                })

        elif event_type == "error":
            await websocket.send_json({
                "type": "error",
                "message": event["error"],
            })
```

### 7.2 WebSocket Handler Integration

```python
# app/websocket/conversation_ws.py

from fastapi import WebSocket, WebSocketDisconnect
from app.ai.orchestration.conversation_graph import compile_graph
from app.ai.orchestration.states import create_initial_state, ConversationStatus
from app.ai.orchestration.streaming import stream_with_websocket
import json


class ConversationWebSocketHandler:
    """Handle WebSocket connections for real-time conversations"""

    def __init__(self):
        self.graph = compile_graph()
        self.active_connections: dict[str, WebSocket] = {}

    async def handle_connection(
        self,
        websocket: WebSocket,
        session_id: str,
        user_context: dict,
        scenario_context: dict | None = None,
    ):
        await websocket.accept()
        self.active_connections[session_id] = websocket

        try:
            # Create initial state
            state = create_initial_state(
                session_id=session_id,
                conversation_id=f"conv_{session_id}",
                user_context=user_context,
                scenario_context=scenario_context,
            )

            # Run initialization and send to client
            await self._run_initialization(websocket, state, session_id)

            # Main message loop
            while True:
                # Wait for user input
                message = await websocket.receive_json()

                if message["type"] == "audio":
                    # Process audio input
                    audio_data = message["data"]
                    await self._process_audio_input(
                        websocket, state, session_id, audio_data
                    )

                elif message["type"] == "text":
                    # Process text input
                    text = message["text"]
                    await self._process_text_input(
                        websocket, state, session_id, text
                    )

                elif message["type"] == "end":
                    # End conversation
                    await self._end_conversation(websocket, state, session_id)
                    break

                elif message["type"] == "ping":
                    await websocket.send_json({"type": "pong"})

        except WebSocketDisconnect:
            # Handle disconnect - save state for resume
            await self._save_state_for_resume(session_id, state)

        finally:
            self.active_connections.pop(session_id, None)

    async def _run_initialization(self, websocket, state, session_id):
        """Run graph initialization and stream results"""

        # Run until we reach wait_input state
        config = {"configurable": {"thread_id": session_id}}

        result = await self.graph.ainvoke(state, config)

        # Check if there's an initial message to send
        if result.get("current_response"):
            await websocket.send_json({
                "type": "response",
                "text": result["current_response"],
                "audio": result.get("current_response_audio"),
            })

        # Confirm connection
        await websocket.send_json({
            "type": "connected",
            "session_id": session_id,
        })

    async def _process_audio_input(self, websocket, state, session_id, audio_data):
        """Process audio input through the graph"""

        # Update state with new input
        state["current_audio_url"] = audio_data  # or save to S3 first
        state["status"] = ConversationStatus.PROCESSING

        # Stream through graph
        await stream_with_websocket(
            self.graph,
            state,
            websocket,
            session_id,
        )

    async def _end_conversation(self, websocket, state, session_id):
        """End conversation and get summary"""

        state["status"] = ConversationStatus.COMPLETED

        # Run finalization
        await stream_with_websocket(
            self.graph,
            state,
            websocket,
            session_id,
        )
```

---

## 8. Error Handling & Recovery

### 8.1 Error Handling in Nodes

```python
# app/ai/orchestration/error_handling.py

from functools import wraps
from typing import Callable
import asyncio
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)


def node_error_handler(node_name: str):
    """Decorator for handling errors in nodes"""

    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(state, *args, **kwargs):
            try:
                return await func(state, *args, **kwargs)
            except asyncio.TimeoutError:
                return {
                    "error": f"{node_name}: Timeout",
                    "retry_count": state.get("retry_count", 0) + 1,
                }
            except ConnectionError as e:
                return {
                    "error": f"{node_name}: Connection failed - {str(e)}",
                    "retry_count": state.get("retry_count", 0) + 1,
                }
            except Exception as e:
                # Log the error
                print(f"Error in {node_name}: {e}")
                return {
                    "error": f"{node_name}: {str(e)}",
                    "status": "error",
                }
        return wrapper
    return decorator


def with_retry(max_attempts: int = 3, base_wait: float = 1.0):
    """Decorator for automatic retry with exponential backoff"""

    def decorator(func: Callable):
        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=base_wait, min=1, max=10),
            retry=retry_if_exception_type((asyncio.TimeoutError, ConnectionError)),
        )
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# Usage example
@node_error_handler("generate_response")
@with_retry(max_attempts=3)
async def generate_response_node(state):
    # ... implementation
    pass
```

### 8.2 Recovery from Checkpoints

```python
# app/ai/orchestration/recovery.py

from langgraph.checkpoint.base import BaseCheckpointSaver


async def resume_conversation(
    graph,
    checkpointer: BaseCheckpointSaver,
    thread_id: str,
    new_input: dict | None = None,
):
    """
    Resume a conversation from checkpoint.
    Used when user reconnects or after error recovery.
    """

    config = {"configurable": {"thread_id": thread_id}}

    # Get latest checkpoint
    checkpoint = await checkpointer.aget(config)

    if not checkpoint:
        raise ValueError(f"No checkpoint found for thread {thread_id}")

    # Get the state from checkpoint
    state = checkpoint["channel_values"]

    # Apply new input if provided
    if new_input:
        state.update(new_input)

    # Continue from checkpoint
    result = await graph.ainvoke(state, config)

    return result


async def get_conversation_history(
    checkpointer: BaseCheckpointSaver,
    thread_id: str,
) -> list[dict]:
    """
    Get full conversation history from checkpoints.
    Useful for debugging and replaying.
    """

    config = {"configurable": {"thread_id": thread_id}}

    history = []
    async for checkpoint in checkpointer.alist(config):
        history.append({
            "checkpoint_id": checkpoint["id"],
            "timestamp": checkpoint["ts"],
            "state": checkpoint["channel_values"],
        })

    return history
```

---

## 9. Production Patterns

### 9.1 Graph Factory

```python
# app/ai/orchestration/factory.py

from app.ai.orchestration.conversation_graph import create_conversation_graph
from app.ai.orchestration.persistence import get_checkpointer
from app.core.config import settings


class ConversationGraphFactory:
    """
    Factory for creating conversation graphs.
    Manages graph lifecycle and configuration.
    """

    _instance = None
    _graph = None

    @classmethod
    def get_graph(cls):
        """Get singleton graph instance"""
        if cls._graph is None:
            checkpointer = get_checkpointer()
            graph = create_conversation_graph()
            cls._graph = graph.compile(
                checkpointer=checkpointer,
                interrupt_before=["finalize"],  # Allow intervention before end
            )
        return cls._graph

    @classmethod
    def create_fresh_graph(cls):
        """Create a new graph instance (for testing)"""
        checkpointer = get_checkpointer()
        graph = create_conversation_graph()
        return graph.compile(checkpointer=checkpointer)
```

### 9.2 Monitoring & Observability

```python
# app/ai/orchestration/monitoring.py

import time
from functools import wraps
from prometheus_client import Counter, Histogram
import structlog

logger = structlog.get_logger()

# Metrics
NODE_EXECUTION_TIME = Histogram(
    'langgraph_node_execution_seconds',
    'Time spent in each node',
    ['node_name']
)

NODE_ERRORS = Counter(
    'langgraph_node_errors_total',
    'Number of errors in nodes',
    ['node_name', 'error_type']
)

CONVERSATION_TURNS = Counter(
    'conversation_turns_total',
    'Total conversation turns',
    ['conversation_type']
)


def monitor_node(node_name: str):
    """Decorator to add monitoring to nodes"""

    def decorator(func):
        @wraps(func)
        async def wrapper(state, *args, **kwargs):
            start_time = time.time()

            try:
                result = await func(state, *args, **kwargs)

                # Record execution time
                execution_time = time.time() - start_time
                NODE_EXECUTION_TIME.labels(node_name=node_name).observe(execution_time)

                # Log
                logger.info(
                    "Node executed",
                    node=node_name,
                    duration_ms=round(execution_time * 1000, 2),
                    session_id=state.get("session_id"),
                )

                return result

            except Exception as e:
                # Record error
                NODE_ERRORS.labels(
                    node_name=node_name,
                    error_type=type(e).__name__
                ).inc()

                logger.error(
                    "Node error",
                    node=node_name,
                    error=str(e),
                    session_id=state.get("session_id"),
                )

                raise

        return wrapper
    return decorator
```

### 9.3 Testing Utilities

```python
# tests/ai/test_conversation_graph.py

import pytest
from unittest.mock import AsyncMock, patch
from app.ai.orchestration.conversation_graph import create_conversation_graph
from app.ai.orchestration.states import create_initial_state, UserContext


@pytest.fixture
def mock_llm():
    """Mock LLM provider"""
    mock = AsyncMock()
    mock.generate.return_value.content = "Hello! How can I help you practice English today?"
    return mock


@pytest.fixture
def mock_tts():
    """Mock TTS provider"""
    mock = AsyncMock()
    mock.synthesize.return_value = b"mock_audio_bytes"
    return mock


@pytest.fixture
def test_state():
    """Create test conversation state"""
    return create_initial_state(
        session_id="test_session",
        conversation_id="test_conv",
        user_context=UserContext(
            user_id="test_user",
            display_name="Test User",
        ),
    )


@pytest.mark.asyncio
async def test_conversation_flow(test_state, mock_llm, mock_tts):
    """Test basic conversation flow"""

    with patch('app.ai.factory.AIServiceFactory.get_llm_provider', return_value=mock_llm):
        with patch('app.ai.factory.AIServiceFactory.get_tts_provider', return_value=mock_tts):

            graph = create_conversation_graph().compile()

            # Add user input
            test_state["current_user_input"] = "Hello, I want to practice"

            # Run graph
            result = await graph.ainvoke(test_state)

            # Verify response was generated
            assert result.get("current_response") is not None
            assert mock_llm.generate.called


@pytest.mark.asyncio
async def test_parallel_assessment(test_state):
    """Test that assessment runs in parallel with response"""

    # Track execution order
    execution_order = []

    async def mock_generate(*args, **kwargs):
        execution_order.append(("generate", time.time()))
        await asyncio.sleep(0.1)
        return MockResponse("Hello!")

    async def mock_assess(*args, **kwargs):
        execution_order.append(("assess", time.time()))
        await asyncio.sleep(0.1)
        return MockAssessment()

    # ... run graph and verify both started at approximately the same time
```

---

## 10. Complete Implementation

### 10.1 File Structure

```
app/ai/
├── __init__.py
│
├── interfaces/                    # Abstract interfaces
│   ├── __init__.py
│   ├── stt_interface.py
│   ├── llm_interface.py
│   ├── tts_interface.py
│   └── assessment_interface.py
│
├── providers/                     # Provider implementations
│   ├── __init__.py
│   ├── stt/
│   ├── llm/
│   ├── tts/
│   └── assessment/
│
├── orchestration/                 # LangGraph
│   ├── __init__.py
│   ├── states.py                 # State definitions
│   ├── conversation_graph.py     # Graph definition
│   ├── nodes/                    # Node implementations
│   │   ├── __init__.py
│   │   ├── initialize.py
│   │   ├── process_input.py
│   │   ├── generate_response.py
│   │   ├── assess_speech.py
│   │   ├── merge_results.py
│   │   ├── synthesize_audio.py
│   │   ├── send_response.py
│   │   └── finalize.py
│   ├── edges.py                  # Edge conditions
│   ├── prompts.py                # System prompts
│   ├── memory.py                 # Memory management
│   ├── persistence.py            # Checkpointing
│   ├── streaming.py              # Streaming utilities
│   ├── error_handling.py         # Error handling
│   ├── monitoring.py             # Observability
│   └── factory.py                # Graph factory
│
└── factory.py                     # AI service factory
```

### 10.2 Quick Start

```python
# Example: Starting a conversation

from app.ai.orchestration.factory import ConversationGraphFactory
from app.ai.orchestration.states import create_initial_state, UserContext

# Get graph
graph = ConversationGraphFactory.get_graph()

# Create initial state
state = create_initial_state(
    session_id="unique_session_id",
    conversation_id="unique_conv_id",
    user_context=UserContext(
        user_id="user_123",
        display_name="John",
        current_level="B1",
        native_language="hi",
    ),
)

# Run conversation
config = {"configurable": {"thread_id": "unique_session_id"}}

# Initial run
result = await graph.ainvoke(state, config)

# Process user input
result["current_user_input"] = "Hello, I want to practice job interviews"
result = await graph.ainvoke(result, config)

# Get response
print(result["current_response"])
# "Great! Let's practice job interviews. Tell me about yourself..."
```

---

## Summary

This LangGraph architecture provides:

1. **Stateful Conversations** - Full context management with typed state
2. **Parallel Processing** - Response generation + assessment simultaneously
3. **Streaming Support** - Real-time token streaming for low latency
4. **Error Recovery** - Checkpointing and automatic retry
5. **Scalability** - PostgreSQL persistence for production
6. **Observability** - Metrics and logging for debugging
7. **Flexibility** - Easy to add new nodes, change flow

The graph handles the complete conversation lifecycle from initialization through finalization, with built-in support for all the features your English communication app needs.
