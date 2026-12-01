"""Shared Streamlit presentation helpers."""

from __future__ import annotations

import streamlit as st

from modules.auth import current_user, logout


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container { max-width: 1280px; padding-top: 2rem; padding-bottom: 3rem; }
        [data-testid="stSidebar"] { background: #101a3d; }
        [data-testid="stSidebar"] * { color: #f8fafc; }
        .rc-kicker { color: #4f46e5; font-size: .78rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; }
        .rc-hero { padding: 2rem; border-radius: 20px; background: linear-gradient(130deg, #101a3d, #293b8f); color: #fff; margin-bottom: 1.5rem; }
        .rc-hero h1, .rc-hero p { color: #fff; }
        .rc-card { border: 1px solid #e2e8f0; border-radius: 16px; padding: 1.1rem; background: #fff; height: 100%; }
        .rc-card h3 { margin: 0 0 .35rem; color: #172033; }
        .rc-muted { color: #64748b; font-size: .9rem; }
        .rc-badge { display:inline-block; background:#e0e7ff; color:#3730a3; border-radius:999px; padding:.18rem .55rem; font-size:.76rem; font-weight:600; margin-right:.35rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def setup_page(title: str, icon: str = ":material/local_library:") -> None:
    apply_styles()


def render_sidebar() -> None:
    user = current_user()
    with st.sidebar:
        st.markdown("## Resource Compass")
        st.caption("Smart Library & Academic Companion")
        st.divider()
        if user:
            st.markdown(f"**{user['name']}**")
            st.caption(f"{user['role'].title()} portal")
            st.divider()
            if st.button("Sign out", width="stretch"):
                logout()
                st.rerun()
        else:
            st.caption("Please sign in from the home page.")
        st.divider()
        st.caption("Prototype data — verify library policies before deployment.")


def page_heading(kicker: str, title: str, description: str) -> None:
    st.markdown(f'<div class="rc-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(description)


def book_card(book: dict) -> None:
    availability = "Available" if book.get("available_copies", 0) else "Issued"
    st.markdown(
        f"""<div class="rc-card"><h3>{book['title']}</h3>
        <p class="rc-muted">{book['author']} · {book.get('category') or book.get('topic')}</p>
        <span class="rc-badge">{book['level']}</span><span class="rc-badge">{book['goal']}</span>
        <span class="rc-badge">{availability}</span><p>{book['description']}</p></div>""",
        unsafe_allow_html=True,
    )
