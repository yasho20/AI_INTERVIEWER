import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

import bcrypt
import streamlit as st

from core.session_state import initialize_session
from core.theme import render_theme_control
from core.validators import validate_email, validate_required_fields
from database.db import get_connection, init_db


st.set_page_config(
    page_title="Sign in | AI Interviewer",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed",
)
init_db()
initialize_session()
theme = render_theme_control()

if st.session_state.user:
    st.switch_page("pages/candidate_details.py")

css_path = Path(__file__).resolve().parent.parent / "assets" / "auth.css"
st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)

with st.container(key=f"auth-layout-{theme}"):
    intro_column, form_column = st.columns([1.04, 0.96], gap="large")

    with intro_column:
        with st.container(key="auth-visual"):
            st.html(
                """
                <section class="auth-visual-content">
                  <div class="auth-brand">
                    <span class="auth-brand-mark" aria-hidden="true">✦</span>
                    <span>AI Interviewer</span>
                  </div>
                  <div class="auth-intro">
                    <p class="auth-kicker">YOUR PERSONAL AI INTERVIEW COACH</p>
                    <h1>Your Next Opportunity<br><span>Starts Here.</span></h1>
                    <p>Practice smarter with your personal AI interviewer.</p>
                  </div>
                  <div class="auth-preview" role="img" aria-label="Illustrated AI video interview preview">
                    <div class="auth-preview-bar">
                      <span class="auth-preview-dots"><i></i><i></i><i></i></span>
                      <span>VIDEO INTERVIEW PREVIEW</span>
                      <span>AI CONCEPT</span>
                    </div>
                    <div class="auth-person" aria-hidden="true">
                      <div class="auth-person-body">
                        <div class="auth-person-shirt"></div>
                        <div class="auth-person-tie"></div>
                        <div class="auth-person-lapel left"></div>
                        <div class="auth-person-lapel right"></div>
                      </div>
                      <div class="auth-person-neck"></div>
                      <div class="auth-person-face">
                        <div class="auth-person-hair"></div>
                        <span class="auth-person-eye left"></span>
                        <span class="auth-person-eye right"></span>
                        <span class="auth-person-smile"></span>
                      </div>
                    </div>
                    <div class="auth-preview-caption">Alex<small>AI INTERVIEWER · PREVIEW</small></div>
                    <span class="auth-preview-chip">Resume-aware practice</span>
                  </div>
                  <div class="auth-benefits">
                    <div class="auth-benefit"><span class="auth-benefit-icon">▤</span>Resume-based questions</div>
                    <div class="auth-benefit"><span class="auth-benefit-icon">▣</span>Realistic AI video interviews</div>
                    <div class="auth-benefit"><span class="auth-benefit-icon">✦</span>Intelligent performance feedback</div>
                  </div>
                  <p class="auth-visual-note">Practice at your pace. Your interview preview is illustrative, not a live session.</p>
                </section>
                """
            )

    with form_column:
        with st.container(key="auth-card"):
            st.markdown(
                """
                <div class="auth-card-heading">
                  <p class="auth-kicker">WELCOME TO YOUR PRACTICE SPACE</p>
                  <h2>Welcome Back</h2>
                  <p>Sign in to continue your interview journey.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            tab_login, tab_register = st.tabs(["Sign In", "Create Account"])

            with tab_login:
                with st.form("login_form"):
                    email = st.text_input("Email", placeholder="you@example.com")
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                    )
                    submitted = st.form_submit_button(
                        "Sign In",
                        type="primary",
                        use_container_width=True,
                    )
                if submitted:
                    error = validate_required_fields(
                        [("Email", email), ("Password", password)]
                    )
                    if error:
                        st.error(error)
                    elif not validate_email(email):
                        st.error("Enter a valid email address.")
                    else:
                        with get_connection() as conn:
                            user = conn.execute(
                                "SELECT * FROM users WHERE email=?",
                                (email.strip().lower(),),
                            ).fetchone()
                        if user and bcrypt.checkpw(
                            password.encode(),
                            user["password_hash"].encode(),
                        ):
                            st.session_state.user = {
                                "user_id": user["user_id"],
                                "name": user["name"],
                                "email": user["email"],
                            }
                            st.switch_page("pages/candidate_details.py")
                        else:
                            st.error("Invalid email or password.")

            with tab_register:
                with st.form("register_form"):
                    name = st.text_input("Full name", placeholder="Your name")
                    email = st.text_input(
                        "Email address",
                        placeholder="you@example.com",
                    )
                    password = st.text_input(
                        "Create password",
                        type="password",
                        placeholder="At least 8 characters",
                    )
                    confirm = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Enter the same password",
                    )
                    submitted = st.form_submit_button(
                        "Create Account",
                        type="primary",
                        use_container_width=True,
                    )
                if submitted:
                    error = validate_required_fields(
                        [("Full name", name), ("Email", email), ("Password", password)]
                    )
                    if error:
                        st.error(error)
                    elif not validate_email(email):
                        st.error("Enter a valid email address.")
                    elif len(password) < 8:
                        st.error("Password must contain at least 8 characters.")
                    elif password != confirm:
                        st.error("Passwords do not match.")
                    else:
                        email = email.strip().lower()
                        password_hash = bcrypt.hashpw(
                            password.encode(),
                            bcrypt.gensalt(),
                        ).decode()
                        try:
                            with get_connection() as conn:
                                conn.execute(
                                    """
                                    INSERT INTO users
                                    (user_id,name,email,password_hash,created_at)
                                    VALUES (?,?,?,?,?)
                                    """,
                                    (
                                        str(uuid.uuid4()),
                                        name.strip(),
                                        email,
                                        password_hash,
                                        datetime.now(timezone.utc).isoformat(),
                                    ),
                                )
                                conn.commit()
                            st.success("Account created. Sign in to continue.")
                        except sqlite3.IntegrityError:
                            st.error("An account already exists for this email.")
                        except sqlite3.Error:
                            st.error(
                                "The account could not be created. Please try again."
                            )

            st.markdown(
                """
                <div class="auth-privacy">
                  <span class="auth-privacy-mark" aria-hidden="true">◇</span>
                  <span>Your resume and spoken answers may be processed by Groq and Beyond Presence to provide interview practice and feedback. Your scores are guidance, not hiring decisions.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<p class="auth-card-foot"><a href="/?theme={theme}">← Back to AI Interviewer home</a></p>',
                unsafe_allow_html=True,
            )
