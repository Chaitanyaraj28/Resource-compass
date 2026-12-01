from __future__ import annotations

from datetime import date, timedelta
import tempfile
import unittest
from pathlib import Path

from database import connection
from modules.auth import bootstrap_demo_users
from modules.seat_booking import cancel_booking, create_booking, list_available_seats


class BookingTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.original_path = connection.DB_PATH
        connection.DB_PATH = Path(self.tempdir.name) / "test_resource_compass.db"
        connection.initialize_database()
        bootstrap_demo_users()
        with connection.get_connection() as db:
            self.user_id = db.execute("SELECT user_id FROM users WHERE email = 'student@resourcecompass.demo'").fetchone()[0]

    def tearDown(self) -> None:
        connection.DB_PATH = self.original_path
        self.tempdir.cleanup()

    def test_overlap_is_rejected_and_future_booking_can_be_cancelled(self) -> None:
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        seats = list_available_seats(tomorrow, "10:00", 2, "Ground Floor", "General")
        seat_id = next(item["seat_id"] for item in seats if not item["is_reserved"])
        booking_id = create_booking(self.user_id, seat_id, tomorrow, "10:00", 2)
        with self.assertRaises(ValueError):
            create_booking(self.user_id, seat_id, tomorrow, "11:00", 1)
        self.assertTrue(cancel_booking(self.user_id, booking_id))
