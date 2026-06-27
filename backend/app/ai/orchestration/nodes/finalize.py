"""
Finalize Node
=============

WHAT IT DOES:
-------------
Generates final session summary when conversation ends.
Calculates overall scores and recommendations.

RESPONSIBILITIES:
-----------------
1. Calculate aggregate scores
2. Estimate IELTS band
3. Generate personalized summary
4. Identify strengths and weaknesses
5. Mark conversation as completed
"""

from datetime import datetime, UTC
import json
import structlog

from app.ai.orchestration.states import ConversationState, ConversationStatus
from app.ai.interfaces.llm_interface import Message
from app.ai.orchestration.prompts import get_summary_prompt
from app.ai.factory import AIServiceFactory

logger = structlog.get_logger()


def estimate_ielts_band(score: float) -> float:
    """Map percentage score to IELTS band estimate."""
    if score >= 90:
        return 8.5
    if score >= 80:
        return 7.5
    if score >= 70:
        return 6.5
    if score >= 60:
        return 5.5
    if score >= 50:
        return 4.5
    return 4.0


def calculate_duration(state: ConversationState) -> int:
    """Calculate session duration in seconds."""
    try:
        start = datetime.fromisoformat(state["created_at"].replace("Z", "+00:00"))
        end = datetime.now(UTC)
        return int((end - start).total_seconds())
    except Exception:
        return 0


def identify_strengths(assessments: list) -> list[str]:
    """Identify user's strengths from assessments."""
    if not assessments:
        return ["Completed the practice session"]

    avg_scores = {
        "Pronunciation": sum(a.pronunciation_score for a in assessments) / len(assessments),
        "Grammar": sum(a.grammar_score for a in assessments) / len(assessments),
        "Vocabulary": sum(a.vocabulary_score for a in assessments) / len(assessments),
        "Fluency": sum(a.fluency_score for a in assessments) / len(assessments),
    }

    # Top 2 skills
    sorted_scores = sorted(avg_scores.items(), key=lambda x: x[1], reverse=True)
    strengths = []

    for skill, score in sorted_scores[:2]:
        if score >= 60:
            strengths.append(f"Good {skill.lower()}")

    return strengths or ["Engaged actively in conversation"]


def identify_weaknesses(assessments: list) -> list[str]:
    """Identify areas for improvement."""
    if not assessments:
        return ["Continue practicing regularly"]

    avg_scores = {
        "Pronunciation": sum(a.pronunciation_score for a in assessments) / len(assessments),
        "Grammar": sum(a.grammar_score for a in assessments) / len(assessments),
        "Vocabulary": sum(a.vocabulary_score for a in assessments) / len(assessments),
        "Fluency": sum(a.fluency_score for a in assessments) / len(assessments),
    }

    # Bottom 2 skills
    sorted_scores = sorted(avg_scores.items(), key=lambda x: x[1])
    weaknesses = []

    for skill, score in sorted_scores[:2]:
        if score < 80:
            weaknesses.append(f"Practice {skill.lower()}")

    return weaknesses or ["Keep challenging yourself with harder topics"]


async def finalize_node(state: ConversationState) -> dict:
    """
    Generate final session summary.
    
    Creates comprehensive summary with scores,
    strengths, areas to improve, and recommendations.
    """
    assessments = state.get("assessment_results", [])
    user_ctx = state["user_context"]

    logger.info(
        "Finalizing conversation",
        session_id=state["session_id"],
        turn_count=state.get("turn_count", 0),
        assessment_count=len(assessments),
    )

    # Calculate aggregate scores
    if assessments:
        avg_pronunciation = sum(a.pronunciation_score for a in assessments) / len(assessments)
        avg_grammar = sum(a.grammar_score for a in assessments) / len(assessments)
        avg_vocabulary = sum(a.vocabulary_score for a in assessments) / len(assessments)
        avg_fluency = sum(a.fluency_score for a in assessments) / len(assessments)
        overall_score = (avg_pronunciation + avg_grammar + avg_vocabulary + avg_fluency) / 4
    else:
        avg_pronunciation = avg_grammar = avg_vocabulary = avg_fluency = overall_score = 75  # Default

    # Estimate IELTS band
    ielts_band = estimate_ielts_band(overall_score)

    # Generate personalized summary using LLM
    summary_text = "Great practice session! Keep up the good work."

    try:
        llm_provider = AIServiceFactory.get_llm_provider()

        avg_scores = {
            "pronunciation": avg_pronunciation,
            "grammar": avg_grammar,
            "vocabulary": avg_vocabulary,
            "fluency": avg_fluency,
        }

        summary_prompt = get_summary_prompt(
            turn_count=state.get("turn_count", 0),
            total_words=state.get("total_words_user", 0),
            avg_scores=avg_scores,
            user_level=user_ctx.current_level,
        )

        response = await llm_provider.generate(
            messages=[
                Message(role="system", content="You are an encouraging English tutor. Respond with valid JSON only."),
                Message(role="user", content=summary_prompt),
            ],
            temperature=0.7,
            max_tokens=300,
        )

        # Parse summary response
        try:
            response_text = response.content.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            summary_data = json.loads(response_text)
            summary_text = summary_data.get("summary_text", summary_text)
        except json.JSONDecodeError:
            pass  # Use default summary

    except Exception as e:
        logger.warning(
            "Failed to generate LLM summary",
            error=str(e),
        )

    # Build final summary
    session_summary = {
        "overall_score": round(overall_score),
        "pronunciation_score": round(avg_pronunciation),
        "grammar_score": round(avg_grammar),
        "vocabulary_score": round(avg_vocabulary),
        "fluency_score": round(avg_fluency),
        "ielts_band_estimate": ielts_band,
        "turn_count": state.get("turn_count", 0),
        "words_spoken": state.get("total_words_user", 0),
        "duration_seconds": calculate_duration(state),
        "summary_text": summary_text,
        "strengths": identify_strengths(assessments),
        "areas_to_improve": identify_weaknesses(assessments),
    }

    logger.info(
        "Conversation finalized",
        session_id=state["session_id"],
        overall_score=session_summary["overall_score"],
        ielts_band=ielts_band,
    )

    return {
        "status": ConversationStatus.COMPLETED,
        "_session_summary": session_summary,
        "updated_at": datetime.now(UTC).isoformat(),
    }
