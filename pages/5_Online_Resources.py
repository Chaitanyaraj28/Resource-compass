"""Curated external learning-resource discovery page."""

import streamlit as st

from database.connection import initialize_database
from modules.auth import bootstrap_demo_users, require_login
from modules.book_catalogue import list_categories
from modules.online_resources import list_online_resources
from modules.ui import page_heading, render_sidebar, setup_page


setup_page("Online Resources", ":material/language:")
initialize_database()
bootstrap_demo_users()
require_login()
render_sidebar()
page_heading("Online learning resources", "Learn beyond the shelves", "Curated external learning resources. Access type is always labelled so there are no surprises.")

categories = list_categories()
options = {"All categories": None, **{item["name"]: item["category_id"] for item in categories}}
filters = st.columns([2, 1, 1])
query = filters[0].text_input("Search learning resources", placeholder="Python, mathematics, DSA…")
category = filters[1].selectbox("Category", options)
level = filters[2].selectbox("Level", ["All levels", "Beginner", "Intermediate", "Advanced"])

resources = list_online_resources(options[category], level, query)
if not resources:
    st.info("No resource matches these filters.")
for resource in resources:
    with st.container(border=True):
        content, action = st.columns([4, 1])
        content.markdown(f"### {resource['title']}")
        content.caption(f"{resource['provider']} · {resource['topic']} · {resource['level']}")
        content.write(resource["description"])
        content.markdown(f"<span class='rc-badge'>{resource['access_type']}</span>", unsafe_allow_html=True)
        action.link_button("Open resource", resource["resource_url"], width="stretch")

st.caption("External links are provided for learning discovery. Availability and pricing may change at the provider’s website.")
