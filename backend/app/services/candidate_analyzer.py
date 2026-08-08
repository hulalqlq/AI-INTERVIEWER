from typing import Dict, List, Any


def get_completed_missions(
    candidate: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Return missions successfully completed
    by the candidate.
    """

    missions = candidate.get("missions", [])

    return [
        mission
        for mission in missions
        if mission.get("passed") is True
    ]


def get_skipped_missions(
    candidate: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Return missions explicitly skipped
    by the candidate.
    """

    missions = candidate.get("missions", [])

    return [
        mission
        for mission in missions
        if mission.get("skipped") is True
    ]


def get_failed_missions(
    candidate: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Return missions that were attempted
    but not successfully completed.
    """

    missions = candidate.get("missions", [])

    return [
        mission
        for mission in missions
        if mission.get("passed") is False
    ]


def get_attempt_count(
    mission: Dict[str, Any]
) -> int:
    """
    Safely extract the number of attempts.
    """

    attempts = mission.get("attempts", 1)

    if isinstance(attempts, int):
        return attempts

    return 1


def analyze_candidate(
    candidate: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Analyze a candidate's learning history.

    The result is later used by the AI interviewer
    to personalize questions.
    """

    completed = get_completed_missions(candidate)
    skipped = get_skipped_missions(candidate)
    failed = get_failed_missions(candidate)

    strong_topics = []
    moderate_topics = []
    weak_topics = []
    skipped_topics = []

    # -----------------------------------------
    # Completed missions
    # -----------------------------------------

    for mission in completed:

        topic = (
            mission.get("title")
            or mission.get("topic")
            or mission.get("name")
        )

        if not topic:
            topic = f"Day {mission.get('day')}"

        attempts = get_attempt_count(mission)

        if attempts == 1:
            strong_topics.append(topic)

        elif attempts <= 3:
            moderate_topics.append(topic)

        else:
            weak_topics.append(topic)

    # -----------------------------------------
    # Failed missions
    # -----------------------------------------

    for mission in failed:

        topic = (
            mission.get("title")
            or mission.get("topic")
            or mission.get("name")
        )

        if not topic:
            topic = f"Day {mission.get('day')}"

        if topic not in weak_topics:
            weak_topics.append(topic)

    # -----------------------------------------
    # Skipped missions
    # -----------------------------------------

    for mission in skipped:

        topic = (
            mission.get("title")
            or mission.get("topic")
            or mission.get("name")
        )

        if not topic:
            topic = f"Day {mission.get('day')}"

        skipped_topics.append(topic)

    # -----------------------------------------
    # Candidate profile
    # -----------------------------------------

    member = candidate.get("member", {})
    signals = candidate.get("signals", {})

    profile = {
        "id": member.get("id"),
        "name": member.get("name"),
        "jobRole": member.get("jobRole"),
        "yearsExperience": member.get(
            "yearsExperience"
        ),
        "education": member.get("education"),
        "status": member.get("status"),

        "commitDays": signals.get(
            "commitDays", 0
        ),

        "missionsCompleted": signals.get(
            "missionsCompleted", 0
        ),

        "missionsFirstTry": signals.get(
            "missionsFirstTry", 0
        )
    }

    return {
        "profile": profile,

        "strong_topics": strong_topics,

        "moderate_topics": moderate_topics,

        "weak_topics": weak_topics,

        "skipped_topics": skipped_topics,

        "completed_count": len(completed),

        "failed_count": len(failed),

        "skipped_count": len(skipped)
    }