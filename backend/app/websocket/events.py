"""
WebSocket Event Types
=====================

WHAT IT IS:
-----------
Defines all message types for WebSocket communication between
the mobile app and backend.

MESSAGE FLOW:
-------------
Client → Server:
- connect: Initial connection with auth
- start_recording: User started speaking
- audio_chunk: Audio data chunk (streaming)
- stop_recording: User finished speaking
- text_message: Text-only message (for testing)
- end_conversation: User wants to end session

Server → Client:
- connected: Connection established
- transcript: Real-time transcription update
- transcript_final: Final transcription
- response_start: AI response starting
- response_token: Streaming LLM token
- response_complete: Full response with audio URL
- feedback: Assessment feedback
- error: Error occurred
- conversation_ended: Session ended with summary
"""

from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import Any, Optional
from datetime import datetime, UTC
import json


class WSEventType(str, Enum):
    """WebSocket event types for bidirectional communication."""
    
    # ========================================
    # Client → Server Events
    # ========================================
    CONNECT = "connect"                    # Initial connection
    START_RECORDING = "start_recording"    # User started speaking
    AUDIO_CHUNK = "audio_chunk"            # Audio data chunk
    STOP_RECORDING = "stop_recording"      # User stopped speaking
    TEXT_MESSAGE = "text_message"          # Text-only message
    END_CONVERSATION = "end_conversation"  # End the session
    PING = "ping"                          # Keep-alive ping
    
    # ========================================
    # Server → Client Events
    # ========================================
    CONNECTED = "connected"                # Connection established
    TRANSCRIPT = "transcript"              # Partial transcription
    TRANSCRIPT_FINAL = "transcript_final"  # Final transcription
    RESPONSE_START = "response_start"      # AI starting to respond
    RESPONSE_TOKEN = "response_token"      # Streaming LLM token
    RESPONSE_COMPLETE = "response_complete"# Full response ready
    AUDIO_READY = "audio_ready"            # Audio URL available
    FEEDBACK = "feedback"                  # Assessment feedback
    ERROR = "error"                        # Error occurred
    CONVERSATION_ENDED = "conversation_ended"  # Session ended
    PONG = "pong"                          # Keep-alive pong


@dataclass
class WSMessage:
    """
    WebSocket message structure.
    
    All messages between client and server follow this format.
    """
    type: WSEventType
    data: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    message_id: Optional[str] = None
    
    def to_json(self) -> str:
        """Serialize message to JSON string."""
        return json.dumps({
            "type": self.type.value,
            "data": self.data,
            "timestamp": self.timestamp,
            "message_id": self.message_id,
        })
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "type": self.type.value,
            "data": self.data,
            "timestamp": self.timestamp,
            "message_id": self.message_id,
        }
    
    @classmethod
    def from_json(cls, json_str: str) -> "WSMessage":
        """Parse message from JSON string."""
        data = json.loads(json_str)
        return cls(
            type=WSEventType(data["type"]),
            data=data.get("data", {}),
            timestamp=data.get("timestamp", datetime.now(UTC).isoformat()),
            message_id=data.get("message_id"),
        )


# ========================================
# Helper functions for common messages
# ========================================

def create_connected_message(session_id: str, conversation_id: str) -> WSMessage:
    """Create a 'connected' message."""
    return WSMessage(
        type=WSEventType.CONNECTED,
        data={
            "session_id": session_id,
            "conversation_id": conversation_id,
            "status": "ready",
        }
    )


def create_transcript_message(text: str, is_final: bool = False) -> WSMessage:
    """Create a transcription message."""
    return WSMessage(
        type=WSEventType.TRANSCRIPT_FINAL if is_final else WSEventType.TRANSCRIPT,
        data={
            "text": text,
            "is_final": is_final,
        }
    )


def create_response_token_message(token: str, is_complete: bool = False) -> WSMessage:
    """Create a streaming response token message."""
    return WSMessage(
        type=WSEventType.RESPONSE_COMPLETE if is_complete else WSEventType.RESPONSE_TOKEN,
        data={
            "token": token,
            "is_complete": is_complete,
        }
    )


def create_response_complete_message(
    text: str,
    audio_url: Optional[str] = None,
    message_id: Optional[str] = None,
) -> WSMessage:
    """Create a complete response message."""
    return WSMessage(
        type=WSEventType.RESPONSE_COMPLETE,
        data={
            "text": text,
            "audio_url": audio_url,
            "has_audio": audio_url is not None,
        },
        message_id=message_id,
    )


def create_feedback_message(
    grammar_score: int,
    vocabulary_score: int,
    fluency_score: int,
    pronunciation_score: int = 0,
    suggestions: list[str] = None,
    text_feedback: str = "",
) -> WSMessage:
    """Create a feedback message."""
    return WSMessage(
        type=WSEventType.FEEDBACK,
        data={
            "grammar_score": grammar_score,
            "vocabulary_score": vocabulary_score,
            "fluency_score": fluency_score,
            "pronunciation_score": pronunciation_score,
            "suggestions": suggestions or [],
            "text_feedback": text_feedback,
        }
    )


def create_error_message(error: str, code: str = "UNKNOWN") -> WSMessage:
    """Create an error message."""
    return WSMessage(
        type=WSEventType.ERROR,
        data={
            "error": error,
            "code": code,
        }
    )


def create_conversation_ended_message(summary: dict) -> WSMessage:
    """Create a conversation ended message with summary."""
    return WSMessage(
        type=WSEventType.CONVERSATION_ENDED,
        data={
            "summary": summary,
        }
    )
