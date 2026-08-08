from typing import Dict, Any


def evaluate_answer(
    answer: str,
    question: str,
    topic: str,
    curriculum_context: str = ""
) -> Dict[str, Any]:

    answer = answer.strip()

    if not answer:
        return {
            "score": 0,
            "technical_accuracy": 0,
            "depth": 0,
            "practical_understanding": 0,
            "is_correct": False,
            "weak_area": "No answer provided",
            "follow_up_needed": True
        }

    word_count = len(answer.split())

    # Temporary baseline evaluator.
    # This will later be replaced by an LLM.

    if word_count < 20:
        return {
            "score": 4,
            "technical_accuracy": 4,
            "depth": 3,
            "practical_understanding": 3,
            "is_correct": False,
            "weak_area": "Insufficient explanation",
            "follow_up_needed": True
        }

    if word_count < 50:
        return {
            "score": 6,
            "technical_accuracy": 6,
            "depth": 5,
            "practical_understanding": 5,
            "is_correct": True,
            "weak_area": "Technical depth",
            "follow_up_needed": True
        }

    if word_count < 100:
        return {
            "score": 8,
            "technical_accuracy": 8,
            "depth": 7,
            "practical_understanding": 7,
            "is_correct": True,
            "weak_area": None,
            "follow_up_needed": False
        }

    return {
        "score": 9,
        "technical_accuracy": 9,
        "depth": 9,
        "practical_understanding": 8,
        "is_correct": True,
        "weak_area": None,
        "follow_up_needed": False
    }