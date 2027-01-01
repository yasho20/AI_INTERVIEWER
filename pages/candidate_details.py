from __future__ import annotations

import hashlib
import time
import uuid
from pathlib import Path
from typing import Any, Callable

import streamlit as st

from config.settings import MAX_RESUME_MB
from core.candidate_sidebar import render_candidate_sidebar
from core.interview_manager import create_session, save_questions
from core.session_state import initialize_session
from core.theme import render_theme_control
from core.validators import validate_required_fields
from services.beyond_presence_service import (
    BeyondPresenceError,
    create_interview_agent,
)
from services.question_service import (
    INTRODUCTION_QUESTION,
    analyze_resume,
    generate_questions,
)
from services.resume_service import extract_resume_text


ROLE_OPTIONS = (
    "Python Developer",
    "Java Developer",
    "Data Analyst",
    "Data Scientist",
    "Web Developer",
    "AI/ML Engineer",
    "Software Developer",
    "Other",
)

PREPARATION_STAGES = (
    (
        "Reading Your Resume",
        "Extracting text from the uploaded file and checking that it is readable.",
    ),
    (
        "Analysing Your Profile",
        "Using Groq to identify the skills, education, projects, and experience in your resume.",
    ),
    (
        "Generating Interview Questions",
        "Creating resume-based, role-related, technical, and problem-solving questions.",
    ),
    (
        "Preparing Your AI Interviewer",
        "Checking the Beyond Presence video configuration and saving your interview session.",
    ),
)


def _run_stage(
    index: int,
    title: str,
    description: str,
    operation: Callable[[], None],
    progress: Any,
) -> bool:
    stage_key = str(index)
    completed = st.session_state.preparation_completed
    status_label = f"Stage {index}: {title}"

    if completed.get(stage_key):
        status = st.status(status_label, state="complete", expanded=False)
        status.write("Completed successfully.")
        completed_count = sum(completed.values())
        progress.progress(
            completed_count / len(PREPARATION_STAGES),
            text=f"{completed_count} of {len(PREPARATION_STAGES)} stages complete",
        )
        return True

    status = st.status(status_label, expanded=True)
    status.write(description)
    try:
        operation()
    except Exception as exc:
        status.update(
            label=f"{status_label} — needs attention",
            state="error",
            expanded=True,
        )
        st.session_state.preparation_error_stage = title
        st.session_state.preparation_error = (
            str(exc).strip() or "An unexpected error occurred."
        )
        return False

    completed[stage_key] = True
    completed_count = sum(completed.values())
    status.update(label=status_label, state="complete", expanded=False)
    progress.progress(
        completed_count / len(PREPARATION_STAGES),
        text=f"{completed_count} of {len(PREPARATION_STAGES)} stages complete",
    )
    return True


def _render_preparation() -> None:
    st.markdown(
        """
        <style>
        .stApp {
          --app-background: #080b18 !important;
          --app-foreground: #f5f6ff !important;
          --app-surface: #11172a !important;
          --app-border: rgba(179, 190, 255, .18) !important;
          --app-color-scheme: dark !important;
          background: #080b18 !important;
        }
        [data-testid="stSidebar"], .st-key-app-theme-control {
          display: none !important;
        }
        [data-testid="stMainBlockContainer"] {
          max-width: none !important;
          padding: 0 16px 24px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="preparation-screen"):
        st.html(
            """
            <section class="prep-hero">
              <div class="prep-neural" aria-hidden="true">
                <span class="prep-neural-core">✦</span>
                <i class="prep-node prep-node-one"></i>
                <i class="prep-node prep-node-two"></i>
                <i class="prep-node prep-node-three"></i>
                <i class="prep-node prep-node-four"></i>
                <i class="prep-spark prep-spark-one">✦</i>
                <i class="prep-spark prep-spark-two">✧</i>
              </div>
              <p class="prep-powered">POWERED BY GROQ AI</p>
              <h1>Preparing Your Interview...</h1>
              <p class="prep-subtitle">Please wait while our AI analyses your profile
              and creates a personalised interview experience just for you.</p>
            </section>
            """
        )

        completed = st.session_state.preparation_completed
        completed_count = sum(completed.values())
        progress = st.progress(
            completed_count / len(PREPARATION_STAGES),
            text=f"{completed_count} of {len(PREPARATION_STAGES)} stages complete",
        )

        with st.container(key="preparation-stage-card"):
            for index, (title, description) in enumerate(PREPARATION_STAGES, start=1):
                if index == 1:
                    def read_resume() -> None:
                        content = st.session_state.get("resume_upload_bytes")
                        if not content:
                            raise ValueError(
                                "The uploaded file is unavailable. Return to the form "
                                "and upload your resume again."
                            )
                        text = extract_resume_text(
                            st.session_state.resume_filename,
                            content,
                        )
                        if not text.strip():
                            raise ValueError(
                                "No readable text was found in the uploaded resume."
                            )
                        st.session_state.resume_text = text
                        st.session_state.pop("resume_upload_bytes", None)

                    operation = read_resume
                elif index == 2:
                    def analyse_profile() -> None:
                        st.session_state.resume_summary = analyze_resume(
                            st.session_state.resume_text,
                            st.session_state.target_role,
                        )

                    operation = analyse_profile
                elif index == 3:
                    def generate_interview_questions() -> None:
                        questions = generate_questions(
                            st.session_state.resume_text,
                            st.session_state.resume_summary,
                            st.session_state.target_role,
                        )
                        if (
                            not questions
                            or questions[0]["question"].strip().casefold()
                            != INTRODUCTION_QUESTION.casefold()
                        ):
                            raise ValueError(
                                "The generated interview must begin with "
                                f"“{INTRODUCTION_QUESTION}”"
                            )
                        st.session_state.questions = questions

                    operation = generate_interview_questions
                else:
                    def prepare_video_interviewer() -> None:
                        if not st.session_state.video_agent_id:
                            agent_id, agent_url = create_interview_agent(
                                st.session_state.target_role,
                                st.session_state.questions,
                            )
                            if not agent_id or not agent_url:
                                raise BeyondPresenceError(
                                    "Beyond Presence did not return a usable "
                                    "video interviewer session."
                                )
                            st.session_state.video_agent_id = agent_id
                            st.session_state.video_agent_url = agent_url

                        session_id = st.session_state.session_id
                        if not session_id:
                            session_id = str(uuid.uuid4())
                            st.session_state.session_id = session_id
                        create_session(
                            st.session_state.user["user_id"],
                            st.session_state.candidate_name,
                            st.session_state.target_role,
                            st.session_state.resume_filename,
                            st.session_state.resume_text,
                            st.session_state.resume_summary,
                            session_id=session_id,
                        )
                        if not st.session_state.questions_saved:
                            save_questions(session_id, st.session_state.questions)
                            st.session_state.questions_saved = True

                    operation = prepare_video_interviewer

                if not _run_stage(index, title, description, operation, progress):
                    st.error(
                        f"{title} failed: {st.session_state.preparation_error}"
                    )
                    retry_column, edit_column = st.columns(2)
                    with retry_column:
                        if st.button(
                            "Retry",
                            type="primary",
                            use_container_width=True,
                            key="retry_preparation",
                        ):
                            st.session_state.preparation_error = ""
                            st.session_state.preparation_error_stage = ""
                            st.rerun()
                    with edit_column:
                        if st.button(
                            "Edit details or resume",
                            use_container_width=True,
                            key="edit_preparation_inputs",
                        ):
                            st.session_state.preparing_interview = False
                            st.session_state.preparation_error = ""
                            st.session_state.preparation_error_stage = ""
                            st.rerun()
                    st.stop()

        st.html(
            """
            <section class="prep-ready" role="status">
              <span class="prep-ready-check" aria-hidden="true">✓</span>
              <h2>Your AI interviewer is ready!</h2>
              <p>Starting your live video interview...</p>
            </section>
            """
        )
        time.sleep(1)
        st.switch_page("pages/video_interview.py")


st.set_page_config(
    page_title="Candidate details",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="collapsed",
)
initialize_session()
theme = render_theme_control()

if not st.session_state.user:
    st.switch_page("app.py")

css_path = Path(__file__).resolve().parent.parent / "assets" / "candidate.css"
st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)

if st.session_state.preparing_interview:
    _render_preparation()
    st.stop()

render_candidate_sidebar("setup")

if "candidate_name_input" not in st.session_state:
    st.session_state.candidate_name_input = (
        st.session_state.candidate_name or st.session_state.user["name"]
    )
if "target_role_choice" not in st.session_state:
    saved_role = st.session_state.target_role
    st.session_state.target_role_choice = (
        saved_role if saved_role in ROLE_OPTIONS else ("Other" if saved_role else None)
    )
    if saved_role and saved_role not in ROLE_OPTIONS:
        st.session_state.custom_target_role = saved_role

with st.container(key=f"candidate-layout-{theme}"):
    st.markdown(
        """
        <header class="candidate-heading">
          <p class="candidate-kicker">YOUR INTERVIEW STARTS HERE</p>
          <h1>Tell us about your next role.</h1>
          <p>We’ll personalise your video-interview questions using your resume
          and the job role you choose.</p>
        </header>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="candidate-card"):
        st.html(
            """
            <section class="candidate-progress" aria-label="Interview setup progress">
              <div class="candidate-progress-line"><span></span></div>
              <ol>
                <li class="is-current"><span>1</span><small>Profile &amp; resume</small></li>
                <li><span>2</span><small>Live video interview</small></li>
                <li><span>3</span><small>Final report</small></li>
              </ol>
            </section>
            """
        )

        st.markdown(
            """
            <div class="candidate-card-heading">
              <h2>Candidate details</h2>
              <p>Choose your target role and add the resume you’d like to practise with.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        name = st.text_input(
            "Candidate name",
            key="candidate_name_input",
            placeholder="Enter your name",
        )
        selected_role = st.selectbox(
            "Target job role",
            ROLE_OPTIONS,
            index=None,
            placeholder="Select your target role",
            key="target_role_choice",
        )
        custom_role = ""
        if selected_role == "Other":
            custom_role = st.text_input(
                "Your target job role",
                key="custom_target_role",
                placeholder="For example: Cloud Engineer",
            )

        uploaded = st.file_uploader(
            "Resume (PDF or DOCX)",
            type=["pdf", "docx"],
            help=f"PDF or DOCX, maximum {MAX_RESUME_MB} MB",
            key="resume_upload_widget",
        )

        if st.button(
            "Start AI Video Interview →",
            type="primary",
            use_container_width=True,
            key="start_video_interview",
        ):
            target_role = (
                custom_role.strip()
                if selected_role == "Other"
                else (selected_role or "")
            )
            error = validate_required_fields(
                [("Candidate name", name), ("Target job role", target_role)]
            )
            if error:
                st.error(error)
            elif uploaded is None:
                st.error("Upload your resume before starting the video interview.")
            elif uploaded.size > MAX_RESUME_MB * 1024 * 1024:
                st.error(f"The resume exceeds the configured {MAX_RESUME_MB} MB limit.")
            elif not uploaded.name.lower().endswith((".pdf", ".docx")):
                st.error("Unsupported resume file. Upload a PDF or DOCX.")
            else:
                resume_bytes = uploaded.getvalue()
                fingerprint_data = (
                    f"{name.strip().casefold()}\0{target_role.casefold()}\0"
                    f"{uploaded.name.casefold()}\0"
                    f"{hashlib.sha256(resume_bytes).hexdigest()}"
                )
                fingerprint = hashlib.sha256(
                    fingerprint_data.encode("utf-8")
                ).hexdigest()

                st.session_state.candidate_name = name.strip()
                st.session_state.target_role = target_role
                if fingerprint != st.session_state.preparation_fingerprint:
                    st.session_state.update(
                        {
                            "resume_text": "",
                            "resume_summary": None,
                            "resume_filename": uploaded.name,
                            "questions": [],
                            "current_question": 0,
                            "answers": {},
                            "session_id": None,
                            "video_agent_id": None,
                            "video_agent_url": "",
                            "questions_saved": False,
                            "synced_transcripts": {},
                            "transcript_synced": False,
                            "beyond_presence_conversation_status": "",
                            "beyond_presence_status_checked": False,
                            "beyond_presence_status_error": "",
                            "final_report": None,
                            "final_report_error": "",
                            "preparation_completed": {},
                            "preparation_error": "",
                            "preparation_error_stage": "",
                            "preparation_fingerprint": fingerprint,
                            "resume_upload_bytes": resume_bytes,
                        }
                    )
                elif not st.session_state.preparation_completed.get("1"):
                    st.session_state.resume_upload_bytes = resume_bytes

                st.session_state.preparing_interview = True
                st.rerun()
