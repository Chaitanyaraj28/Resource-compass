"""Curated external learning-resource operations."""

from database.connection import get_connection, rows_to_dicts


def list_online_resources(category_id: int | None = None, level: str | None = None, query: str = "") -> list[dict]:
    filters, params = ["1 = 1"], []
    if category_id:
        filters.append("o.category_id = ?")
        params.append(category_id)
    if level and level != "All levels":
        filters.append("o.level IN (?, 'All levels')")
        params.append(level)
    if query.strip():
        token = f"%{query.strip()}%"
        filters.append("(o.title LIKE ? OR o.provider LIKE ? OR o.topic LIKE ? OR o.description LIKE ?)")
        params.extend([token] * 4)
    with get_connection() as connection:
        rows = connection.execute(
            f"""SELECT o.*, c.name AS category FROM online_resources o
            LEFT JOIN categories c ON c.category_id = o.category_id
            WHERE {' AND '.join(filters)} ORDER BY o.title""",
            params,
        ).fetchall()
    return rows_to_dicts(rows)


def create_online_resource(payload: dict) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """INSERT INTO online_resources
            (category_id, title, provider, topic, level, description, resource_url, access_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                payload.get("category_id"), payload["title"], payload["provider"], payload["topic"],
                payload["level"], payload["description"], payload["resource_url"], payload["access_type"],
            ),
        )
        return int(cursor.lastrowid)
