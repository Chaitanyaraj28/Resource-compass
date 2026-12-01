"""Study-space seat reservation page."""

from datetime import date, timedelta

import streamlit as st

from database.connection import initialize_database
from modules.auth import bootstrap_demo_users, require_login
from modules.seat_booking import cancel_booking, create_booking, list_available_seats, list_floors, list_user_bookings, list_zones
from modules.ui import page_heading, render_sidebar, setup_page


setup_page("Seat Reservation", ":material/event_seat:")
initialize_database()
bootstrap_demo_users()
user = require_login()
render_sidebar()
page_heading("Study spaces", "Reserve a seat", "Choose an active study space for today or tomorrow. Reservations are limited to one to three hours.")

with st.form("seat_filters"):
    col1, col2, col3, col4 = st.columns(4)
    booking_day = col1.date_input("Date", value=date.today(), min_value=date.today(), max_value=date.today() + timedelta(days=1))
    floor = col2.selectbox("Floor", list_floors())
    zone = col3.selectbox("Zone", list_zones(floor))
    start_time = col4.selectbox("Start time", [f"{hour:02d}:00" for hour in range(9, 20)])
    duration = st.select_slider("Duration", options=[1, 2, 3], value=2, format_func=lambda item: f"{item} hour{'s' if item > 1 else ''}")
    find_seats = st.form_submit_button("Check availability", width="stretch")

selection_key = "seat_search"
if find_seats or selection_key not in st.session_state:
    st.session_state[selection_key] = {"date": booking_day.isoformat(), "floor": floor, "zone": zone, "start": start_time, "duration": duration}

selection = st.session_state[selection_key]
seats = list_available_seats(selection["date"], selection["start"], selection["duration"], selection["floor"], selection["zone"])
available = [seat for seat in seats if not seat["is_reserved"]]
st.subheader(f"{selection['floor']} · {selection['zone']} zone")
st.caption(f"{selection['date']} · {selection['start']} for {selection['duration']} hour(s)")
if not seats:
    st.warning("No active seats are configured for this location.")
elif not available:
    st.warning("Every active seat is reserved for this time. Try another slot.")
else:
    labels = {f"{seat['seat_number']} · capacity {seat['capacity']}": seat["seat_id"] for seat in available}
    chosen_label = st.radio("Available seats", list(labels), horizontal=True)
    if st.button("Confirm reservation", type="primary"):
        try:
            booking_id = create_booking(user["user_id"], labels[chosen_label], selection["date"], selection["start"], selection["duration"])
            st.success(f"Reservation #{booking_id} confirmed for {chosen_label}.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

st.divider()
st.subheader("My bookings")
bookings = list_user_bookings(user["user_id"])
if not bookings:
    st.caption("Your bookings will appear here.")
else:
    for booking in bookings:
        row = st.columns([3, 2, 1])
        row[0].write(f"**{booking['seat_number']}** · {booking['floor']} / {booking['zone']}")
        row[1].caption(f"{booking['booking_date']} · {booking['start_time']}–{booking['end_time']} · {booking['status']}")
        if booking["status"] == "Confirmed" and row[2].button("Cancel", key=f"cancel-{booking['booking_id']}"):
            if cancel_booking(user["user_id"], booking["booking_id"]):
                st.success("Booking cancelled.")
                st.rerun()
            else:
                st.warning("This booking can no longer be cancelled.")
