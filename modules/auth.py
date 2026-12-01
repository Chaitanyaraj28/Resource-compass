"""Local, session-based authentication for the Streamlit prototype."""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from typing import Any

import streamlit as st

from database.connection import get_connection


PBKDF2_ITERATIONS = 600_000


def hash_password(password: str, salt: str | None = None) -> str:
    """Create a salted PBKDF2-SHA256 password hash without storing plaintext."""
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt, expected = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iterations)).hex()
        return hmac.compare_digest(actual, expected)
    except (TypeError, ValueError):
        return False


def bootstrap_demo_users() -> None:
    """Create local demo identities once. Deployment must override the admin password."""
    with get_connection() as connection:
        department = connection.execute("SELECT department_id FROM departments WHERE code = 'CSE-DS'").fetchone()
        department_id = department[0] if department else None
        admin_password = os.getenv("RC2_ADMIN_PASSWORD", "Admin@123")
        users = [
            ("Resource Compass Admin", "admin@resourcecompass.demo", hash_password(admin_password), "admin", department_id, 2),
            ("Demo Student", "student@resourcecompass.demo", hash_password("Student@123"), "student", department_id, 2),
        ]
        for name, email, password_hash, role, dept_id, semester in users:
            connection.execute(
                """INSERT OR IGNORE INTO users(name, email, password_hash, role, department_id, semester)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (name, email, password_hash, role, dept_id, semester),
            )


def register_user(name: str, email: str, password: str, department_id: int | None, semester: int | None) -> tuple[bool, str]:
    name, email = name.strip(), email.strip().lower()
    if len(name) < 2:
        return False, "Enter your full name."
    if "@" not in email or len(email) < 5:
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Use a password with at least 8 characters."
    try:
        with get_connection() as connection:
            connection.execute(
                """INSERT INTO users(name, email, password_hash, role, department_id, semester)
                VALUES (?, ?, ?, 'student', ?, ?)""",
                (name, email, hash_password(password), department_id, semester),
            )
    except Exception as error:
        if "UNIQUE" in str(error).upper():
            return False, "An account with this email already exists."
        return False, "Account could not be created. Please try again."
    return True, "Account created. You can now sign in."


def authenticate(email: str, password: str) -> tuple[bool, str]:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ? AND is_active = 1", (email.strip().lower(),)
        ).fetchone()
    if row is None or not verify_password(password, row["password_hash"]):
        return False, "Incorrect email or password."
    st.session_state["user"] = dict(row)
    return True, "Signed in successfully."


def current_user() -> dict[str, Any] | None:
    return st.session_state.get("user")


def logout() -> None:
    st.session_state.pop("user", None)


def require_login() -> dict[str, Any]:
    user = current_user()
    if user is None:
        st.warning("Please sign in to access Resource Compass.")
        st.caption("Open the Resource Compass home page to sign in.")
        st.stop()
    return user


def require_admin() -> dict[str, Any]:
    user = require_login()
    if user["role"] != "admin":
        st.error("This page is available to library administrators only.")
        st.stop()
    return user
