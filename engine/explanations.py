"""Plain-language explanation generation for each recommendation."""


def build_explanation(resource: dict, score_data: dict, desired_level: str, desired_goal: str) -> str:
    parts = [score_data["topic_reason"]]
    components = score_data["components"]
    if components["level"] == 1:
        parts.append(f"Level matches your {desired_level.lower()} preference.")
    elif components["level"] >= 0.45:
        parts.append(f"Its {resource['level'].lower()} level is close to your preference.")
    if components["goal"] == 1:
        parts.append(f"It directly supports {desired_goal.lower()}.")
    if resource.get("rating_count"):
        parts.append(f"Student rating: {resource['average_rating']}/5.")
    return " ".join(parts)
