from typing import Dict, List, Any


def curriculum_to_documents(
    curriculum: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Convert curriculum days into searchable documents.
    """

    documents = []

    days = curriculum.get("days", [])

    for day in days:

        day_number = day.get("day")
        title = day.get("title", "")
        day_type = day.get("type", "")
        tools = day.get("tools", [])
        objectives = day.get("objectives", [])

        tools_text = ", ".join(
            str(tool) for tool in tools
        )

        objectives_text = "\n".join(
            f"- {objective}"
            for objective in objectives
        )

        text = f"""
Day: {day_number}

Topic: {title}

Type: {day_type}

Tools:
{tools_text}

Learning Objectives:
{objectives_text}
""".strip()

        documents.append({
            "text": text,
            "metadata": {
                "day": day_number,
                "title": title,
                "type": day_type
            }
        })

    return documents