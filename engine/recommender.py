"""Rank catalogue records using the Resource Compass 2.0 scoring formula."""

from __future__ import annotations

from engine.explanations import build_explanation
from engine.scoring import score_resource


def recommend_resources(
    resources: list[dict], topic: str, level: str, goal: str, format_choice: str | None = None, limit: int = 5
) -> list[dict]:
    ranked = []
    for resource in resources:
        score_data = score_resource(resource, topic, level, goal, format_choice)
        # Do not present unrelated items as recommendations merely to fill the list.
        if score_data["components"]["topic"] < 0.42:
            continue
        recommendation = dict(resource)
        recommendation.update(score_data)
        recommendation["explanation"] = build_explanation(recommendation, score_data, level, goal)
        ranked.append(recommendation)
    return sorted(ranked, key=lambda item: (item["match_score"], item.get("average_rating", 0)), reverse=True)[:limit]
