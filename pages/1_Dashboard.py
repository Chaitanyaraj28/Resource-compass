"""Student dashboard."""

import streamlit as st

from database.connection import initialize_database
from engine.recommender import recommend_resources
from modules.analytics import dashboard_metrics
from modules.auth import bootstrap_demo_users, require_login
from modules.book_catalogue import search_books
from modules.help_support import active_announcements
from modules.pyq_manager import search_papers
from modules.seat_booking import list_user_bookings
from modules.ui import book_card, page_heading, render_sidebar, setup_page


setup_page("Dashboard")
initialize_database()
bootstrap_demo_users()
user = require_login()
render_sidebar()

page_heading("Student portal", f"Welcome back, {user['name'].split()[0]}", "Your library activity, recommended books, and academic resources in one place.")

metrics = dashboard_metrics(user["user_id"])
columns = st.columns(4)
for column, label, value in zip(
    columns,
    ["Books in catalogue", "Active study seats", "My saved resources", "Upcoming bookings"],
    [metrics["total_books"], metrics["total_seats"], metrics["saved_resources"], metrics["upcoming_bookings"]],
):
    column.metric(label, value)

for announcement in active_announcements()[:1]:
    st.info(f"**{announcement['title']}** — {announcement['body']}")

st.subheader("Quick actions")
quick = st.columns(3)
quick[0].page_link("pages/2_Seat_Reservation.py", label="Reserve a study seat", icon=":material/event_seat:")
quick[1].page_link("pages/3_Book_Catalogue.py", label="Find books", icon=":material/menu_book:")
quick[2].page_link("pages/4_PYQ_Repository.py", label="Browse PYQs", icon=":material/description:")

left, right = st.columns([1.35, 0.65], gap="large")
with left:
    st.subheader("Recommended starting points")
    catalogue = search_books(limit=100)
    recommendations = recommend_resources(catalogue, "Data Structures", "Beginner", "Understand Concepts")
    if recommendations:
        for book in recommendations[:3]:
            book_card(book)
            st.caption(f"Why this fits: {book['explanation']}")
    else:
        st.caption("Set your preferences in Book Catalogue to receive recommendations.")

with right:
    st.subheader("Your upcoming bookings")
    bookings = list_user_bookings(user["user_id"], include_past=False)
    if bookings:
        for booking in bookings[:3]:
            st.markdown(f"<div class='rc-card'><h3>{booking['seat_number']}</h3><p>{booking['booking_date']} · {booking['start_time']}–{booking['end_time']}<br>{booking['floor']} · {booking['zone']} zone</p></div>", unsafe_allow_html=True)
    else:
        st.caption("No upcoming seat bookings.")

    st.subheader("Recently listed PYQs")
    papers = search_papers()[:3]
    for paper in papers:
        st.write(f"**{paper['subject_code']}** · {paper['exam_year']}")
        st.caption(f"{paper['exam_type']} · {'Verified' if paper['verified'] else 'Awaiting verification'}")
