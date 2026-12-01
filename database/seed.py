"""Idempotent demo data seeding and read-only import of the legacy catalogue."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from database.connection import PROJECT_ROOT, get_connection


LEGACY_DB = PROJECT_ROOT / "legacy" / "resource_compass_v1.db"

CATEGORY_MAP = {
    "Python": "Programming",
    "Java": "Programming",
    "C": "Programming",
    "C++": "Programming",
    "C#": "Programming",
    "Go": "Programming",
    "Rust": "Programming",
    "Kotlin": "Programming",
    "PHP": "Programming",
    "Swift": "Programming",
    "JavaScript": "Web Development",
    "Web Development": "Web Development",
    "Data Structures": "Computer Science",
    "DBMS": "Computer Science",
    "Computer Networks": "Computer Science",
    "Operating Systems": "Computer Science",
    "System Design": "Computer Science",
    "Software Engineering": "Computer Science",
    "Artificial Intelligence": "Data Science & AI",
    "Cloud Computing": "Cloud & DevOps",
}


def _id_for(connection: sqlite3.Connection, table: str, name: str) -> int:
    column = "category_id" if table == "categories" else "department_id"
    row = connection.execute(f"SELECT {column} FROM {table} WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise ValueError(f"Missing {table} record: {name}")
    return int(row[0])


def _seed_reference_data(connection: sqlite3.Connection) -> None:
    departments = [("CSE-DS", "Computer Science and Engineering — Data Science")]
    categories = [
        ("Programming", "Programming languages and software construction."),
        ("Computer Science", "Core computing foundations."),
        ("Data Science & AI", "Data science and artificial intelligence."),
        ("Web Development", "Frontend and backend web development."),
        ("Cloud & DevOps", "Cloud platforms and infrastructure."),
        ("Mathematics", "Mathematics and analytical foundations."),
    ]
    connection.executemany("INSERT OR IGNORE INTO departments(code, name) VALUES (?, ?)", departments)
    connection.executemany("INSERT OR IGNORE INTO categories(name, description) VALUES (?, ?)", categories)


def _import_legacy_resources(connection: sqlite3.Connection) -> None:
    if connection.execute("SELECT COUNT(*) FROM resources").fetchone()[0] > 0:
        return
    if not LEGACY_DB.exists():
        raise FileNotFoundError("Legacy resource_compass.db backup is required for the v2 import.")

    legacy = sqlite3.connect(LEGACY_DB)
    legacy.row_factory = sqlite3.Row
    records = legacy.execute("SELECT * FROM resources ORDER BY id").fetchall()
    legacy.close()

    for record in records:
        topic = record["topic"]
        category = CATEGORY_MAP.get(topic, "Computer Science")
        category_id = _id_for(connection, "categories", category)
        connection.execute(
            """
            INSERT INTO resources
            (title, author, category_id, topic, level, goal, description, resource_type, location,
             total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["title"], record["author"], category_id, topic, record["level"], record["goal"],
                record["description"], record["resource_type"], "To be catalogued", 1, 1,
            ),
        )
        resource_id = connection.execute("SELECT resource_id FROM resources WHERE title = ?", (record["title"],)).fetchone()[0]
        for keyword in {topic.lower(), *record["title"].lower().split()}:
            if len(keyword) > 2:
                connection.execute(
                    "INSERT OR IGNORE INTO resource_keywords(resource_id, keyword) VALUES (?, ?)",
                    (resource_id, keyword),
                )


def _seed_seats(connection: sqlite3.Connection) -> None:
    seats = []
    for floor, zone, prefix in [("Ground Floor", "General", "G"), ("First Floor", "Quiet", "Q"), ("First Floor", "Group", "S")]:
        for number in range(1, 9):
            status = "Maintenance" if prefix == "Q" and number == 8 else "Active"
            seats.append((f"{prefix}-{number:02d}", floor, zone, 1 if zone != "Group" else 4, status))
    connection.executemany(
        "INSERT OR IGNORE INTO seats(seat_number, floor, zone, capacity, status) VALUES (?, ?, ?, ?, ?)", seats
    )


def _seed_subjects_and_pyqs(connection: sqlite3.Connection) -> None:
    department_id = _id_for(connection, "departments", "Computer Science and Engineering — Data Science")
    subjects = [
        (department_id, 2, "CSE201", "Data Structures and Algorithms"),
        (department_id, 2, "CSE202", "Database Management Systems"),
        (department_id, 3, "CSE301", "Operating Systems"),
        (department_id, 3, "CSE302", "Computer Networks"),
    ]
    connection.executemany(
        "INSERT OR IGNORE INTO subjects(department_id, semester, code, name) VALUES (?, ?, ?, ?)", subjects
    )
    subject_ids = {row["code"]: row["subject_id"] for row in connection.execute("SELECT subject_id, code FROM subjects")}
    papers = [
        (subject_ids["CSE201"], "End Semester", 2025),
        (subject_ids["CSE201"], "Mid Semester", 2024),
        (subject_ids["CSE202"], "End Semester", 2025),
        (subject_ids["CSE301"], "End Semester", 2024),
        (subject_ids["CSE302"], "Mid Semester", 2025),
    ]
    connection.executemany(
        "INSERT OR IGNORE INTO pyq_papers(subject_id, exam_type, exam_year, verified) VALUES (?, ?, ?, 0)", papers
    )


def _seed_online_resources(connection: sqlite3.Connection) -> None:
    category_ids = {row["name"]: row["category_id"] for row in connection.execute("SELECT category_id, name FROM categories")}
    resources = [
        (category_ids["Programming"], "Python for Everybody", "freeCodeCamp", "Python", "Beginner", "A free beginner-friendly Python video course.", "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "Free"),
        (category_ids["Computer Science"], "CS50x", "Harvard University", "Computer Science", "Beginner", "An introduction to computer science and programming.", "https://cs50.harvard.edu/x/", "Free"),
        (category_ids["Computer Science"], "Data Structures and Algorithms", "GeeksforGeeks", "Data Structures", "All levels", "Topic-based data structure tutorials and practice material.", "https://www.geeksforgeeks.org/learn-data-structures-and-algorithms-dsa-tutorial/", "Free"),
        (category_ids["Data Science & AI"], "Introduction to Machine Learning", "NPTEL", "Artificial Intelligence", "Intermediate", "University-level machine-learning course catalogue.", "https://nptel.ac.in/courses", "Free"),
        (category_ids["Mathematics"], "Linear Algebra", "Khan Academy", "Mathematics", "Beginner", "Foundational linear algebra learning path.", "https://www.khanacademy.org/math/linear-algebra", "Free"),
    ]
    connection.executemany(
        """INSERT OR IGNORE INTO online_resources
        (category_id, title, provider, topic, level, description, resource_url, access_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", resources
    )


def _seed_help_content(connection: sqlite3.Connection) -> None:
    faqs = [
        ("How do I reserve a seat?", "Open Seat Reservation, choose an active seat, select a same-day or next-day time slot, then confirm.", "seat booking reserve"),
        ("How are books recommended?", "Books are ranked using topic relevance, level, learning goal, format preference, and student feedback.", "recommendations books match"),
        ("Where can I find PYQs?", "Use the PYQ Repository filters for department, semester, subject, year, and examination type.", "pyq question paper download"),
        ("Can I cancel a booking?", "Yes. Confirmed bookings can be cancelled before their start time.", "cancel booking seat"),
    ]
    for question, answer, keywords in faqs:
        connection.execute(
            """INSERT INTO faqs(question, answer, keywords)
            SELECT ?, ?, ? WHERE NOT EXISTS (SELECT 1 FROM faqs WHERE question = ?)""",
            (question, answer, keywords, question),
        )
    connection.execute(
        "INSERT OR IGNORE INTO announcements(announcement_id, title, body) VALUES (1, ?, ?)",
        ("Welcome to Resource Compass 2.0", "This prototype uses demonstration data. Verify library policies and PYQs before institutional deployment."),
    )


def seed_database() -> None:
    """Seed reference data once; legacy source data is read but never changed."""
    with get_connection() as connection:
        _seed_reference_data(connection)
        _import_legacy_resources(connection)
        _seed_seats(connection)
        _seed_subjects_and_pyqs(connection)
        _seed_online_resources(connection)
        _seed_help_content(connection)
        connection.execute("INSERT OR IGNORE INTO schema_migrations(version) VALUES ('001_initial_v2')")
