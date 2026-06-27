"""
WebSocket Message Handlers
==========================

WHAT IT IS:
-----------
Handles incoming WebSocket messages and orchestrates AI responses.
Integrates STT, LLM (with streaming), TTS, and assessment.

FLOW:
-----
1. User sends audio/text
2. If audio: Transcribe with Deepgram (streaming)
3. Generate response with GPT-4o (streaming tokens)
4. Assess user's English
5. Synthesize audio with ElevenLabs
6. Upload to R2
7. Send complete response with audio URL
"""

import asyncio
import base64
import secrets
import structlog
import time
from typing import Optional
from uuid import UUID, uuid4

from fastapi import WebSocket
from sqlalchemy.ext.asyncio import AsyncSession

from app.websocket.events import (
    WSEventType,
    WSMessage,
    create_transcript_message,
    create_response_token_message,
    create_response_complete_message,
    create_feedback_message,
    create_error_message,
    create_conversation_ended_message,
)
from app.websocket.manager import ConnectionManager, ConnectionInfo
from app.services.storage import get_storage_service
from app.ai.factory import AIServiceFactory
from app.ai.interfaces.llm_interface import Message
from app.ai.interfaces.tts_interface import VoiceConfig

logger = structlog.get_logger()


class ConversationWSHandler:
    """
    WebSocket handler for voice conversations.
    
    Manages the real-time conversation flow including:
    - Audio streaming and transcription
    - LLM response streaming
    - TTS synthesis
    - Assessment and feedback
    """

    def __init__(
        self,
        manager: ConnectionManager,
        session_id: str,
        user_id: str,
        conversation_id: str,
    ):
        self.manager = manager
        self.session_id = session_id
        self.user_id = user_id
        self.conversation_id = conversation_id
        
        # Conversation state (simplified for WebSocket)
        self.messages: list[dict] = []
        self.system_prompt: str = ""
        self.turn_count: int = 0
        
        self.storage = get_storage_service()

    async def handle_message(self, message: WSMessage) -> None:
        """
        Route incoming message to appropriate handler.
        """
        handlers = {
            WSEventType.TEXT_MESSAGE: self._handle_text_message,
            WSEventType.START_RECORDING: self._handle_start_recording,
            WSEventType.AUDIO_CHUNK: self._handle_audio_chunk,
            WSEventType.STOP_RECORDING: self._handle_stop_recording,
            WSEventType.END_CONVERSATION: self._handle_end_conversation,
            WSEventType.PING: self._handle_ping,
        }
        
        handler = handlers.get(message.type)
        if handler:
            try:
                await handler(message)
            except Exception as e:
                logger.error(
                    "Handler error",
                    session_id=self.session_id,
                    message_type=message.type.value,
                    error=str(e),
                )
                await self._send_error(str(e))
        else:
            logger.warning(
                "Unknown message type",
                session_id=self.session_id,
                message_type=message.type.value,
            )

    async def _handle_ping(self, message: WSMessage) -> None:
        """Handle keep-alive ping."""
        await self.manager.send_to_session(
            self.session_id,
            WSMessage(type=WSEventType.PONG)
        )

    async def _handle_start_recording(self, message: WSMessage) -> None:
        """Handle recording start."""
        self.manager.start_recording(self.session_id)
        logger.debug("Recording started", session_id=self.session_id)

    async def _handle_audio_chunk(self, message: WSMessage) -> None:
        """Handle incoming audio chunk."""
        chunk_data = message.data.get("audio")
        if chunk_data:
            # Decode base64 audio
            audio_bytes = base64.b64decode(chunk_data)
            self.manager.add_audio_chunk(self.session_id, audio_bytes)

    async def _handle_stop_recording(self, message: WSMessage) -> None:
        """
        Handle recording stop - process the complete audio.
        """
        # Get accumulated audio
        audio_data = self.manager.stop_recording(self.session_id)
        
        if not audio_data:
            await self._send_error("No audio data received")
            return
        
        logger.info(
            "Processing audio",
            session_id=self.session_id,
            audio_size=len(audio_data),
        )
        
        # Transcribe audio
        try:
            stt = AIServiceFactory.get_stt_provider()
            result = await stt.transcribe_file(audio_data, language="en")
            transcript = result.text
            
            if not transcript.strip():
                await self._send_error("Could not transcribe audio")
                return
            
            # Send final transcript
            await self.manager.send_to_session(
                self.session_id,
                create_transcript_message(transcript, is_final=True)
            )
            
            # Process as text message
            await self._process_user_input(transcript, has_audio=True)
            
        except Exception as e:
            logger.error("Transcription failed", error=str(e))
            await self._send_error(f"Transcription failed: {str(e)}")

    async def _handle_text_message(self, message: WSMessage) -> None:
        """
        Handle text-only message (for testing without audio).
        """
        text = message.data.get("text", "").strip()
        
        if not text:
            await self._send_error("Empty message")
            return
        
        # Send transcript confirmation
        await self.manager.send_to_session(
            self.session_id,
            create_transcript_message(text, is_final=True)
        )
        
        await self._process_user_input(text, has_audio=False)

    async def _process_user_input(
        self,
        user_input: str,
        has_audio: bool = False,
    ) -> None:
        """
        Process user input through the AI pipeline.
        
        1. Add user message to history
        2. Stream LLM response
        3. Run assessment in parallel
        4. Synthesize TTS
        5. Upload audio
        6. Send complete response
        """
        start_time = time.time()
        message_id = f"msg_{int(time.time() * 1000)}_{secrets.token_hex(4)}"
        
        # Add to conversation history
        self.messages.append({"role": "user", "content": user_input})
        self.turn_count += 1
        
        # Notify response starting
        await self.manager.send_to_session(
            self.session_id,
            WSMessage(type=WSEventType.RESPONSE_START)
        )
        
        try:
            # Get LLM provider
            llm = AIServiceFactory.get_llm_provider()
            
            # Build messages for LLM
            llm_messages = self._build_llm_messages()
            
            # Stream LLM response
            full_response = ""
            async for token in llm.generate_stream(
                messages=llm_messages,
                temperature=0.7,
                max_tokens=150,
            ):
                full_response += token
                
                # Send token to client
                await self.manager.send_to_session(
                    self.session_id,
                    WSMessage(
                        type=WSEventType.RESPONSE_TOKEN,
                        data={"token": token}
                    )
                )
            
            # Add AI response to history
            self.messages.append({"role": "assistant", "content": full_response})
            
            # Run assessment and TTS in parallel
            assessment_task = asyncio.create_task(
                self._assess_input(user_input, message_id)
            )
            tts_task = asyncio.create_task(
                self._synthesize_audio(full_response, message_id)
            )
            
            # Wait for both
            assessment_result, audio_url = await asyncio.gather(
                assessment_task,
                tts_task,
                return_exceptions=True,
            )
            
            # Handle potential exceptions
            if isinstance(assessment_result, Exception):
                logger.error("Assessment failed", error=str(assessment_result))
                assessment_result = None
            if isinstance(audio_url, Exception):
                logger.error("TTS failed", error=str(audio_url))
                audio_url = None
            
            # Send complete response
            await self.manager.send_to_session(
                self.session_id,
                create_response_complete_message(
                    text=full_response,
                    audio_url=audio_url,
                    message_id=message_id,
                )
            )
            
            # Send audio ready notification
            if audio_url:
                await self.manager.send_to_session(
                    self.session_id,
                    WSMessage(
                        type=WSEventType.AUDIO_READY,
                        data={"audio_url": audio_url}
                    )
                )
            
            # Send feedback if available
            if assessment_result:
                await self.manager.send_to_session(
                    self.session_id,
                    create_feedback_message(**assessment_result)
                )
            
            processing_time = int((time.time() - start_time) * 1000)
            logger.info(
                "Turn completed",
                session_id=self.session_id,
                turn=self.turn_count,
                processing_time_ms=processing_time,
                has_audio=audio_url is not None,
            )
            
        except Exception as e:
            logger.error(
                "Processing failed",
                session_id=self.session_id,
                error=str(e),
            )
            await self._send_error(f"Processing failed: {str(e)}")

    def _build_llm_messages(self) -> list[Message]:
        """Build message list for LLM including system prompt."""
        messages = []
        
        # Add system prompt if set
        if self.system_prompt:
            messages.append(Message(role="system", content=self.system_prompt))
        else:
            # Default system prompt
            messages.append(Message(
                role="system",
                content="""You are a friendly English conversation practice partner. 
Keep responses concise (2-3 sentences). Be encouraging and natural.
Adjust your language complexity based on the user's level."""
            ))
        
        # Add conversation history
        for msg in self.messages:
            role = "assistant" if msg["role"] == "assistant" else "user"
            messages.append(Message(role=role, content=msg["content"]))
        
        return messages

    async def _assess_input(
        self,
        user_input: str,
        message_id: str,
    ) -> Optional[dict]:
        """
        Assess user's English using LLM.
        Returns feedback scores and suggestions.
        """
        if len(user_input.split()) < 3:
            return None  # Skip short inputs
        
        try:
            llm = AIServiceFactory.get_llm_provider()
            
            assessment_prompt = f"""
Analyze this English sentence and provide scores (0-100) and feedback.

Sentence: "{user_input}"

Respond in this exact JSON format:
{{
    "grammar_score": <0-100>,
    "vocabulary_score": <0-100>,
    "fluency_score": <0-100>,
    "text_feedback": "<brief encouraging feedback>",
    "suggestions": ["<suggestion 1>", "<suggestion 2>"]
}}
"""
            
            response = await llm.generate(
                messages=[
                    Message(role="system", content="You are an English assessment expert. Respond only with valid JSON."),
                    Message(role="user", content=assessment_prompt),
                ],
                temperature=0.3,
                max_tokens=200,
            )
            
            # Parse JSON response
            import json
            text = response.content.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
            
            data = json.loads(text)
            
            return {
                "grammar_score": data.get("grammar_score", 75),
                "vocabulary_score": data.get("vocabulary_score", 75),
                "fluency_score": data.get("fluency_score", 75),
                "pronunciation_score": 0,  # Not assessed without audio analysis
                "text_feedback": data.get("text_feedback", ""),
                "suggestions": data.get("suggestions", []),
            }
            
        except Exception as e:
            logger.error("Assessment failed", error=str(e))
            return None

    async def _synthesize_audio(
        self,
        text: str,
        message_id: str,
    ) -> Optional[str]:
        """
        Synthesize speech and upload to R2.
        Returns the public audio URL.
        """
        try:
            tts = AIServiceFactory.get_tts_provider()
            
            voice_config = VoiceConfig(
                voice_id="EXAVITQu4vr4xnSDxMaL",  # Sarah
                speed=1.0,
                stability=0.5,
                similarity_boost=0.75,
            )
            
            audio_bytes = await tts.synthesize(text, voice_config)
            
            if not audio_bytes:
                return None
            
            # Upload to R2
            audio_url = await self.storage.upload_audio(
                audio_bytes=audio_bytes,
                conversation_id=self.conversation_id,
                message_id=message_id,
            )
            
            return audio_url
            
        except Exception as e:
            logger.error("TTS synthesis failed", error=str(e))
            return None

    async def _handle_end_conversation(self, message: WSMessage) -> None:
        """Handle conversation end request."""
        # Generate summary (simplified)
        summary = {
            "turn_count": self.turn_count,
            "message_count": len(self.messages),
            "status": "completed",
        }
        
        await self.manager.send_to_session(
            self.session_id,
            create_conversation_ended_message(summary)
        )
        
        logger.info(
            "Conversation ended",
            session_id=self.session_id,
            turn_count=self.turn_count,
        )

    async def _send_error(self, error: str) -> None:
        """Send error message to client."""
        await self.manager.send_to_session(
            self.session_id,
            create_error_message(error)
        )

    def set_system_prompt(self, prompt: str) -> None:
        """Set the system prompt for this conversation."""
        self.system_prompt = prompt

    def load_history(self, messages: list[dict]) -> None:
        """Load existing conversation history."""
        self.messages = messages
        self.turn_count = len([m for m in messages if m["role"] == "user"])
