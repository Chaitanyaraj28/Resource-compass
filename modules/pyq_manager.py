"""Previous-year-question-paper repository and safe upload handling."""

from __future__ import annotations

from pathlib import Path
import uuid

from database.connection import PROJECT_ROOT, get_connection, rows_to_dicts


UPLOAD_DIRECTORY = PROJECT_ROOT / "uploads" / "pyq"


def list_departments() -> list[dict]:
    with get_connection() as connection:
        return rows_to_dicts(connection.execute("SELECT * FROM departments ORDER BY name").fetchall())


def list_subjects(department_id: int | None = None, semester: int | None = None) -> list[dict]:
    filters, params = ["1 = 1"], []
    if department_id:
        filters.append("department_id = ?")
        params.append(department_id)
    if semester:
        filters.append("semester = ?")
        params.append(semester)
    with get_connection() as connection:
        rows = connection.execute(
            f"SELECT * FROM subjects WHERE {' AND '.join(filters)} ORDER BY semester, code", params
        ).fetchall()
    return rows_to_dicts(rows)


def search_papers(subject_id: int | None = None, year: int | None = None, verified_only: bool = False) -> list[dict]:
    filters, params = ["1 = 1"], []
    if subject_id:
        filters.append("p.subject_id = ?")
        params.append(subject_id)
    if year:
        filters.append("p.exam_year = ?")
        params.append(year)
    if verified_only:
        filters.append("p.verified = 1")
    with get_connection() as connection:
        rows = connection.execute(
            f"""SELECT p.*, s.name AS subject_name, s.code AS subject_code, s.semester,
            d.name AS department_name
            FROM pyq_papers p JOIN subjects s ON s.subject_id = p.subject_id
            JOIN departments d ON d.department_id = s.department_id
            WHERE {' AND '.join(filters)} ORDER BY p.exam_year DESC, s.code""",
            params,
        ).fetchall()
    return rows_to_dicts(rows)


def save_uploaded_paper(
    subject_id: int,
    exam_type: str,
    exam_year: int,
    uploaded_by: int,
    original_name: str,
    content: bytes,
) -> int:
    """Store a validated PDF outside source modules and register it as unverified."""
    safe_name = Path(original_name).name
    if not safe_name.lower().endswith(".pdf") or not content.startswith(b"%PDF"):
        raise ValueError("Only valid PDF files can be uploaded.")
    if len(content) > 10 * 1024 * 1024:
        raise ValueError("PDF files must be 10 MB or smaller.")

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}.pdf"
    target = UPLOAD_DIRECTORY / stored_name
    target.write_bytes(content)
    relative_path = str(target.relative_to(PROJECT_ROOT))
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """INSERT INTO pyq_papers(subject_id, exam_type, exam_year, file_path, file_name, uploaded_by, verified)
                VALUES (?, ?, ?, ?, ?, ?, 0)""",
                (subject_id, exam_type, int(exam_year), relative_path, safe_name, uploaded_by),
            )
            return int(cursor.lastrowid)
    except Exception:
        target.unlink(missing_ok=True)
        raise


def get_paper_file(paper_id: int) -> tuple[str, bytes] | None:
    with get_connection() as connection:
        paper = connection.execute("SELECT file_name, file_path FROM pyq_papers WHERE paper_id = ?", (paper_id,)).fetchone()
    if paper is None or not paper["file_path"]:
        return None
    candidate = (PROJECT_ROOT / paper["file_path"]).resolve()
    if UPLOAD_DIRECTORY.resolve() not in candidate.parents or not candidate.is_file():
        return None
    return paper["file_name"] or "question-paper.pdf", candidate.read_bytes()


def set_paper_verified(paper_id: int, verified: bool) -> None:
    with get_connection() as connection:
        connection.execute("UPDATE pyq_papers SET verified = ? WHERE paper_id = ?", (int(verified), paper_id))
