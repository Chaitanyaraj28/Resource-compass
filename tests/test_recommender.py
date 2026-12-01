from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from database import connection
from engine.recommender import recommend_resources
from modules.book_catalogue import search_books


class RecommenderTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.original_path = connection.DB_PATH
        connection.DB_PATH = Path(self.tempdir.name) / "test_resource_compass.db"
        connection.initialize_database()

    def tearDown(self) -> None:
        connection.DB_PATH = self.original_path
        self.tempdir.cleanup()

    def test_alias_returns_ranked_dsa_resources(self) -> None:
        resources = search_books(limit=100)
        results = recommend_resources(resources, "DSA", "Beginner", "Understand Concepts")
        self.assertTrue(results)
        self.assertEqual(results[0]["title"], "Grokking Algorithms")
        self.assertGreaterEqual(results[0]["match_score"], 90)

    def test_unrelated_topic_returns_no_recommendation(self) -> None:
        resources = search_books(limit=100)
        self.assertEqual(recommend_resources(resources, "React", "Beginner", "Practice"), [])
