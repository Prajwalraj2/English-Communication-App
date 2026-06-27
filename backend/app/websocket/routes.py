"""
WebSocket Routes
================

WHAT IT IS:
-----------
FastAPI WebSocket endpoint for real-time voice conversations.
Handles authentication, connection management, and message routing.

ENDPOINT:
---------
ws://localhost:8000/ws/conversation/{conversation_id}?token={jwt_token}

USAGE (JavaScript/Flutter):
---------------------------
```javascript
const ws = new WebSocket(
  'ws://localhost:8000/ws/conversation/abc123?token=eyJ...'
);

ws.onopen = () => {
  console.log('Connected!');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  switch(message.type) {
    case 'transcript':
      // Show real-time transcription
      break;
    case 'response_token':
      // Show streaming response
      break;
    case 'audio_ready':
      // Play audio from message.data.audio_url
      break;
  }
};

// Send text message
ws.send(JSON.stringify({
  type: 'text_message',
  data: { text: 'Hello, how are you?' }
}));

// Or send audio
ws.send(JSON.stringify({
  type: 'audio_chunk',
  data: { audio: '<base64 encoded audio>' }
}));
```
"""

import structlog
import secrets
from typing import Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from jose import jwt, JWTError

from app.core.config import settings
from app.websocket.manager import get_connection_manager
from app.websocket.events import WSEventType, WSMessage, create_error_message
from app.websocket.handlers import ConversationWSHandler

logger = structlog.get_logger()

router = APIRouter()


async def verify_websocket_token(token: str) -> Optional[dict]:
    """
    Verify JWT token from WebSocket connection.
    
    Args:
        token: JWT token from query parameter
        
    Returns:
        Token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return payload
    except JWTError as e:
        logger.warning("Invalid WebSocket token", error=str(e))
        return None


@router.websocket("/conversation/{conversation_id}")
async def websocket_conversation(
    websocket: WebSocket,
    conversation_id: str,
    token: str = Query(..., description="JWT authentication token"),
):
    """
    WebSocket endpoint for real-time voice conversations.
    
    Authentication:
        JWT token passed as query parameter
    
    Message Types (Client → Server):
        - text_message: { text: string }
        - start_recording: {}
        - audio_chunk: { audio: base64 }
        - stop_recording: {}
        - end_conversation: {}
        - ping: {}
    
    Message Types (Server → Client):
        - connected: { session_id, conversation_id }
        - transcript: { text, is_final }
        - response_token: { token }
        - response_complete: { text, audio_url }
        - audio_ready: { audio_url }
        - feedback: { scores and suggestions }
        - error: { error, code }
        - pong: {}
    """
    manager = get_connection_manager()
    session_id = f"ws_{secrets.token_hex(8)}"
    
    # Verify authentication
    payload = await verify_websocket_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid authentication token")
        return
    
    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=4001, reason="Invalid token payload")
        return
    
    # Connect
    connected = await manager.connect(
        websocket=websocket,
        session_id=session_id,
        user_id=user_id,
        conversation_id=conversation_id,
    )
    
    if not connected:
        return
    
    # Create handler for this conversation
    handler = ConversationWSHandler(
        manager=manager,
        session_id=session_id,
        user_id=user_id,
        conversation_id=conversation_id,
    )
    
    logger.info(
        "WebSocket session started",
        session_id=session_id,
        user_id=user_id,
        conversation_id=conversation_id,
    )
    
    try:
        # Main message loop
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            try:
                message = WSMessage.from_json(data)
                await handler.handle_message(message)
                
            except Exception as e:
                logger.error(
                    "Message processing error",
                    session_id=session_id,
                    error=str(e),
                )
                await manager.send_to_session(
                    session_id,
                    create_error_message(str(e))
                )
                
    except WebSocketDisconnect:
        logger.info(
            "WebSocket disconnected by client",
            session_id=session_id,
        )
    except Exception as e:
        logger.error(
            "WebSocket error",
            session_id=session_id,
            error=str(e),
        )
    finally:
        await manager.disconnect(session_id)


@router.get("/stats")
async def websocket_stats():
    """
    Get WebSocket connection statistics.
    
    For monitoring and debugging.
    """
    manager = get_connection_manager()
    return manager.get_stats()
