from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    InterviewRequest,
    InterviewResponse
)

from app.services.session_manager import (
    create_session,
    get_session
)

from app.services.data_loader import load_curriculum

from app.services.interview_planner import (
    select_initial_topic,
    select_next_topic,
    generate_question
)

from app.services.adaptive_engine import (
    choose_next_action,
    should_finish,
    generate_final_feedback
)

from app.services.vector_store import (
    search_curriculum
)

from app.services.llm_evaluator import (
    evaluate_answer_with_ai
)


router = APIRouter()


# ============================================================
# ADAPTIVE QUESTION GENERATOR
# ============================================================

def create_adaptive_question(
    session,
    action,
    evaluation
):
    """
    Create the next question based on:

    - candidate answer
    - AI evaluation
    - current topic
    - curriculum progress
    - RAG context
    """

    current_topic = session.get(
        "current_topic"
    )

    if not current_topic:
        current_topic = "AI engineering"

    weak_area = evaluation.get(
        "weak_area",
        ""
    )

    reason = evaluation.get(
        "reason",
        ""
    )

    # ========================================================
    # CLARIFICATION
    # ========================================================

    if action == "clarify":

        return (
            f"Let's clarify your understanding of "
            f"{current_topic}. "

            f"Can you explain the basic idea in your "
            f"own words and give a simple practical example?"
        )

    # ========================================================
    # FOLLOW-UP
    # ========================================================

    if action == "follow_up":

        if weak_area:

            return (
                f"Let's explore {current_topic} a little deeper. "
                f"You could improve your understanding of "
                f"{weak_area}. "

                f"How would you apply {current_topic} "
                f"in a real-world AI engineering project?"
            )

        return (
            f"Good. Let's go a little deeper into "
            f"{current_topic}. "

            f"How would you apply this concept in a "
            f"real-world AI engineering project?"
        )

    # ========================================================
    # DEEPER
    # ========================================================

    if action == "deeper":

        return (
            f"Good explanation. Now let's go deeper into "
            f"{current_topic}. "

            f"What limitations, trade-offs, or production "
            f"challenges would you consider when using "
            f"this in a real-world AI system?"
        )

    # ========================================================
    # DEFAULT
    # ========================================================

    return (
        f"Let's continue discussing {current_topic}. "

        f"Can you explain another important aspect "
        f"of this topic?"
    )


# ============================================================
# INTERVIEW ENDPOINT
# ============================================================

@router.post(
    "/api/interview",
    response_model=InterviewResponse
)
def interview(
    request: InterviewRequest
):

    # ========================================================
    # FIRST REQUEST
    # ========================================================

    if request.candidate is not None:

        curriculum = load_curriculum()

        session = create_session(
            request.sessionId,
            request.candidate
        )

        # ----------------------------------------------------
        # Save curriculum in session
        # ----------------------------------------------------

        session["curriculum"] = curriculum

        # ----------------------------------------------------
        # Select initial topic
        # ----------------------------------------------------

        topic = select_initial_topic(
            request.candidate,
            curriculum
        )

        # ====================================================
        # NO COMPLETED TOPICS
        # ====================================================

        if topic is None:

            first_question = (
                "Let's begin with your AI engineering "
                "experience. Can you describe one project "
                "you worked on during the cohort?"
            )

            session["current_question"] = (
                first_question
            )

            session["current_topic"] = None

            session["current_day"] = None

        # ====================================================
        # COMPLETED TOPIC FOUND
        # ====================================================

        else:

            question_data = generate_question(
                topic
            )

            first_question = (
                question_data["question"]
            )

            session["current_question"] = (
                first_question
            )

            session["current_topic"] = (
                question_data["topic"]
            )

            session["current_day"] = (
                question_data["day"]
            )

            # ------------------------------------------------
            # Track topic
            # ------------------------------------------------

            if "topics_covered" not in session:

                session["topics_covered"] = []

            session["topics_covered"].append(
                question_data["topic"]
            )

            # ------------------------------------------------
            # Track curriculum day
            # ------------------------------------------------

            if "days_covered" not in session:

                session["days_covered"] = []

            if (
                question_data["day"]
                not in session["days_covered"]
            ):

                session["days_covered"].append(
                    question_data["day"]
                )

        # ====================================================
        # TRACK FIRST QUESTION
        # ====================================================

        if "questions_asked" not in session:

            session["questions_asked"] = []

        session["questions_asked"].append(
            first_question
        )

        session["question_count"] = 1

        # ====================================================
        # INITIAL RAG CONTEXT
        # ====================================================

        current_topic = session.get(
            "current_topic",
            ""
        )

        if current_topic:

            rag_results = search_curriculum(
                current_topic,
                n_results=3
            )

            curriculum_context = ""

            if (
                rag_results
                and rag_results.get("documents")
            ):

                documents = (
                    rag_results["documents"][0]
                )

                curriculum_context = (
                    "\n\n".join(documents)
                )

            session["last_rag_context"] = (
                curriculum_context
            )

        else:

            session["last_rag_context"] = ""

        # ====================================================
        # RETURN FIRST QUESTION
        # ====================================================

        return InterviewResponse(
            reply=first_question,
            done=False,
            feedback=None
        )

    # ========================================================
    # EXISTING SESSION
    # ========================================================

    session = get_session(
        request.sessionId
    )

    if session is None:

        raise HTTPException(
            status_code=404,
            detail="Interview session not found"
        )

    # ========================================================
    # VALIDATE MESSAGE
    # ========================================================

    if (
        request.message is None
        or not request.message.strip()
    ):

        raise HTTPException(
            status_code=400,
            detail="message is required"
        )

    # ========================================================
    # SAVE ANSWER
    # ========================================================

    session["answers"].append(
        request.message
    )

    # ========================================================
    # SAVE HISTORY
    # ========================================================

    session["history"].append({

        "question": session.get(
            "current_question",
            ""
        ),

        "answer": request.message,

        "topic": session.get(
            "current_topic"
        ),

        "day": session.get(
            "current_day"
        )
    })

    # ========================================================
    # GET CURRENT QUESTION
    # ========================================================

    current_question = session.get(
        "current_question",
        ""
    )

    # ========================================================
    # GET RAG CONTEXT
    # ========================================================

    curriculum_context = session.get(
        "last_rag_context",
        ""
    )

    # ========================================================
    # AI ANSWER EVALUATION
    # ========================================================

    evaluation = evaluate_answer_with_ai(

        question=current_question,

        answer=request.message,

        curriculum_context=curriculum_context
    )

    print("================================")
    print("AI EVALUATION:")
    print(evaluation)
    print("================================")

    # ========================================================
    # SAVE EVALUATION
    # ========================================================

    if "evaluations" not in session:

        session["evaluations"] = []

    session["evaluations"].append(
        evaluation
    )

    # ========================================================
    # DECIDE NEXT ACTION
    # ========================================================

    action = choose_next_action(
        evaluation,
        session
    )
    print("ACTION:", action)
    print("QUESTION COUNT:", session.get("question_count"))
    print("DAYS COVERED:", session.get("days_covered"))

    # ========================================================
    # CHECK WHETHER INTERVIEW CAN FINISH
    # ========================================================

    if should_finish(session):

        action = "finish"

    # ========================================================
    # FINISH INTERVIEW
    # ========================================================

    if action == "finish":

        feedback = generate_final_feedback(
            session
        )

        return InterviewResponse(
            reply=(
                "The interview is complete. "
                "Here is your feedback."
            ),

            done=True,

            feedback=feedback
        )

    # ========================================================
    # CURRICULUM
    # ========================================================

    curriculum = session.get(
        "curriculum"
    )

    candidate = session.get(
        "candidate"
    )

    covered_days = session.get(
        "days_covered",
        []
    )

    # ========================================================
    # SELECT NEXT TOPIC
    # ========================================================

    next_topic = None

    # --------------------------------------------------------
    # Move to a new curriculum topic every second question.
    # This helps ensure that multiple curriculum days are
    # covered during the interview.
    # --------------------------------------------------------

    if (
        session["question_count"] % 2 == 0
    ):

        next_topic = select_next_topic(

            candidate,

            curriculum,

            covered_days
        )

    # ========================================================
    # NEW CURRICULUM TOPIC
    # ========================================================

    if next_topic is not None:

        question_data = generate_question(
            next_topic
        )

        next_question = (
            question_data["question"]
        )

        # ----------------------------------------------------
        # Update current topic
        # ----------------------------------------------------

        session["current_topic"] = (
            question_data["topic"]
        )

        # ----------------------------------------------------
        # Update current day
        # ----------------------------------------------------

        session["current_day"] = (
            question_data["day"]
        )

        # ----------------------------------------------------
        # Track topic
        # ----------------------------------------------------

        if "topics_covered" not in session:

            session["topics_covered"] = []

        session["topics_covered"].append(
            question_data["topic"]
        )

        # ----------------------------------------------------
        # Track day
        # ----------------------------------------------------

        if "days_covered" not in session:

            session["days_covered"] = []

        if (
            question_data["day"]
            not in session["days_covered"]
        ):

            session["days_covered"].append(
                question_data["day"]
            )

    # ========================================================
    # SAME TOPIC → RAG + ADAPTIVE QUESTION
    # ========================================================

    else:

        current_topic = session.get(
            "current_topic",
            ""
        )

        # ----------------------------------------------------
        # Build RAG retrieval query
        # ----------------------------------------------------

        retrieval_query = (

            f"Curriculum concepts for "
            f"{current_topic}. "

            f"Focus on "
            f"{evaluation.get('weak_area', '')}. "

            f"Explain concepts, practical applications, "
            f"limitations and production considerations. "

            f"{evaluation.get('reason', '')}"
        )

        # ----------------------------------------------------
        # Retrieve relevant curriculum
        # ----------------------------------------------------

        rag_results = search_curriculum(

            retrieval_query,

            n_results=3
        )

        # ----------------------------------------------------
        # Extract curriculum documents
        # ----------------------------------------------------

        curriculum_context = ""

        if (
            rag_results
            and rag_results.get("documents")
        ):

            documents = (
                rag_results["documents"][0]
            )

            curriculum_context = (
                "\n\n".join(documents)
            )

        # ----------------------------------------------------
        # Save RAG context
        # ----------------------------------------------------

        session["last_rag_context"] = (
            curriculum_context
        )

        # ----------------------------------------------------
        # Generate adaptive question
        # ----------------------------------------------------

        next_question = create_adaptive_question(

            session,

            action,

            evaluation
        )

    # ========================================================
    # SAVE NEXT QUESTION
    # ========================================================

    session["current_question"] = (
        next_question
    )

    session["questions_asked"].append(
        next_question
    )

    session["question_count"] += 1

    print("====================================")
    print("QUESTION COUNT:", session.get("question_count"))
    print("CURRENT TOPIC:", session.get("current_topic"))
    print("CURRENT DAY:", session.get("current_day"))
    print("CURRENT QUESTION:", session.get("current_question"))
    print("ACTION:", action)
    print("EVALUATION:", evaluation)
    print("====================================")

    # ========================================================
    # RETURN NEXT QUESTION
    # ========================================================


    return InterviewResponse(

        reply=next_question,

        done=False,

        feedback=None
    )
from app.services.vector_store import ensure_index_built

# Inside the interview() function, before using search_curriculum:
ensure_index_built()  # This ensures the index exists before searching