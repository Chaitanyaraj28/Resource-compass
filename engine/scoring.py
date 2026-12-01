"""Weighted, explainable recommendation scoring."""

from __future__ import annotations

from engine.topic_matcher import topic_relevance


LEVEL_ORDER = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}


def level_suitability(resource_level: str, learner_level: str) -> float:
    if resource_level == learner_level:
        return 1.0
    gap = abs(LEVEL_ORDER.get(resource_level, 0) - LEVEL_ORDER.get(learner_level, 0))
    if gap == 1:
        return 0.45 if LEVEL_ORDER.get(resource_level, 0) > LEVEL_ORDER.get(learner_level, 0) else 0.65
    return 0.1


def goal_compatibility(resource_goal: str, learner_goal: str) -> float:
    if resource_goal == learner_goal:
        return 1.0
    compatible = {
        frozenset({"Understand Concepts", "Revision"}): 0.45,
        frozenset({"Practice", "Revision"}): 0.35,
        frozenset({"Understand Concepts", "Reference"}): 0.3,
    }
    return compatible.get(frozenset({resource_goal, learner_goal}), 0.0)


def format_preference(resource_type: str, preference: str | None) -> float:
    if not preference or preference == "Any format":
        return 1.0
    return 1.0 if resource_type.casefold() == preference.casefold() else 0.0


def feedback_signal(resource: dict) -> float:
    count = int(resource.get("rating_count") or 0)
    rating = float(resource.get("average_rating") or 0)
    # Neutral default prevents unrated books from appearing artificially poor.
    return rating / 5 if count else 0.6


def score_resource(resource: dict, topic: str, level: str, goal: str, format_choice: str | None = None) -> dict:
    topic_score, topic_reason = topic_relevance(topic, resource)
    level_score = level_suitability(resource.get("level", ""), level)
    goal_score = goal_compatibility(resource.get("goal", ""), goal)
    format_score = format_preference(resource.get("resource_type", ""), format_choice)
    rating_score = feedback_signal(resource)
    score = 40 * topic_score + 25 * level_score + 20 * goal_score + 10 * format_score + 5 * rating_score
    return {
        "match_score": round(score),
        "components": {
            "topic": topic_score,
            "level": level_score,
            "goal": goal_score,
            "format": format_score,
            "feedback": rating_score,
        },
        "topic_reason": topic_reason,
    }
