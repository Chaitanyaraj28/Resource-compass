"""Previous-year-question-paper discovery page."""

import streamlit as st

from database.connection import initialize_database
from modules.auth import bootstrap_demo_users, require_login
from modules.pyq_manager import get_paper_file, list_departments, list_subjects, search_papers
from modules.ui import page_heading, render_sidebar, setup_page


setup_page("PYQ Repository", ":material/description:")
initialize_database()
bootstrap_demo_users()
require_login()
render_sidebar()
page_heading("PYQ repository", "Prepare with verified material", "Filter previous-year question papers by department, semester, subject, and examination year.")

departments = list_departments()
department_options = {item["name"]: item["department_id"] for item in departments}
filters = st.columns(4)
department_name = filters[0].selectbox("Department", department_options)
semester = filters[1].selectbox("Semester", ["All semesters", *range(1, 13)])
subjects = list_subjects(department_options[department_name], semester if isinstance(semester, int) else None)
subject_options = {"All subjects": None, **{f"{item['code']} — {item['name']}": item["subject_id"] for item in subjects}}
subject_name = filters[2].selectbox("Subject", subject_options)
year = filters[3].selectbox("Examination year", ["All years", 2026, 2025, 2024, 2023])

papers = search_papers(subject_options[subject_name], year if isinstance(year, int) else None)
if not papers:
    st.info("No papers match these filters yet.")
for paper in papers:
    with st.container(border=True):
        top, action = st.columns([3, 1])
        top.markdown(f"### {paper['subject_code']} · {paper['subject_name']}")
        top.caption(f"Semester {paper['semester']} · {paper['exam_type']} · {paper['exam_year']}")
        status = "Verified" if paper["verified"] else "Awaiting library verification"
        top.write(status)
        file_data = get_paper_file(paper["paper_id"])
        if file_data and paper["verified"]:
            name, content = file_data
            action.download_button("Download PDF", content, file_name=name, mime="application/pdf", key=f"download-{paper['paper_id']}")
        elif file_data:
            action.caption("Upload received; not verified for student download yet.")
        else:
            action.caption("Metadata-only demo record. An admin can attach a verified PDF.")

st.caption("Only upload and publish question papers approved for your institution. This prototype does not imply that listed papers are real or verified.")
