"""Library help, FAQs, and contact guidance."""

import streamlit as st

from database.connection import initialize_database
from modules.auth import bootstrap_demo_users, require_login
from modules.help_support import search_faqs
from modules.ui import page_heading, render_sidebar, setup_page


setup_page("Help & Support", ":material/help:")
initialize_database()
bootstrap_demo_users()
require_login()
render_sidebar()
page_heading("Help & support", "Find an answer quickly", "Guides for the Resource Compass prototype and the library services it represents.")

query = st.text_input("Search help", placeholder="booking, PYQ, recommendations…")
faqs = search_faqs(query)
for faq in faqs:
    with st.expander(faq["question"]):
        st.write(faq["answer"])
if not faqs:
    st.info("No matching FAQ found. Please contact your library help desk.")

st.subheader("Library guides")
guides = st.columns(3)
guides[0].markdown("**Reserve a seat**\n\nSelect a floor and zone, pick an available seat, then choose a one-to-three-hour slot for today or tomorrow.")
guides[1].markdown("**Find better books**\n\nUse the Book Catalogue filters or the recommendation form. Each suggestion explains why it fits.")
guides[2].markdown("**Access PYQs**\n\nFilter by your department, semester, subject, and year. Only library-verified PDFs are available to download.")

st.subheader("Need more help?")
st.write("Contact your college library desk for institution-specific timings, policies, accessibility arrangements, or content-verification requests.")
st.caption("Add official library email, phone, and timings in the final deployment configuration.")
