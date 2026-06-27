"""
Assess Speech Node
==================

WHAT IT DOES:
-------------
Assesses user's speech for quality metrics.
Runs in parallel with response generation.

RESPONSIBILITIES:
-----------------
1. Analyze grammar and vocabulary
2. Calculate fluency metrics
3. Generate assessment scores
4. Create feedback suggestions

NOTE: Pronunciation assessment requires audio analysis
which is a future enhancement. Currently focuses on
text-based grammar and vocabulary assessment.
"""

from datetime import datetime, UTC
import structlog
import json

from app.ai.orchestration.states import ConversationState, AssessmentResult, UserLevel
from app.ai.interfaces.llm_interface import Message
from app.ai.orchestration.prompts import get_assessment_prompt
from app.ai.factory import AIServiceFactory

logger = structlog.get_logger()


async def assess_speech_node(state: ConversationState) -> dict:
    """
    Assess user's speech quality.
    
    Uses LLM to analyze grammar, vocabulary, and fluency.
    Generates scores and feedback suggestions.
    """
    pending = state.get("pending_assessments", [])
    if not pending:
        return {}  # Nothing to assess

    message_id = pending[-1]  # Assess most recent
    user_input = state.get("current_user_input", "")
    user_ctx = state["user_context"]

    if not user_input or len(user_input.split()) < 3:
        # Skip assessment for very short inputs
        return {
            "pending_assessments": [],
        }

    try:
        llm_provider = AIServiceFactory.get_llm_provider()

        # Generate assessment prompt
        assessment_prompt = get_assessment_prompt(user_input, user_ctx.current_level)

        logger.debug(
            "Assessing user speech",
            session_id=state["session_id"],
            message_id=message_id,
            input_length=len(user_input),
        )

        # Get assessment from LLM
        response = await llm_provider.generate(
            messages=[
                Message(role="system", content="You are an English language assessment expert. Respond only with valid JSON."),
                Message(role="user", content=assessment_prompt),
            ],
            temperature=0.3,  # Lower temperature for consistent assessment
            max_tokens=500,
        )

        # Parse assessment response
        try:
            # Try to extract JSON from response
            response_text = response.content.strip()
            
            # Handle markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            assessment_data = json.loads(response_text)
        except json.JSONDecodeError:
            # If JSON parsing fails, use default scores
            logger.warning(
                "Failed to parse assessment JSON",
                session_id=state["session_id"],
                response=response.content[:200],
            )
            assessment_data = {
                "grammar": {"score": 75, "errors": []},
                "vocabulary": {"score": 70, "level": user_ctx.current_level.value, "advanced_words": [], "suggestions": []},
                "fluency": {"score": 75, "filler_words": {}, "sentence_variety": "medium"},
            }

        # Build assessment result
        grammar_data = assessment_data.get("grammar", {})
        vocabulary_data = assessment_data.get("vocabulary", {})
        fluency_data = assessment_data.get("fluency", {})

        assessment = AssessmentResult(
            message_id=message_id,

            # Grammar
            grammar_score=grammar_data.get("score", 75),
            grammar_errors=grammar_data.get("errors", []),

            # Vocabulary
            vocabulary_score=vocabulary_data.get("score", 70),
            vocabulary_level=vocabulary_data.get("level", user_ctx.current_level.value),
            advanced_words_used=vocabulary_data.get("advanced_words", []),
            suggested_upgrades=vocabulary_data.get("suggestions", []),

            # Fluency
            fluency_score=fluency_data.get("score", 75),
            words_per_minute=len(user_input.split()) * 6,  # Estimate based on typical speaking rate
            filler_words=fluency_data.get("filler_words", {}),

            # Pronunciation (placeholder - requires audio analysis)
            pronunciation_score=80,  # Default for text-only assessment
            pronunciation_issues=[],
        )

        # Remove from pending, add to results
        new_pending = [p for p in pending if p != message_id]

        logger.info(
            "Speech assessed",
            session_id=state["session_id"],
            message_id=message_id,
            grammar_score=assessment.grammar_score,
            vocabulary_score=assessment.vocabulary_score,
            fluency_score=assessment.fluency_score,
        )

        return {
            "pending_assessments": new_pending,
            "assessment_results": state.get("assessment_results", []) + [assessment],
            "updated_at": datetime.now(UTC).isoformat(),
        }

    except Exception as e:
        logger.error(
            "Speech assessment failed",
            session_id=state["session_id"],
            error=str(e),
        )
        # Don't fail the conversation if assessment fails
        return {
            "pending_assessments": [],
        }
