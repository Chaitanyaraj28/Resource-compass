"""Read-only dashboard and administration metrics."""

from database.connection import get_connection, rows_to_dicts


def dashboard_metrics(user_id: int | None = None) -> dict:
    with get_connection() as connection:
        total_books = connection.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
        total_seats = connection.execute("SELECT COUNT(*) FROM seats WHERE status = 'Active'").fetchone()[0]
        verified_pyqs = connection.execute("SELECT COUNT(*) FROM pyq_papers WHERE verified = 1").fetchone()[0]
        online_count = connection.execute("SELECT COUNT(*) FROM online_resources").fetchone()[0]
        result = {"total_books": total_books, "total_seats": total_seats, "verified_pyqs": verified_pyqs, "online_resources": online_count}
        if user_id:
            result["saved_resources"] = connection.execute("SELECT COUNT(*) FROM saved_resources WHERE user_id = ?", (user_id,)).fetchone()[0]
            result["upcoming_bookings"] = connection.execute(
                "SELECT COUNT(*) FROM bookings WHERE user_id = ? AND status = 'Confirmed' AND booking_date >= date('now', 'localtime')", (user_id,)
            ).fetchone()[0]
    return result


def occupancy_by_zone() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT s.zone, COUNT(DISTINCT s.seat_id) AS active_seats,
            COUNT(DISTINCT CASE WHEN b.status = 'Confirmed' AND b.booking_date = date('now', 'localtime') THEN b.seat_id END) AS booked_today
            FROM seats s LEFT JOIN bookings b ON b.seat_id = s.seat_id
            WHERE s.status = 'Active' GROUP BY s.zone ORDER BY s.zone"""
        ).fetchall()
    return rows_to_dicts(rows)


def booking_activity() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT booking_date, COUNT(*) AS bookings FROM bookings
            WHERE status = 'Confirmed' GROUP BY booking_date ORDER BY booking_date DESC LIMIT 14"""
        ).fetchall()
    return rows_to_dicts(rows)
