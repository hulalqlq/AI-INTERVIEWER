import os
import json
from typing import Dict, Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def evaluate_answer_with_ai(
    question: str,
    answer: str,
    curriculum_context: str = ""
) -> Dict[str, Any]:
    """
    Evaluate a candidate's answer using an LLM.

    If the API is unavailable, return a safe
    rule-based fallback so the interview continues.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    # --------------------------------------------------
    # FALLBACK IF API KEY IS NOT AVAILABLE
    # --------------------------------------------------

    if not api_key:
        return fallback_evaluation(answer)

    try:

        client = OpenAI(
            api_key=api_key
        )

        prompt = f"""
You are a senior technical interviewer.

Evaluate the candidate's answer.

Question:
{question}

Candidate Answer:
{answer}

Relevant Curriculum:
{curriculum_context}

Return ONLY valid JSON in this exact structure:

{{
    "score": 0,
    "technical_accuracy": 0,
    "depth": 0,
    "practical_understanding": 0,
    "is_correct": false,
    "weak_area": "",
    "follow_up_needed": false,
    "reason": ""
}}

Scores must be between 0 and 10.

Evaluate:
- technical accuracy
- depth of explanation
- practical understanding
- correctness
- areas that need improvement
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert technical interviewer. "
                        "Return only valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        content = response.choices[0].message.content

        result = json.loads(content)

        return result

    except Exception as error:

        print(
            "AI evaluation failed. "
            "Using fallback evaluator."
        )

        print(error)

        return fallback_evaluation(answer)


# --------------------------------------------------
# FALLBACK EVALUATOR
# --------------------------------------------------

def fallback_evaluation(
    answer: str
) -> Dict[str, Any]:
    """
    Simple evaluator used when the AI API
    is unavailable or has no credits.
    """

    answer = answer.strip()

    if not answer:

        return {
            "score": 0,
            "technical_accuracy": 0,
            "depth": 0,
            "practical_understanding": 0,
            "is_correct": False,
            "weak_area": "basic understanding",
            "follow_up_needed": True,
            "reason": "No answer provided.",
            "level": "weak"
        }

    word_count = len(answer.split())

    if word_count < 20:

        return {
            "score": 4,
            "technical_accuracy": 4,
            "depth": 3,
            "practical_understanding": 3,
            "is_correct": False,
            "weak_area": "explanation depth",
            "follow_up_needed": True,
            "reason": "The answer is too brief.",
            "level": "weak"
        }

    if word_count < 50:

        return {
            "score": 6,
            "technical_accuracy": 6,
            "depth": 5,
            "practical_understanding": 5,
            "is_correct": True,
            "weak_area": "technical depth",
            "follow_up_needed": True,
            "reason": "The answer shows basic understanding.",
            "level": "acceptable"
        }

    if word_count < 100:

        return {
            "score": 8,
            "technical_accuracy": 8,
            "depth": 7,
            "practical_understanding": 7,
            "is_correct": True,
            "weak_area": "",
            "follow_up_needed": False,
            "reason": (
                "The answer demonstrates "
                "reasonable technical understanding."
            ),
            "level": "strong"
        }

    return {
        "score": 9,
        "technical_accuracy": 9,
        "depth": 9,
        "practical_understanding": 8,
        "is_correct": True,
        "weak_area": "",
        "follow_up_needed": False,
        "reason": (
            "The answer provides a substantial "
            "technical explanation."
        ),
        "level": "excellent"
    }