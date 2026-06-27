"""
AI Module
=========

WHAT IT IS:
-----------
Central module for all AI-related functionality including:
- Speech-to-Text (STT) transcription
- Language Model (LLM) response generation
- Text-to-Speech (TTS) synthesis
- Speech assessment and feedback

WHY IT'S IMPORTANT:
-------------------
1. Core Feature: Powers the AI conversation experience
2. Provider-Agnostic: Abstracts AI providers behind interfaces
3. Scalability: Easy to swap providers without code changes
4. Low Latency: Optimized for real-time conversation

ARCHITECTURE:
-------------
ai/
├── interfaces/      # Abstract base classes defining contracts
├── providers/       # Concrete implementations (OpenAI, Deepgram, etc.)
├── orchestration/   # LangGraph conversation flow management
└── factory.py       # Provider factory for dependency injection
"""

from app.ai.factory import AIServiceFactory

__all__ = ["AIServiceFactory"]
