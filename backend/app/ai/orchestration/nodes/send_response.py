"""
Send Response Node
==================

WHAT IT DOES:
-------------
Packages the response with feedback for delivery.
Prepares data for WebSocket or HTTP response.

RESPONSIBILITIES:
-----------------
1. Package response text and audio
2. Include assessment feedback if available
3. Clear current turn data
4. Update conversation status
"""

from datetime import datetime, UTC
import structlog

from app.ai.orchestration.states import ConversationState, ConversationStatus, PendingFeedback

logger = structlog.get_logger()


def generate_text_feedback(assessment) -> str:
    """Generate human-readable feedback text from assessment."""
    feedback_parts = []

    # Grammar feedback
    if assessment.grammar_errors:
        error = assessment.grammar_errors[0]
        original = error.get("original", "")
        corrected = error.get("corrected", "")
        if original and corrected:
            feedback_parts.append(f"Grammar tip: '{original}' → '{corrected}'")

    # Vocabulary encouragement
    if assessment.advanced_words_used:
        words = assessment.advanced_words_used[:2]
        feedback_parts.append(f"Great use of: {', '.join(words)}")

    # Fluency note
    if assessment.filler_words:
        total_fillers = sum(assessment.filler_words.values())
        if total_fillers > 3:
            feedback_parts.append("Try reducing filler words like 'um' and 'uh'")

    return " | ".join(feedback_parts) if feedback_parts else ""


def generate_suggestions(assessment) -> list[str]:
    """Generate improvement suggestions based on assessment."""
    suggestions = []

    # Find lowest score
    scores = [
        ("grammar", assessment.grammar_score),
        ("vocabulary", assessment.vocabulary_score),
        ("fluency", assessment.fluency_score),
    ]

    # Filter out zero scores (not assessed)
    valid_scores = [(name, score) for name, score in scores if score > 0]

    if valid_scores:
        lowest = min(valid_scores, key=lambda x: x[1])

        if lowest[0] == "grammar" and lowest[1] < 70:
            suggestions.append("Review grammar rules for subject-verb agreement")
        elif lowest[0] == "vocabulary" and lowest[1] < 70:
            suggestions.append("Try using more varied vocabulary")
        elif lowest[0] == "fluency" and lowest[1] < 70:
            suggestions.append("Practice speaking more smoothly without pauses")

    return suggestions


async def send_response_node(state: ConversationState) -> dict:
    """
    Package response for delivery.
    
    Combines response text, audio, and feedback into
    a structured package for the client.
    """
    response_text = state.get("current_response", "")
    response_audio = state.get("current_response_audio")
    assessments = state.get("assessment_results", [])

    # Prepare feedback from latest assessment
    pending_feedback = []
    feedback_data = None

    if assessments:
        latest_assessment = assessments[-1]

        # Generate feedback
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

        # Structure for API response
        feedback_data = {
            "pronunciation": latest_assessment.pronunciation_score,
            "grammar": latest_assessment.grammar_score,
            "vocabulary": latest_assessment.vocabulary_score,
            "fluency": latest_assessment.fluency_score,
            "text_feedback": text_feedback,
            "suggestions": suggestions,
            "grammar_errors": latest_assessment.grammar_errors[:3],  # Top 3
            "vocabulary_suggestions": latest_assessment.suggested_upgrades[:3],
        }

    # Package for delivery
    response_package = {
        "text": response_text,
        "audio": response_audio,
        "feedback": feedback_data,
        "turn_count": state.get("turn_count", 0),
    }

    logger.info(
        "Response packaged",
        session_id=state["session_id"],
        has_audio=response_audio is not None,
        has_feedback=feedback_data is not None,
    )

    # Clear current turn data, ready for next input
    return {
        "current_user_input": None,
        "current_audio_data": None,
        "current_response": None,
        "current_response_audio": None,
        "pending_feedback": pending_feedback,
        "status": ConversationStatus.WAITING_USER,
        "updated_at": datetime.now(UTC).isoformat(),
        # Package for external delivery (defined in ConversationState)
        "response_package": response_package,
    }
