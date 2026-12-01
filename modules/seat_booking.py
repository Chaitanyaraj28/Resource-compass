"""Transactional study-space reservation service."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta

from database.connection import get_connection, rows_to_dicts


def _parse_window(booking_date: str, start_time: str, duration_hours: int) -> tuple[datetime, datetime]:
    start = datetime.combine(date.fromisoformat(booking_date), time.fromisoformat(start_time))
    end = start + timedelta(hours=int(duration_hours))
    if end.date() != start.date():
        raise ValueError("Bookings must end on the same day.")
    return start, end


def list_floors() -> list[str]:
    with get_connection() as connection:
        return [row[0] for row in connection.execute("SELECT DISTINCT floor FROM seats ORDER BY floor").fetchall()]


def list_zones(floor: str | None = None) -> list[str]:
    sql, params = "SELECT DISTINCT zone FROM seats", []
    if floor:
        sql += " WHERE floor = ?"
        params.append(floor)
    sql += " ORDER BY zone"
    with get_connection() as connection:
        return [row[0] for row in connection.execute(sql, params).fetchall()]


def list_available_seats(booking_date: str, start_time: str, duration_hours: int, floor: str | None = None, zone: str | None = None) -> list[dict]:
    _, end = _parse_window(booking_date, start_time, duration_hours)
    filters, params = ["s.status = 'Active'"], [booking_date, end.strftime("%H:%M"), start_time]
    if floor:
        filters.append("s.floor = ?")
        params.append(floor)
    if zone:
        filters.append("s.zone = ?")
        params.append(zone)
    sql = f"""
        SELECT s.*, EXISTS(
            SELECT 1 FROM bookings b
            WHERE b.seat_id = s.seat_id AND b.booking_date = ? AND b.status = 'Confirmed'
              AND b.start_time < ? AND b.end_time > ?
        ) AS is_reserved
        FROM seats s WHERE {' AND '.join(filters)} ORDER BY s.seat_number
    """
    with get_connection() as connection:
        return rows_to_dicts(connection.execute(sql, params).fetchall())


def create_booking(user_id: int, seat_id: int, booking_date: str, start_time: str, duration_hours: int) -> int:
    """Create a booking atomically and reject overlapping confirmed reservations."""
    start, end = _parse_window(booking_date, start_time, duration_hours)
    if start.date() < date.today() or start.date() > date.today() + timedelta(days=1):
        raise ValueError("Seats may be reserved for today or tomorrow only.")
    if not 1 <= int(duration_hours) <= 3:
        raise ValueError("Bookings must be between one and three hours.")

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")
        seat = connection.execute("SELECT * FROM seats WHERE seat_id = ?", (seat_id,)).fetchone()
        if seat is None:
            raise ValueError("Selected seat does not exist.")
        if seat["status"] != "Active":
            raise ValueError("This seat is unavailable for maintenance.")
        conflict = connection.execute(
            """SELECT booking_id FROM bookings
            WHERE seat_id = ? AND booking_date = ? AND status = 'Confirmed'
              AND start_time < ? AND end_time > ?""",
            (seat_id, booking_date, end.strftime("%H:%M"), start.strftime("%H:%M")),
        ).fetchone()
        if conflict:
            raise ValueError("That seat has already been reserved for the selected time.")
        cursor = connection.execute(
            """INSERT INTO bookings(user_id, seat_id, booking_date, start_time, end_time, status)
            VALUES (?, ?, ?, ?, ?, 'Confirmed')""",
            (user_id, seat_id, booking_date, start.strftime("%H:%M"), end.strftime("%H:%M")),
        )
        return int(cursor.lastrowid)


def list_user_bookings(user_id: int, include_past: bool = True) -> list[dict]:
    condition = "" if include_past else "AND b.booking_date >= date('now', 'localtime')"
    with get_connection() as connection:
        rows = connection.execute(
            f"""SELECT b.*, s.seat_number, s.floor, s.zone
            FROM bookings b JOIN seats s ON s.seat_id = b.seat_id
            WHERE b.user_id = ? {condition}
            ORDER BY b.booking_date DESC, b.start_time DESC""",
            (user_id,),
        ).fetchall()
    return rows_to_dicts(rows)


def cancel_booking(user_id: int, booking_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            """UPDATE bookings SET status = 'Cancelled'
            WHERE booking_id = ? AND user_id = ? AND status = 'Confirmed'
              AND datetime(booking_date || ' ' || start_time) > datetime('now', 'localtime')""",
            (booking_id, user_id),
        )
    return cursor.rowcount == 1


def list_all_bookings(limit: int = 200) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT b.*, s.seat_number, s.floor, s.zone, u.name AS user_name, u.email
            FROM bookings b JOIN seats s ON s.seat_id = b.seat_id JOIN users u ON u.user_id = b.user_id
            ORDER BY b.booking_date DESC, b.start_time DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return rows_to_dicts(rows)


def list_seats() -> list[dict]:
    with get_connection() as connection:
        return rows_to_dicts(connection.execute("SELECT * FROM seats ORDER BY floor, zone, seat_number").fetchall())


def add_seat(seat_number: str, floor: str, zone: str, capacity: int = 1) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO seats(seat_number, floor, zone, capacity) VALUES (?, ?, ?, ?)",
            (seat_number.strip().upper(), floor.strip(), zone, capacity),
        )


def set_seat_status(seat_id: int, status: str) -> None:
    if status not in {"Active", "Maintenance"}:
        raise ValueError("Invalid seat status.")
    with get_connection() as connection:
        connection.execute("UPDATE seats SET status = ? WHERE seat_id = ?", (status, seat_id))
