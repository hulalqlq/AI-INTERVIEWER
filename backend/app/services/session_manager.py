from typing import Any


# Temporary in-memory storage
sessions: dict[str, dict[str, Any]] = {}


def create_session(
    session_id: str,
    candidate: dict[str, Any],
    curriculum: dict[str, Any] | None = None
):
    sessions[session_id] = {
        "session_id": session_id,
        "candidate": candidate,
        "curriculum": curriculum,

        "history": [],
        "questions_asked": [],
        "answers": [],
        "topics_covered": [],
        "days_covered": [],
        "question_count": 0,

        "current_question": None,
        "current_topic": None,
        "current_day": None,

        "scores": [],
        "done": False
    }

    return sessions[session_id]


def get_session(session_id: str):
    return sessions.get(session_id)


def update_session_after_answer(
    session_id: str,
    answer: str,
    score: int | None = None
):
    session = sessions.get(session_id)

    if session is None:
        return None

    session["answers"].append(answer)

    if score is not None:
        session["scores"].append(score)

    return session


def add_question(
    session_id: str,
    question: str,
    topic: str | None = None,
    day: int | None = None
):
    session = sessions.get(session_id)

    if session is None:
        return None

    session["current_question"] = question
    session["current_topic"] = topic
    session["current_day"] = day

    session["questions_asked"].append(question)

    if topic and topic not in session["topics_covered"]:
        session["topics_covered"].append(topic)

    if day and day not in session["days_covered"]:
        session["days_covered"].append(day)

    session["question_count"] += 1

    return session


def add_history(
    session_id: str,
    question: str,
    answer: str,
    topic: str | None = None,
    day: int | None = None
):
    session = sessions.get(session_id)

    if session is None:
        return None

    session["history"].append({
        "question": question,
        "answer": answer,
        "topic": topic,
        "day": day
    })

    return session


def get_history(session_id: str):
    session = sessions.get(session_id)

    if session is None:
        return []

    return session["history"]


def delete_session(session_id: str):
    sessions.pop(session_id, None)