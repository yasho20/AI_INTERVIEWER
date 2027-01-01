import streamlit as st

from core.landing_page import render_landing_page
from core.demo_page import render_demo_page
from core.session_state import initialize_session
from core.theme import render_theme_control
from database.db import init_db


st.set_page_config(
    page_title="AI Interviewer | Your Personal AI Interview Coach",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_db()
initialize_session()
theme = render_theme_control()

if st.query_params.get("demo") == "true":
    render_demo_page(theme)
    st.stop()

if st.session_state.user:
    st.switch_page("pages/candidate_details.py")

render_landing_page(theme)
