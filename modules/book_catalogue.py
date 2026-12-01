"""Book catalogue, comparison, and saved-resource operations."""

from __future__ import annotations

from typing import Iterable

from database.connection import get_connection, rows_to_dicts


def list_categories() -> list[dict]:
    with get_connection() as connection:
        return rows_to_dicts(connection.execute("SELECT * FROM categories ORDER BY name").fetchall())


def list_topics() -> list[str]:
    with get_connection() as connection:
        rows = connection.execute("SELECT DISTINCT topic FROM resources ORDER BY topic").fetchall()
    return [row[0] for row in rows]


def search_books(
    query: str = "",
    category_id: int | None = None,
    level: str | None = None,
    availability: str | None = None,
    limit: int = 50,
) -> list[dict]:
    filters, params = ["1 = 1"], []
    if query.strip():
        token = f"%{query.strip()}%"
        filters.append("(r.title LIKE ? OR r.author LIKE ? OR r.topic LIKE ? OR r.description LIKE ? OR EXISTS (SELECT 1 FROM resource_keywords k WHERE k.resource_id = r.resource_id AND k.keyword LIKE ?))")
        params.extend([token] * 5)
    if category_id:
        filters.append("r.category_id = ?")
        params.append(category_id)
    if level and level != "All levels":
        filters.append("r.level = ?")
        params.append(level)
    if availability == "Available now":
        filters.append("r.available_copies > 0")
    elif availability == "Currently issued":
        filters.append("r.available_copies = 0")

    query_sql = f"""
        SELECT r.*, c.name AS category, COALESCE(ROUND(AVG(f.rating), 1), 0) AS average_rating,
               COUNT(f.feedback_id) AS rating_count
        FROM resources r
        LEFT JOIN categories c ON c.category_id = r.category_id
        LEFT JOIN feedback f ON f.resource_id = r.resource_id
        WHERE {' AND '.join(filters)}
        GROUP BY r.resource_id
        ORDER BY r.title COLLATE NOCASE
        LIMIT ?
    """
    params.append(limit)
    with get_connection() as connection:
        return rows_to_dicts(connection.execute(query_sql, params).fetchall())


def get_book(resource_id: int) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            """SELECT r.*, c.name AS category, COALESCE(ROUND(AVG(f.rating), 1), 0) AS average_rating,
            COUNT(f.feedback_id) AS rating_count
            FROM resources r
            LEFT JOIN categories c ON c.category_id = r.category_id
            LEFT JOIN feedback f ON f.resource_id = r.resource_id
            WHERE r.resource_id = ? GROUP BY r.resource_id""",
            (resource_id,),
        ).fetchone()
    return dict(row) if row else None


def get_books_by_ids(resource_ids: Iterable[int]) -> list[dict]:
    ids = list(dict.fromkeys(int(item) for item in resource_ids))
    if not ids:
        return []
    placeholders = ",".join("?" for _ in ids)
    with get_connection() as connection:
        rows = connection.execute(
            f"SELECT r.*, c.name AS category FROM resources r LEFT JOIN categories c ON c.category_id = r.category_id WHERE r.resource_id IN ({placeholders})",
            ids,
        ).fetchall()
    records = {row["resource_id"]: dict(row) for row in rows}
    return [records[item] for item in ids if item in records]


def is_saved(user_id: int, resource_id: int) -> bool:
    with get_connection() as connection:
        return connection.execute(
            "SELECT 1 FROM saved_resources WHERE user_id = ? AND resource_id = ?", (user_id, resource_id)
        ).fetchone() is not None


def toggle_saved_resource(user_id: int, resource_id: int) -> bool:
    """Toggle saved state and return the new saved state."""
    with get_connection() as connection:
        saved = connection.execute(
            "SELECT saved_id FROM saved_resources WHERE user_id = ? AND resource_id = ?", (user_id, resource_id)
        ).fetchone()
        if saved:
            connection.execute("DELETE FROM saved_resources WHERE saved_id = ?", (saved["saved_id"],))
            return False
        connection.execute("INSERT INTO saved_resources(user_id, resource_id) VALUES (?, ?)", (user_id, resource_id))
        return True


def list_saved_resources(user_id: int) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT r.*, c.name AS category, s.saved_at FROM saved_resources s
            JOIN resources r ON r.resource_id = s.resource_id
            LEFT JOIN categories c ON c.category_id = r.category_id
            WHERE s.user_id = ? ORDER BY s.saved_at DESC""",
            (user_id,),
        ).fetchall()
    return rows_to_dicts(rows)


def create_book(payload: dict) -> int:
    """Create a catalogue item; validation belongs to the admin form."""
    with get_connection() as connection:
        cursor = connection.execute(
            """INSERT INTO resources
            (title, author, category_id, topic, level, goal, description, resource_type, isbn,
             access_url, location, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                payload["title"], payload["author"], payload.get("category_id"), payload["topic"],
                payload["level"], payload["goal"], payload["description"], payload.get("resource_type", "Book"),
                payload.get("isbn") or None, payload.get("access_url") or None, payload.get("location") or None,
                int(payload.get("total_copies", 1)), int(payload.get("available_copies", payload.get("total_copies", 1))),
            ),
        )
        resource_id = int(cursor.lastrowid)
        for keyword in {item.strip().lower() for item in payload.get("keywords", "").split(",") if item.strip()}:
            connection.execute("INSERT OR IGNORE INTO resource_keywords(resource_id, keyword) VALUES (?, ?)", (resource_id, keyword))
    return resource_id
