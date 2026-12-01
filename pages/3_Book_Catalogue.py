"""Search, compare, save, and recommend books."""

import pandas as pd
import streamlit as st

from database.connection import initialize_database
from engine.recommender import recommend_resources
from modules.auth import bootstrap_demo_users, require_login
from modules.book_catalogue import get_books_by_ids, is_saved, list_categories, search_books, toggle_saved_resource
from modules.feedback import submit_feedback
from modules.ui import book_card, page_heading, render_sidebar, setup_page


setup_page("Book Catalogue", ":material/menu_book:")
initialize_database()
bootstrap_demo_users()
user = require_login()
render_sidebar()
page_heading("Book catalogue", "Find the right next resource", "Search by title, author, topic, or keyword. Save items, compare choices, or ask for a tailored recommendation.")

categories = list_categories()
category_options = {"All categories": None, **{item["name"]: item["category_id"] for item in categories}}
filters = st.columns([2.2, 1, 1, 1])
query = filters[0].text_input("Search catalogue", placeholder="Python, DSA, author, title…")
category_name = filters[1].selectbox("Category", category_options)
level = filters[2].selectbox("Level", ["All levels", "Beginner", "Intermediate", "Advanced"])
availability = filters[3].selectbox("Availability", ["All", "Available now", "Currently issued"])
books = search_books(query, category_options[category_name], level, availability)
st.caption(f"{len(books)} book{'s' if len(books) != 1 else ''} found")

for book in books:
    with st.container(border=True):
        book_card(book)
        actions = st.columns([1, 1, 1, 2])
        label = "Remove saved" if is_saved(user["user_id"], book["resource_id"]) else "Save resource"
        if actions[0].button(label, key=f"save-{book['resource_id']}"):
            saved = toggle_saved_resource(user["user_id"], book["resource_id"])
            st.toast("Saved to My Library" if saved else "Removed from My Library")
            st.rerun()
        if book.get("access_url"):
            actions[1].link_button("Open access link", book["access_url"])
        actions[2].caption(f"Rating: {book['average_rating'] or '—'} / 5")
        with st.expander("Rate this resource"):
            with st.form(f"feedback-{book['resource_id']}"):
                rating = st.select_slider("Rating", options=[1, 2, 3, 4, 5], value=4, key=f"rating-{book['resource_id']}")
                useful = st.checkbox("This resource was useful", value=True, key=f"useful-{book['resource_id']}")
                comments = st.text_area("Optional feedback", key=f"comments-{book['resource_id']}")
                if st.form_submit_button("Save feedback"):
                    submit_feedback(user["user_id"], book["resource_id"], rating, useful, comments)
                    st.success("Thank you — your feedback was saved.")

st.divider()
recommend_tab, compare_tab = st.tabs(["Personalised recommendations", "Compare books"])
with recommend_tab:
    st.caption("The ranking uses topic relevance (40%), level (25%), goal (20%), format (10%), and student feedback (5%).")
    with st.form("recommendation_form"):
        r1, r2, r3, r4 = st.columns(4)
        topic = r1.text_input("What do you want to learn?", placeholder="e.g. DSA")
        learner_level = r2.selectbox("Your level", ["Beginner", "Intermediate", "Advanced"])
        goal = r3.selectbox("Learning goal", ["Understand Concepts", "Practice", "Revision", "Reference"])
        format_choice = r4.selectbox("Preferred format", ["Any format", "Book", "Reference"])
        get_recommendations = st.form_submit_button("Get recommendations", type="primary")
    if get_recommendations:
        if not topic.strip():
            st.warning("Enter a topic so we can recommend relevant resources.")
        else:
            all_books = search_books(limit=200)
            recommendations = recommend_resources(all_books, topic, learner_level, goal, format_choice)
            if not recommendations:
                st.info("No reliable match was found. Try a broader topic such as Python, DBMS, Data Structures, or Web Development.")
            for book in recommendations:
                st.markdown(f"**{book['title']}** · {book['match_score']}% match")
                st.caption(book["explanation"])

with compare_tab:
    if not books:
        st.caption("Search for books before comparing them.")
    else:
        labels = {f"{book['title']} — {book['author']}": book["resource_id"] for book in books}
        selections = st.multiselect("Choose up to three books", labels, max_selections=3)
        comparison = get_books_by_ids([labels[item] for item in selections])
        if comparison:
            table = pd.DataFrame(
                [{"Book": item["title"], "Level": item["level"], "Purpose": item["goal"], "Type": item["resource_type"], "Author": item["author"], "Availability": "Available" if item["available_copies"] else "Issued"} for item in comparison]
            ).set_index("Book").T
            st.dataframe(table, width="stretch")
            starter = sorted(comparison, key=lambda item: {"Beginner": 1, "Intermediate": 2, "Advanced": 3}[item["level"]])[0]
            st.info(f"**Best starting point:** {starter['title']} is the most accessible option in this comparison.")
