"""Resource feedback persistence."""

from database.connection import get_connection, rows_to_dicts


def submit_feedback(user_id: int, resource_id: int, rating: int, useful: bool, comments: str = "") -> None:
    if rating not in range(1, 6):
        raise ValueError("Rating must be between 1 and 5.")
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO feedback(user_id, resource_id, rating, useful, comments)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, resource_id) DO UPDATE SET
                rating = excluded.rating,
                useful = excluded.useful,
                comments = excluded.comments,
                updated_at = CURRENT_TIMESTAMP""",
            (user_id, resource_id, rating, int(useful), comments.strip() or None),
        )


def list_feedback(limit: int = 100) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT f.*, u.name AS user_name, r.title AS resource_title
            FROM feedback f JOIN users u ON u.user_id = f.user_id
            JOIN resources r ON r.resource_id = f.resource_id
            ORDER BY f.updated_at DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return rows_to_dicts(rows)
