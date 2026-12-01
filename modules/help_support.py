"""Help-centre queries and announcements."""

from database.connection import get_connection, rows_to_dicts


def search_faqs(query: str = "") -> list[dict]:
    filters, params = ["1 = 1"], []
    if query.strip():
        token = f"%{query.strip()}%"
        filters.append("(question LIKE ? OR answer LIKE ? OR keywords LIKE ?)")
        params.extend([token, token, token])
    with get_connection() as connection:
        rows = connection.execute(
            f"SELECT * FROM faqs WHERE {' AND '.join(filters)} ORDER BY display_order, faq_id", params
        ).fetchall()
    return rows_to_dicts(rows)


def active_announcements() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT * FROM announcements
            WHERE expires_at IS NULL OR expires_at >= datetime('now')
            ORDER BY publish_at DESC"""
        ).fetchall()
    return rows_to_dicts(rows)


def create_announcement(title: str, body: str, admin_id: int) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO announcements(title, body, created_by) VALUES (?, ?, ?)",
            (title.strip(), body.strip(), admin_id),
        )
