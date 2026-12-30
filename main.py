"""Main entry point for Temperature Logger."""

import streamlit as st

from config import APP_TITLE
from services.runtime import get_service
from ui.theme import inject_css, render_header

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🌡️",
    layout="wide"
)

inject_css()

get_service()
render_header()

pages = [
    st.Page("pages/home.py", title="Home", icon="🏠", default=True),
    st.Page("pages/live_graph.py", title="Live Graph", icon="📈"),
    st.Page("pages/stored_records.py", title="Stored Records", icon="🗂️"),
    st.Page("pages/data_analysis.py", title="Data Analysis", icon="📊"),
    st.Page("pages/settings.py", title="Settings", icon="⚙️"),
]

st.navigation(pages).run()