from typing import Dict, Any


MIN_QUESTIONS = 8
MIN_DAYS = 4


def evaluate_answer(answer: str) -> Dict[str, Any]:
    """
    Temporary rule-based evaluator.

    We will replace this with an AI evaluator later.
    """

    answer = answer.strip()

    if not answer:
        return {
            "score": 0,
            "level": "weak",
            "reason": "No answer provided."
        }

    word_count = len(answer.split())

    if word_count < 20:
        return {
            "score": 4,
            "level": "weak",
            "reason": "The answer is too brief."
        }

    if word_count < 50:
        return {
            "score": 6,
            "level": "acceptable",
            "reason": "The answer shows basic understanding."
        }

    if word_count < 100:
        return {
            "score": 8,
            "level": "strong",
            "reason": "The answer demonstrates reasonable understanding."
        }

    return {
        "score": 9,
        "level": "excellent",
        "reason": "The answer provides substantial technical explanation."
    }


def should_finish(session: Dict[str, Any]) -> bool:
    """
    Interview can finish only after:
    - at least 8 questions
    - at least 4 curriculum days
    """

    question_count = session.get("question_count", 0)
    days_covered = set(session.get("days_covered", []))

    return (
        question_count >= MIN_QUESTIONS
        and len(days_covered) >= MIN_DAYS
    )


def choose_next_action(
    evaluation: Dict[str, Any],
    session: Dict[str, Any]
) -> str:

    if should_finish(session):
        return "finish"

    level = evaluation["level"]

    if level == "weak":
        return "clarify"

    if level == "acceptable":
        return "follow_up"

    return "deeper"

def generate_adaptive_question(
    action: str,
    topic: str,
    day: int,
    previous_question: str,
    previous_answer: str,
    weak_area: str = None
) -> str:

    if action == "clarify":
        return (
            f"Let's clarify your understanding of {topic}. "
            f"Can you explain the basic idea in your own words "
            f"and give a simple example?"
        )

    if action == "follow_up":

        if weak_area:
            return (
                f"You mentioned {weak_area}. "
                f"Can you explain how you would handle this "
                f"in a real-world {topic} system?"
            )

        return (
            f"That's a good start. "
            f"Can you explain how {topic} would be "
            f"implemented in a real-world AI application?"
        )

    if action == "deeper":
        return (
            f"Let's go deeper into {topic}. "
            f"What trade-offs or limitations would you "
            f"consider when designing this system?"
        )

    return (
        f"Let's continue exploring {topic}. "
        f"What is another important consideration "
        f"when using it in an AI system?"
    )
def generate_final_feedback(session):
    """
    Generate final interview feedback from all evaluations.
    """

    evaluations = session.get("evaluations", [])

    if not evaluations:
        return {
            "summary": "The interview was completed.",
            "strengths": [
                "The candidate completed the interview."
            ],
            "gaps": [
                "No detailed evaluation data was available."
            ],
            "next": [
                "Continue practicing technical concepts."
            ]
        }

    scores = [
        evaluation.get("score", 0)
        for evaluation in evaluations
    ]

    average_score = sum(scores) / len(scores)

    strong_count = sum(
        1
        for evaluation in evaluations
        if evaluation.get("level") in ["strong", "excellent"]
    )

    weak_count = sum(
        1
        for evaluation in evaluations
        if evaluation.get("level") == "weak"
    )

    # -----------------------------
    # Overall summary
    # -----------------------------

    if average_score >= 8:
        performance = "strong"
    elif average_score >= 6:
        performance = "moderate"
    else:
        performance = "developing"

    summary = (
        f"The candidate completed the interview with an "
        f"average score of {average_score:.1f}/10. "
        f"Overall performance was {performance}. "
        f"The candidate demonstrated strong understanding "
        f"in {strong_count} evaluated responses."
    )

    # -----------------------------
    # Strengths
    # -----------------------------

    strengths = []

    if strong_count > 0:
        strengths.append(
            "Demonstrated good understanding of technical concepts."
        )

    if average_score >= 7:
        strengths.append(
            "Provided reasonably detailed technical explanations."
        )

    if len(session.get("days_covered", [])) >= 4:
        strengths.append(
            "Demonstrated knowledge across multiple curriculum areas."
        )

    if not strengths:
        strengths.append(
            "Participated consistently throughout the interview."
        )

    # -----------------------------
    # Gaps
    # -----------------------------

    gaps = []

    if weak_count > 0:
        gaps.append(
            "Some answers lacked sufficient technical depth."
        )

    if average_score < 7:
        gaps.append(
            "Technical explanations can be improved with more detail."
        )

    if not gaps:
        gaps.append(
            "Continue developing deeper production-level understanding."
        )

    # -----------------------------
    # Next steps
    # -----------------------------

    next_steps = [
        "Review the concepts covered during the interview.",
        "Practice explaining technical concepts using real-world examples.",
        "Work on providing concise but technically detailed answers."
    ]

    return {
        "summary": summary,
        "strengths": strengths,
        "gaps": gaps,
        "next": next_steps
    }