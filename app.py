"""Resource Compass 2.0 entry point and authentication screen."""

from __future__ import annotations

import streamlit as st

from database.connection import get_connection, initialize_database, rows_to_dicts
from modules.auth import authenticate, bootstrap_demo_users, current_user, register_user
from modules.ui import apply_styles


st.set_page_config(page_title="Resource Compass 2.0", page_icon=":material/local_library:", layout="wide")
initialize_database()
bootstrap_demo_users()
apply_styles()


def department_options() -> list[dict]:
    with get_connection() as connection:
        return rows_to_dicts(connection.execute("SELECT * FROM departments ORDER BY name").fetchall())


def go_to_dashboard() -> None:
    st.rerun()


user = current_user()
if user:
    pages = [
        st.Page("pages/1_Dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
        st.Page("pages/2_Seat_Reservation.py", title="Seat Reservation", icon=":material/event_seat:"),
        st.Page("pages/3_Book_Catalogue.py", title="Book Catalogue", icon=":material/menu_book:"),
        st.Page("pages/4_PYQ_Repository.py", title="PYQ Repository", icon=":material/description:"),
        st.Page("pages/5_Online_Resources.py", title="Online Resources", icon=":material/language:"),
        st.Page("pages/6_My_Library.py", title="My Library", icon=":material/bookmark:"),
        st.Page("pages/7_Help_Support.py", title="Help & Support", icon=":material/help:"),
    ]
    if user["role"] == "admin":
        pages.append(st.Page("pages/8_Admin_Panel.py", title="Admin Panel", icon=":material/admin_panel_settings:"))
    st.navigation(pages, position="sidebar").run()
    st.stop()

st.markdown(
    """<div class="rc-hero"><div class="rc-kicker" style="color:#c7d2fe">Resource Compass 2.0</div>
    <h1>Your smart library and academic companion.</h1>
    <p>Discover the right books, reserve study spaces, access academic materials, and learn with confidence.</p></div>""",
    unsafe_allow_html=True,
)

left, right = st.columns([1.05, 0.95], gap="large")
with left:
    st.subheader("One place for your library journey")
    for title, text in [
        ("Discover", "Search books, compare options, and receive explainable recommendations."),
        ("Reserve", "Find an appropriate study seat and manage your booking history."),
        ("Prepare", "Browse approved PYQs and curated free learning resources."),
    ]:
        st.markdown(f"<div class='rc-card'><h3>{title}</h3><p>{text}</p></div>", unsafe_allow_html=True)

with right:
    login_tab, register_tab = st.tabs(["Sign in", "Create student account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="you@example.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", width="stretch")
        if submitted:
            success, message = authenticate(email, password)
            if success:
                st.success(message)
                go_to_dashboard()
            st.error(message)
        with st.expander("Demo accounts"):
            st.code("Student: student@resourcecompass.demo / Student@123\nAdmin: admin@resourcecompass.demo / Admin@123")
            st.caption("Change the administrator password through RC2_ADMIN_PASSWORD before deployment.")

    with register_tab:
        departments = department_options()
        with st.form("register_form", clear_on_submit=True):
            name = st.text_input("Full name")
            email = st.text_input("College email")
            password = st.text_input("Password", type="password", help="Use at least 8 characters.")
            labels = {item["name"]: item["department_id"] for item in departments}
            department_name = st.selectbox("Department", ["Not specified", *labels])
            semester = st.selectbox("Semester", ["Not specified", *range(1, 13)])
            submitted = st.form_submit_button("Create account", width="stretch")
        if submitted:
            success, message = register_user(
                name, email, password, labels.get(department_name), semester if isinstance(semester, int) else None
            )
            (st.success if success else st.error)(message)

st.caption("Prototype only — verify college policies, content permissions, and contact details before live deployment.")
