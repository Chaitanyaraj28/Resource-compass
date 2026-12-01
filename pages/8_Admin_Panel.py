"""Role-protected library administration dashboard."""

import pandas as pd
import plotly.express as px
import streamlit as st

from database.connection import initialize_database
from modules.analytics import booking_activity, dashboard_metrics, occupancy_by_zone
from modules.auth import bootstrap_demo_users, require_admin
from modules.book_catalogue import create_book, list_categories
from modules.feedback import list_feedback
from modules.help_support import create_announcement
from modules.online_resources import create_online_resource
from modules.pyq_manager import list_departments, list_subjects, save_uploaded_paper, search_papers, set_paper_verified
from modules.seat_booking import add_seat, list_all_bookings, list_seats, set_seat_status
from modules.ui import page_heading, render_sidebar, setup_page


setup_page("Admin Panel", ":material/admin_panel_settings:")
initialize_database()
bootstrap_demo_users()
admin = require_admin()
render_sidebar()
page_heading("Administration", "Manage the library platform", "Add academic content, update seats, verify uploaded papers, and monitor prototype activity.")

metrics = dashboard_metrics()
metric_cols = st.columns(4)
metric_cols[0].metric("Catalogue books", metrics["total_books"])
metric_cols[1].metric("Active seats", metrics["total_seats"])
metric_cols[2].metric("Verified PYQs", metrics["verified_pyqs"])
metric_cols[3].metric("Online resources", metrics["online_resources"])

overview_tab, books_tab, seats_tab, pyqs_tab, online_tab, messages_tab = st.tabs(
    ["Overview", "Books", "Seats & bookings", "PYQs", "Online resources", "Feedback & notices"]
)

with overview_tab:
    zone_data = occupancy_by_zone()
    activity = booking_activity()
    left, right = st.columns(2)
    with left:
        st.subheader("Today’s seat usage")
        if zone_data:
            st.plotly_chart(px.bar(pd.DataFrame(zone_data), x="zone", y="booked_today", text="booked_today", labels={"zone": "Zone", "booked_today": "Confirmed bookings"}), width="stretch")
        else:
            st.caption("No seat activity yet.")
    with right:
        st.subheader("Booking activity")
        if activity:
            st.plotly_chart(px.line(pd.DataFrame(activity), x="booking_date", y="bookings", markers=True), width="stretch")
        else:
            st.caption("No confirmed bookings yet.")

with books_tab:
    st.subheader("Add book or reference")
    categories = list_categories()
    category_options = {item["name"]: item["category_id"] for item in categories}
    with st.form("new_book", clear_on_submit=True):
        left, right = st.columns(2)
        title = left.text_input("Title")
        author = right.text_input("Author")
        category_name = left.selectbox("Category", category_options)
        topic = right.text_input("Topic")
        level = left.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
        goal = right.selectbox("Primary goal", ["Understand Concepts", "Practice", "Revision", "Reference"])
        description = st.text_area("Description")
        a, b, c, d = st.columns(4)
        resource_type = a.selectbox("Type", ["Book", "Reference"])
        copies = b.number_input("Copies", min_value=0, value=1)
        location = c.text_input("Shelf / location")
        keywords = d.text_input("Keywords", placeholder="comma, separated")
        access_url = st.text_input("Legal access URL (optional)")
        submitted = st.form_submit_button("Add to catalogue")
    if submitted:
        if not all([title.strip(), author.strip(), topic.strip(), description.strip()]):
            st.error("Title, author, topic, and description are required.")
        else:
            try:
                create_book({"title": title.strip(), "author": author.strip(), "category_id": category_options[category_name], "topic": topic.strip(), "level": level, "goal": goal, "description": description.strip(), "resource_type": resource_type, "location": location.strip(), "total_copies": copies, "available_copies": copies, "access_url": access_url.strip(), "keywords": keywords})
                st.success("Resource added to the catalogue.")
            except Exception as error:
                st.error(f"Could not add resource: {error}")

with seats_tab:
    left, right = st.columns([1, 1.4])
    with left:
        st.subheader("Add a seat")
        with st.form("new_seat", clear_on_submit=True):
            seat_number = st.text_input("Seat number", placeholder="Q-09")
            floor = st.text_input("Floor", placeholder="First Floor")
            zone = st.selectbox("Zone", ["Quiet", "General", "Group"])
            capacity = st.number_input("Capacity", min_value=1, max_value=8, value=1)
            add = st.form_submit_button("Add seat")
        if add:
            try:
                add_seat(seat_number, floor, zone, capacity)
                st.success("Seat added.")
            except Exception as error:
                st.error(f"Could not add seat: {error}")
    with right:
        st.subheader("Seat status")
        for seat in list_seats():
            row = st.columns([2, 2, 1])
            row[0].write(f"**{seat['seat_number']}** · {seat['floor']}")
            status = row[1].selectbox("Status", ["Active", "Maintenance"], index=0 if seat["status"] == "Active" else 1, key=f"seat-status-{seat['seat_id']}", label_visibility="collapsed")
            if row[2].button("Update", key=f"seat-update-{seat['seat_id']}"):
                set_seat_status(seat["seat_id"], status)
                st.rerun()
    st.subheader("Recent reservations")
    bookings = list_all_bookings()
    st.dataframe(bookings, width="stretch", hide_index=True)

with pyqs_tab:
    st.subheader("Upload a question paper")
    departments = list_departments()
    department_options = {item["name"]: item["department_id"] for item in departments}
    with st.form("upload_pyq", clear_on_submit=True):
        department_name = st.selectbox("Department", department_options)
        semester = st.selectbox("Semester", list(range(1, 13)))
        subjects = list_subjects(department_options[department_name], semester)
        subject_options = {f"{item['code']} — {item['name']}": item["subject_id"] for item in subjects}
        subject_name = st.selectbox("Subject", subject_options) if subject_options else None
        exam_type = st.selectbox("Exam type", ["Mid Semester", "End Semester", "Supplementary"])
        exam_year = st.number_input("Year", min_value=2000, max_value=2100, value=2025)
        uploaded_file = st.file_uploader("PDF only", type=["pdf"])
        upload = st.form_submit_button("Upload for verification")
    if upload:
        if not uploaded_file or not subject_name:
            st.error("Select a subject and PDF file.")
        else:
            try:
                save_uploaded_paper(subject_options[subject_name], exam_type, int(exam_year), admin["user_id"], uploaded_file.name, uploaded_file.getvalue())
                st.success("PDF uploaded and marked as awaiting verification.")
            except Exception as error:
                st.error(f"Upload failed: {error}")
    st.subheader("Verification queue")
    for paper in search_papers():
        row = st.columns([4, 1])
        row[0].write(f"**{paper['subject_code']}** · {paper['exam_type']} {paper['exam_year']} · {'Verified' if paper['verified'] else 'Unverified'}")
        if not paper["verified"] and row[1].button("Verify", key=f"verify-{paper['paper_id']}"):
            set_paper_verified(paper["paper_id"], True)
            st.rerun()

with online_tab:
    st.subheader("Add an external learning resource")
    categories = list_categories()
    category_options = {item["name"]: item["category_id"] for item in categories}
    with st.form("new_online_resource", clear_on_submit=True):
        title = st.text_input("Title")
        provider = st.text_input("Provider")
        topic = st.text_input("Topic")
        category_name = st.selectbox("Category", category_options, key="online-category")
        level = st.selectbox("Level", ["Beginner", "Intermediate", "Advanced", "All levels"], key="online-level")
        description = st.text_area("Description", key="online-description")
        resource_url = st.text_input("Resource URL")
        access_type = st.selectbox("Access type", ["Free", "Freemium", "Paid"])
        add_resource = st.form_submit_button("Add online resource")
    if add_resource:
        if not all([title.strip(), provider.strip(), topic.strip(), description.strip(), resource_url.strip()]):
            st.error("Complete every required field.")
        else:
            try:
                create_online_resource({"category_id": category_options[category_name], "title": title.strip(), "provider": provider.strip(), "topic": topic.strip(), "level": level, "description": description.strip(), "resource_url": resource_url.strip(), "access_type": access_type})
                st.success("Online resource added.")
            except Exception as error:
                st.error(f"Could not add resource: {error}")

with messages_tab:
    st.subheader("Student feedback")
    feedback = list_feedback()
    if feedback:
        st.dataframe(feedback, width="stretch", hide_index=True)
    else:
        st.caption("No feedback submitted yet.")
    st.subheader("Publish announcement")
    with st.form("announcement", clear_on_submit=True):
        title = st.text_input("Announcement title")
        body = st.text_area("Message")
        publish = st.form_submit_button("Publish")
    if publish:
        if title.strip() and body.strip():
            create_announcement(title, body, admin["user_id"])
            st.success("Announcement published.")
        else:
            st.error("Add a title and message.")
