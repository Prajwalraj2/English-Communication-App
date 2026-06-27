"""
WebSocket Connection Manager
============================

WHAT IT IS:
-----------
Manages WebSocket connections for real-time voice conversations.
Handles connection lifecycle, message routing, and cleanup.

WHY IT'S IMPORTANT:
-------------------
1. Connection Tracking: Know who's connected at any time
2. Message Routing: Send messages to specific users
3. Cleanup: Properly close connections and free resources
4. Scalability: Foundation for horizontal scaling with Redis pub/sub

USAGE:
------
```python
manager = get_connection_manager()

# When user connects
await manager.connect(websocket, session_id, user_id)

# Send message to specific session
await manager.send_to_session(session_id, message)

# When user disconnects
await manager.disconnect(session_id)
```
"""

import asyncio
import structlog
from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Optional, Dict, Any
from uuid import UUID

from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

from app.websocket.events import (
    WSEventType,
    WSMessage,
    create_connected_message,
    create_error_message,
)

logger = structlog.get_logger()


@dataclass
class ConnectionInfo:
    """
    Information about an active WebSocket connection.
    """
    websocket: WebSocket
    session_id: str
    user_id: str
    conversation_id: Optional[str] = None
    connected_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    last_activity: datetime = field(default_factory=lambda: datetime.now(UTC))
    is_recording: bool = False
    audio_buffer: bytes = b""
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.now(UTC)


class ConnectionManager:
    """
    WebSocket Connection Manager.
    
    Thread-safe manager for handling multiple concurrent WebSocket connections.
    Each user can have only one active connection per session.
    """

    def __init__(self):
        """Initialize the connection manager."""
        # session_id -> ConnectionInfo
        self._connections: Dict[str, ConnectionInfo] = {}
        # user_id -> set of session_ids (user can have multiple sessions)
        self._user_sessions: Dict[str, set] = {}
        # Lock for thread-safe operations
        self._lock = asyncio.Lock()
        
        logger.info("ConnectionManager initialized")

    @property
    def active_connections(self) -> int:
        """Get count of active connections."""
        return len(self._connections)

    async def connect(
        self,
        websocket: WebSocket,
        session_id: str,
        user_id: str,
        conversation_id: Optional[str] = None,
    ) -> bool:
        """
        Accept a new WebSocket connection.
        
        Args:
            websocket: The WebSocket connection
            session_id: Unique session identifier
            user_id: User's UUID
            conversation_id: Optional existing conversation ID
            
        Returns:
            True if connection successful, False otherwise
        """
        try:
            await websocket.accept()
            
            async with self._lock:
                # Check if session already exists
                if session_id in self._connections:
                    logger.warning(
                        "Session already connected, closing old connection",
                        session_id=session_id,
                    )
                    await self._close_connection(session_id)
                
                # Create connection info
                conn_info = ConnectionInfo(
                    websocket=websocket,
                    session_id=session_id,
                    user_id=user_id,
                    conversation_id=conversation_id,
                )
                
                # Store connection
                self._connections[session_id] = conn_info
                
                # Track user's sessions
                if user_id not in self._user_sessions:
                    self._user_sessions[user_id] = set()
                self._user_sessions[user_id].add(session_id)
            
            logger.info(
                "WebSocket connected",
                session_id=session_id,
                user_id=user_id,
                conversation_id=conversation_id,
                total_connections=self.active_connections,
            )
            
            # Send connected confirmation
            await self.send_to_session(
                session_id,
                create_connected_message(session_id, conversation_id or "pending")
            )
            
            return True
            
        except Exception as e:
            logger.error(
                "WebSocket connection failed",
                session_id=session_id,
                error=str(e),
            )
            return False

    async def disconnect(self, session_id: str) -> None:
        """
        Disconnect a WebSocket session.
        
        Args:
            session_id: Session to disconnect
        """
        async with self._lock:
            await self._close_connection(session_id)
        
        logger.info(
            "WebSocket disconnected",
            session_id=session_id,
            remaining_connections=self.active_connections,
        )

    async def _close_connection(self, session_id: str) -> None:
        """
        Internal method to close a connection.
        Must be called with lock held.
        """
        if session_id not in self._connections:
            return
        
        conn_info = self._connections[session_id]
        
        # Close WebSocket if still open
        try:
            if conn_info.websocket.client_state == WebSocketState.CONNECTED:
                await conn_info.websocket.close()
        except Exception:
            pass  # Ignore close errors
        
        # Remove from user sessions
        user_id = conn_info.user_id
        if user_id in self._user_sessions:
            self._user_sessions[user_id].discard(session_id)
            if not self._user_sessions[user_id]:
                del self._user_sessions[user_id]
        
        # Remove connection
        del self._connections[session_id]

    async def send_to_session(
        self,
        session_id: str,
        message: WSMessage,
    ) -> bool:
        """
        Send a message to a specific session.
        
        Args:
            session_id: Target session ID
            message: Message to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        if session_id not in self._connections:
            logger.warning("Session not found", session_id=session_id)
            return False
        
        conn_info = self._connections[session_id]
        
        try:
            await conn_info.websocket.send_text(message.to_json())
            conn_info.update_activity()
            return True
            
        except Exception as e:
            logger.error(
                "Failed to send message",
                session_id=session_id,
                error=str(e),
            )
            # Connection may be broken, schedule cleanup
            asyncio.create_task(self.disconnect(session_id))
            return False

    async def send_to_user(
        self,
        user_id: str,
        message: WSMessage,
    ) -> int:
        """
        Send a message to all sessions of a user.
        
        Args:
            user_id: Target user ID
            message: Message to send
            
        Returns:
            Number of sessions that received the message
        """
        if user_id not in self._user_sessions:
            return 0
        
        sent_count = 0
        for session_id in list(self._user_sessions[user_id]):
            if await self.send_to_session(session_id, message):
                sent_count += 1
        
        return sent_count

    async def broadcast(self, message: WSMessage) -> int:
        """
        Broadcast a message to all connected sessions.
        
        Args:
            message: Message to broadcast
            
        Returns:
            Number of sessions that received the message
        """
        sent_count = 0
        for session_id in list(self._connections.keys()):
            if await self.send_to_session(session_id, message):
                sent_count += 1
        
        return sent_count

    def get_connection(self, session_id: str) -> Optional[ConnectionInfo]:
        """
        Get connection info for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            ConnectionInfo if found, None otherwise
        """
        return self._connections.get(session_id)

    def set_conversation_id(self, session_id: str, conversation_id: str) -> None:
        """
        Update the conversation ID for a session.
        
        Args:
            session_id: Session ID
            conversation_id: New conversation ID
        """
        if session_id in self._connections:
            self._connections[session_id].conversation_id = conversation_id

    def start_recording(self, session_id: str) -> None:
        """Mark session as recording."""
        if session_id in self._connections:
            self._connections[session_id].is_recording = True
            self._connections[session_id].audio_buffer = b""

    def stop_recording(self, session_id: str) -> bytes:
        """
        Stop recording and return accumulated audio buffer.
        
        Returns:
            Complete audio data
        """
        if session_id in self._connections:
            conn = self._connections[session_id]
            conn.is_recording = False
            audio_data = conn.audio_buffer
            conn.audio_buffer = b""
            return audio_data
        return b""

    def add_audio_chunk(self, session_id: str, chunk: bytes) -> None:
        """Add audio chunk to session's buffer."""
        if session_id in self._connections:
            self._connections[session_id].audio_buffer += chunk

    def get_stats(self) -> dict:
        """Get connection statistics."""
        return {
            "total_connections": self.active_connections,
            "unique_users": len(self._user_sessions),
            "sessions": [
                {
                    "session_id": sid,
                    "user_id": info.user_id,
                    "conversation_id": info.conversation_id,
                    "connected_at": info.connected_at.isoformat(),
                    "is_recording": info.is_recording,
                }
                for sid, info in self._connections.items()
            ]
        }


# Singleton instance
_connection_manager: Optional[ConnectionManager] = None


def get_connection_manager() -> ConnectionManager:
    """
    Get the singleton connection manager instance.
    """
    global _connection_manager
    
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    
    return _connection_manager
