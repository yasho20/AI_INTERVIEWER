import html
import sqlite3
from pathlib import Path

import streamlit as st
from groq import APIError

from core.candidate_sidebar import render_candidate_sidebar
from core.interview_manager import save_answer
from core.session_state import initialize_session
from core.theme import render_theme_control
from services.beyond_presence_service import (
    BeyondPresenceError,
    list_agent_conversations,
    render_avatar,
    retrieve_interview_answers,
)
from services.evaluation_service import evaluate_answer
from services.groq_service import GroqConfigurationError, GroqResponseError


def refresh_interview_status() -> None:
    state = st.session_state
    try:
        conversations = list_agent_conversations(state.video_agent_id)
    except BeyondPresenceError as exc:
        state.beyond_presence_status_checked = True
        state.beyond_presence_status_error = str(exc)
        return

    state.beyond_presence_status_checked = True
    state.beyond_presence_status_error = ""
    if not conversations:
        state.beyond_presence_conversation_status = "not_started"
        state.synced_transcripts = {}
        state.transcript_synced = False
        return

    status_data = conversations[0].get("status")
    if isinstance(status_data, dict):
        status = status_data.get("type")
    elif isinstance(status_data, str):
        status = status_data
    else:
        status = None
    status = str(status).strip().casefold() if status else ""
    state.beyond_presence_conversation_status = status

    if status != "completed":
        state.synced_transcripts = {}
        state.transcript_synced = False
        return
    if state.transcript_synced:
        return

    try:
        state.synced_transcripts = retrieve_interview_answers(
            state.video_agent_id,
            state.questions,
        )
        state.transcript_synced = True
    except BeyondPresenceError as exc:
        state.synced_transcripts = {}
        state.transcript_synced = False
        state.beyond_presence_status_error = str(exc)


st.set_page_config(
    page_title="AI video interview",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed",
)
initialize_session()
theme = render_theme_control()

if not st.session_state.user:
    st.switch_page("app.py")
if (
    not st.session_state.session_id
    or not st.session_state.questions
    or not st.session_state.video_agent_id
):
    st.switch_page("pages/candidate_details.py")

css_path = Path(__file__).resolve().parent.parent / "assets" / "video_interview.css"
st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)
render_candidate_sidebar("interview")

questions = st.session_state.questions
total = len(questions)
candidate_name = html.escape(str(st.session_state.candidate_name))
target_role = html.escape(str(st.session_state.target_role))
conversation_status = st.session_state.beyond_presence_conversation_status
status_checked = st.session_state.beyond_presence_status_checked
status_error = st.session_state.beyond_presence_status_error
transcript_synced = st.session_state.transcript_synced
report_ready = conversation_status == "completed" and transcript_synced

with st.container(key=f"video-interview-page-{theme}"):
    st.markdown(
        f"""
        <header class="video-page-heading">
          <div class="video-heading-copy">
            <p class="video-kicker">AI-POWERED PRACTICE SESSION</p>
            <h1>Your AI Video Interview</h1>
            <p>Your personal AI interviewer is ready. Answer each question
            naturally and confidently.</p>
          </div>
          <div class="video-session-status">AI VIDEO INTERVIEW</div>
          <div class="video-candidate-meta">
            <span class="video-meta-chip"><small>CANDIDATE</small>{candidate_name}</span>
            <span class="video-meta-chip"><small>TARGET ROLE</small>{target_role}</span>
          </div>
        </header>
        """,
        unsafe_allow_html=True,
    )

    st.html(
        """
        <nav class="video-stepper" aria-label="Interview progress">
          <ol>
            <li class="is-complete"><span>✓</span><small>Profile &amp; Resume</small></li>
            <li class="is-current"><span>2</span><small>Live Video Interview</small></li>
            <li><span>3</span><small>Final Report</small></li>
          </ol>
          <div class="video-step-line"><span></span></div>
        </nav>
        """
    )

    with st.container(key="video-avatar-card"):
        st.html(
            """
            <div class="avatar-window-heading">
              <div class="avatar-name">
                <span class="avatar-brand-mark">✦</span>
                <span>AI Interviewer<small>BEYOND PRESENCE</small></span>
              </div>
              <span class="avatar-video-label">VIDEO SESSION</span>
            </div>
            """
        )
        render_avatar(st.session_state.video_agent_url)

    with st.container(key="interview-actions"):
        if status_checked and conversation_status:
            status_label = (
                "No conversation found yet."
                if conversation_status == "not_started"
                else f"Session status: {conversation_status.replace('_', ' ')}"
            )
            st.caption(status_label)
        if status_error:
            st.warning(status_error)

        if st.button(
            "Generate Interview Report"
            if report_ready
            else (
                "Retry transcript sync"
                if conversation_status == "completed"
                else "Check interview status"
            ),
            type="primary" if report_ready else "secondary",
            key="generate_interview_report" if report_ready else "check_interview_status",
        ):
            if not report_ready:
                refresh_interview_status()
                st.rerun()

            try:
                with st.spinner(
                    "Evaluating your answers and preparing your report..."
                ):
                    transcripts = st.session_state.synced_transcripts
                    if not transcripts:
                        st.warning(
                            "No spoken answers could be matched to the prepared "
                            "questions. Those questions will be marked unavailable "
                            "in the report."
                        )
                    for index in range(total):
                        transcript = transcripts.get(index, "")
                        existing = st.session_state.answers.get(index)
                        if existing is None:
                            answer_status = "answered" if transcript else "unavailable"
                            answer_id = save_answer(
                                st.session_state.session_id,
                                index,
                                transcript,
                                answer_status,
                            )
                            st.session_state.answers[index] = {
                                "status": answer_status,
                                "transcript": transcript,
                                "evaluation": None,
                                "answer_id": answer_id,
                            }

                        answer = st.session_state.answers[index]
                        if (
                            answer["status"] == "answered"
                            and answer["evaluation"] is None
                        ):
                            answer["evaluation"] = evaluate_answer(
                                st.session_state.session_id,
                                index,
                                questions[index]["question"],
                                answer["transcript"],
                                st.session_state.resume_text,
                                st.session_state.target_role,
                            )

                st.session_state.current_question = total
                st.rerun()
            except (
                APIError,
                GroqConfigurationError,
                GroqResponseError,
                sqlite3.Error,
                ValueError,
            ) as exc:
                st.error(
                    "The report could not be fully generated. Captured answers are "
                    f"preserved; retry this action. Details: {exc}"
                )

if st.session_state.current_question >= total:
    st.switch_page("pages/results.py")
