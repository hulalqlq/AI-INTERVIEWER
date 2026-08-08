from typing import Any


# ============================================================
# MISSION HELPERS
# ============================================================

def get_completed_missions(candidate: dict):
    """
    Return missions that the candidate actually passed.
    Supports both the hackathon format and the simplified
    testing format.
    """

    # Official / hackathon format
    missions = candidate.get("missions", [])

    if missions:
        return [
            mission
            for mission in missions
            if mission.get("passed") is True
        ]

    # Simplified testing format
    completed = candidate.get("completed_missions", [])

    return completed


def get_skipped_missions(candidate: dict):
    """
    Return missions explicitly skipped by the candidate.
    """

    missions = candidate.get("missions", [])

    if missions:
        return [
            mission
            for mission in missions
            if mission.get("skipped") is True
        ]

    return candidate.get("skipped_missions", [])


def get_failed_missions(candidate: dict):
    """
    Return missions that were attempted but not passed.
    """

    missions = candidate.get("missions", [])

    if missions:
        return [
            mission
            for mission in missions
            if mission.get("passed") is False
        ]

    return candidate.get("failed_missions", [])


# ============================================================
# CANDIDATE PROFILE
# ============================================================

def get_candidate_profile(candidate: dict):
    """
    Extract the candidate's basic profile.

    Supports both the official candidate structure and
    simplified testing data.
    """

    member = candidate.get("member", {})
    signals = candidate.get("signals", {})

    return {
        "id": member.get(
            "id",
            candidate.get("id")
        ),

        "name": member.get(
            "name",
            candidate.get("name")
        ),

        "jobRole": member.get(
            "jobRole",
            candidate.get("role")
        ),

        "yearsExperience": member.get(
            "yearsExperience",
            candidate.get("experience")
        ),

        "education": member.get(
            "education",
            candidate.get("education")
        ),

        "status": member.get(
            "status",
            candidate.get("status")
        ),

        "commitDays": signals.get(
            "commitDays",
            0
        ),

        "missionsCompleted": signals.get(
            "missionsCompleted",
            len(get_completed_missions(candidate))
        ),

        "missionsFirstTry": signals.get(
            "missionsFirstTry",
            0
        ),
    }


# ============================================================
# CURRICULUM HELPERS
# ============================================================

def get_curriculum_day(
    curriculum: dict,
    day_number: int
):
    """
    Find a specific curriculum day.
    """

    for day in curriculum.get("days", []):

        if day.get("day") == day_number:
            return day

    return None


# ============================================================
# BUILD CANDIDATE TOPICS
# ============================================================

def build_candidate_topics(
    candidate: dict,
    curriculum: dict
):
    """
    Combine candidate mission data with the official curriculum.

    Completed missions are treated as interview topics.

    Also supports simplified completed_missions data used
    during local testing.
    """

    completed = get_completed_missions(candidate)

    topics = []

    # --------------------------------------------------------
    # CASE 1:
    # Candidate has completed missions
    # --------------------------------------------------------

    for mission in completed:

        # --------------------------------------------
        # Mission may be an integer day number
        # --------------------------------------------

        if isinstance(mission, int):

            day_number = mission

            curriculum_day = get_curriculum_day(
                curriculum,
                day_number
            )

            if curriculum_day is None:
                continue

            topics.append({
                "day": day_number,
                "title": curriculum_day.get(
                    "title",
                    f"Day {day_number}"
                ),
                "type": curriculum_day.get(
                    "type"
                ),
                "tools": curriculum_day.get(
                    "tools",
                    []
                ),
                "objectives": curriculum_day.get(
                    "objectives",
                    []
                ),
                "attempts": 1
            })

            continue

        # --------------------------------------------
        # Mission is a dictionary
        # --------------------------------------------

        day_number = mission.get("day")

        if day_number is None:
            continue

        curriculum_day = get_curriculum_day(
            curriculum,
            day_number
        )

        if curriculum_day is None:
            continue

        topics.append({
            "day": day_number,

            "title": curriculum_day.get(
                "title",
                mission.get(
                    "title",
                    f"Day {day_number}"
                )
            ),

            "type": curriculum_day.get(
                "type",
                mission.get("type")
            ),

            "tools": curriculum_day.get(
                "tools",
                mission.get("tools", [])
            ),

            "objectives": curriculum_day.get(
                "objectives",
                mission.get("objectives", [])
            ),

            "attempts": mission.get(
                "attempts",
                1
            )
        })

    # --------------------------------------------------------
    # CASE 2:
    # No completed missions supplied
    #
    # For local testing we use the curriculum itself so
    # the adaptive interview can still be tested.
    # --------------------------------------------------------

    if not topics:

        for day in curriculum.get("days", []):

            topics.append({
                "day": day.get("day"),

                "title": day.get(
                    "title",
                    f"Day {day.get('day')}"
                ),

                "type": day.get(
                    "type"
                ),

                "tools": day.get(
                    "tools",
                    []
                ),

                "objectives": day.get(
                    "objectives",
                    []
                ),

                "attempts": 1
            })

    return topics


# ============================================================
# INITIAL TOPIC
# ============================================================

def select_initial_topic(
    candidate: dict,
    curriculum: dict
):
    """
    Select the first topic for the interview.

    Preference:
    1. Completed topic with higher attempts
    2. Otherwise first available curriculum topic
    """

    topics = build_candidate_topics(
        candidate,
        curriculum
    )

    if not topics:
        return None

    topics.sort(
        key=lambda topic: topic.get(
            "attempts",
            1
        ),
        reverse=True
    )

    return topics[0]


# ============================================================
# QUESTION GENERATION
# ============================================================

def generate_question(
    topic: dict
):
    """
    Generate the first question for a topic.
    """

    if not topic:

        return {
            "question": (
                "Let's begin with your AI engineering "
                "experience. Can you describe one project "
                "you worked on during the cohort?"
            ),
            "day": None,
            "topic": None
        }

    title = topic.get(
        "title",
        "AI Engineering"
    )

    day = topic.get(
        "day"
    )

    objectives = topic.get(
        "objectives",
        []
    )

    if objectives:

        objective = objectives[0]

    else:

        objective = (
            f"Explain the main concepts behind {title}"
        )

    question = (
        f"Let's discuss Day {day}: {title}. "
        f"One of the learning objectives was: "
        f"{objective}. "
        f"Can you explain how you approached this "
        f"in your project and why it matters in a "
        f"real-world AI system?"
    )

    return {
        "question": question,
        "day": day,
        "topic": title
    }


# ============================================================
# NEXT TOPIC
# ============================================================

def select_next_topic(
    candidate: dict,
    curriculum: dict,
    covered_days: list
):
    """
    Select the next curriculum topic.

    Preference:
    1. Topic from an uncovered day
    2. If all days are covered, cycle through curriculum
    """

    topics = build_candidate_topics(
        candidate,
        curriculum
    )

    if not topics:
        return None

    # --------------------------------------------------------
    # First find an uncovered day
    # --------------------------------------------------------

    for topic in topics:

        if topic.get("day") not in covered_days:

            return topic

    # --------------------------------------------------------
    # If all topics have been covered,
    # cycle through them again.
    # --------------------------------------------------------

    return topics[0]