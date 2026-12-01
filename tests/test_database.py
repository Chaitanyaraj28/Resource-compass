from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from database import connection


class DatabaseTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.original_path = connection.DB_PATH
        connection.DB_PATH = Path(self.tempdir.name) / "test_resource_compass.db"
        connection.initialize_database()

    def tearDown(self) -> None:
        connection.DB_PATH = self.original_path
        self.tempdir.cleanup()

    def test_schema_imports_all_legacy_resources(self) -> None:
        with connection.get_connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM resources").fetchone()[0], 38)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM seats").fetchone()[0], 24)
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)

    def test_schema_contains_core_tables(self) -> None:
        with connection.get_connection() as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        self.assertTrue({"users", "resources", "bookings", "pyq_papers", "online_resources", "feedback"}.issubset(tables))
