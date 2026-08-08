from typing import Dict, Any, Optional


def generate_adaptive_question(
    topic: str,
    day: Optional[int],
    action: str,
    previous_question: str = "",
    previous_answer: str = "",
    weak_area: Optional[str] = None,
    curriculum_context: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generate the next interview question based on
    the candidate's previous answer.

    Actions:
        clarify   -> candidate needs simpler explanation
        follow_up -> candidate has basic understanding
        deeper    -> candidate demonstrated strong understanding
        finish    -> interview should end
    """

    # --------------------------------------------------
    # FINISH
    # --------------------------------------------------

    if action == "finish":
        return {
            "question": None,
            "day": day,
            "topic": topic,
            "action": "finish",
        }

    # --------------------------------------------------
    # CLARIFY
    # --------------------------------------------------

    if action == "clarify":

        question = (
            f"Let's clarify your understanding of {topic}. "
            f"Can you explain the basic concept in your own words "
            f"and give a simple practical example?"
        )

    # --------------------------------------------------
    # FOLLOW-UP
    # --------------------------------------------------

    elif action == "follow_up":

        if weak_area:

            question = (
                f"You have a basic understanding of {topic}. "
                f"Let's explore the area of {weak_area}. "
                f"How would you handle this in a real-world "
                f"AI engineering project?"
            )

        else:

            question = (
                f"Good. Let's go a little deeper into {topic}. "
                f"How would you apply this concept in a "
                f"real-world AI engineering project?"
            )

    # --------------------------------------------------
    # DEEPER
    # --------------------------------------------------

    elif action == "deeper":

        question = (
            f"Let's go deeper into {topic}. "
            f"What are the main trade-offs, limitations, "
            f"or design considerations you would consider "
            f"when implementing this in a production AI system?"
        )

    # --------------------------------------------------
    # DEFAULT
    # --------------------------------------------------

    else:

        question = (
            f"Let's continue exploring {topic}. "
            f"Can you explain another important aspect of "
            f"this concept and how it is used in AI systems?"
        )

    return {
        "question": question,
        "day": day,
        "topic": topic,
        "action": action,
    }