"""Flexible but conservative topic-matching utilities."""

from __future__ import annotations

import re


TOPIC_ALIASES = {
    "dsa": "Data Structures",
    "data structures and algorithms": "Data Structures",
    "algorithms": "Data Structures",
    "database": "DBMS",
    "databases": "DBMS",
    "db": "DBMS",
    "networking": "Computer Networks",
    "networks": "Computer Networks",
    "os": "Operating Systems",
    "ai": "Artificial Intelligence",
    "ml": "Artificial Intelligence",
    "machine learning": "Artificial Intelligence",
    "js": "JavaScript",
}

RELATED_TOPICS = {
    frozenset({"Data Structures", "Programming"}),
    frozenset({"Artificial Intelligence", "Python"}),
    frozenset({"Web Development", "JavaScript"}),
    frozenset({"Cloud Computing", "System Design"}),
    frozenset({"DBMS", "System Design"}),
}


def normalise_topic(topic: str) -> str:
    cleaned = " ".join(topic.strip().split())
    return TOPIC_ALIASES.get(cleaned.lower(), cleaned)


def _tokens(value: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9+#]+", value.lower()) if len(token) > 1}


def topic_relevance(query: str, resource: dict) -> tuple[float, str]:
    """Return a score and reason; weak textual coincidence is never a strong match."""
    target = normalise_topic(query)
    topic = resource.get("topic", "")
    if not target:
        return 0.0, "No topic was supplied."
    if target.casefold() == topic.casefold():
        return 1.0, f"Exact topic match: {topic}."

    target_tokens = _tokens(target)
    topic_tokens = _tokens(topic)
    text_tokens = topic_tokens | _tokens(resource.get("title", "")) | _tokens(resource.get("description", ""))
    keywords = _tokens(" ".join(resource.get("keywords", []) if isinstance(resource.get("keywords"), list) else []))
    overlap = target_tokens & (text_tokens | keywords)
    if target_tokens and target_tokens <= text_tokens:
        return 0.72, f"Direct phrase match with {topic}."
    if overlap and len(overlap) / max(len(target_tokens), 1) >= 0.5:
        return 0.55, f"Related keyword match with {topic}."
    if frozenset({target, topic}) in RELATED_TOPICS:
        return 0.42, f"Related topic: {topic}."
    return 0.0, "No reliable topic relationship."
