"""
WebSocket Module
=================

Real-time voice conversation support via WebSocket.

Provides:
- Connection management for concurrent users
- Real-time audio streaming
- Live transcription delivery
- Streaming LLM responses
"""

from app.websocket.manager import ConnectionManager, get_connection_manager
from app.websocket.events import WSEventType, WSMessage

__all__ = [
    "ConnectionManager",
    "get_connection_manager",
    "WSEventType",
    "WSMessage",
]
