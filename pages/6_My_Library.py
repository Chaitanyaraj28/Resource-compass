"""Saved-resource and booking-history page."""

import streamlit as st

from database.connection import initialize_database
from modules.auth import bootstrap_demo_users, require_login
from modules.book_catalogue import list_saved_resources, toggle_saved_resource
from modules.seat_booking import list_user_bookings
from modules.ui import book_card, page_heading, render_sidebar, setup_page


setup_page("My Library", ":material/bookmark:")
initialize_database()
bootstrap_demo_users()
user = require_login()
render_sidebar()
page_heading("My library", "Your saved resources and activity", "Keep your useful books together and review your complete study-space booking history.")

saved_tab, bookings_tab = st.tabs(["Saved resources", "Booking history"])
with saved_tab:
    saved = list_saved_resources(user["user_id"])
    if not saved:
        st.info("You have not saved any resources yet. Browse the Book Catalogue to build your study list.")
    for book in saved:
        with st.container(border=True):
            book_card(book)
            cols = st.columns([1, 4])
            if cols[0].button("Remove", key=f"remove-{book['resource_id']}"):
                toggle_saved_resource(user["user_id"], book["resource_id"])
                st.rerun()
            cols[1].caption(f"Saved {book['saved_at']}")

with bookings_tab:
    bookings = list_user_bookings(user["user_id"])
    if not bookings:
        st.info("No bookings found.")
    else:
        st.dataframe(
            [{"Seat": item["seat_number"], "Floor": item["floor"], "Zone": item["zone"], "Date": item["booking_date"], "Time": f"{item['start_time']}–{item['end_time']}", "Status": item["status"]} for item in bookings],
            width="stretch",
            hide_index=True,
        )
