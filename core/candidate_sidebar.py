from __future__ import annotations

import html
from pathlib import Path

import streamlit as st


_PROJECT_ROOT = Path(__file__).resolve().parent.parent


def render_candidate_sidebar(active_page: str) -> None:
    theme = "light" if st.session_state.get("app_light_theme") else "dark"
    user = st.session_state.user
    display_name = str(user.get("name") or "Candidate").strip()
    email = str(user.get("email") or "Signed in account").strip()
    initials = "".join(part[0] for part in display_name.split()[:2]).upper() or "C"

    questions = st.session_state.get("questions")
    questions = questions if isinstance(questions, list) else []
    interview_ready = bool(
        st.session_state.get("session_id")
        and st.session_state.get("video_agent_id")
        and questions
    )
    current_question = st.session_state.get("current_question")
    report_ready = bool(
        interview_ready
        and st.session_state.get("transcript_synced")
        and st.session_state.get("beyond_presence_conversation_status")
        == "completed"
        and isinstance(current_question, int)
        and not isinstance(current_question, bool)
        and current_question >= len(questions)
    )

    css_path = _PROJECT_ROOT / "assets" / "candidate_sidebar.css"
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )

    with st.sidebar:
        with st.container(key=f"candidate-workflow-sidebar-{theme}"):
            st.markdown(
                f"""
                <div class="candidate-sidebar-brand">
                  <span class="candidate-sidebar-logo" aria-hidden="true">✦</span>
                  <span>
                    <strong>AI Interviewer</strong>
                    <small>VIDEO INTERVIEW STUDIO</small>
                  </span>
                </div>
                <div class="candidate-sidebar-divider"></div>
                <p class="candidate-sidebar-label">YOUR WORKSPACE</p>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key=f"candidate-workflow-menu-{theme}"):
                if st.button(
                    "Profile & Resume",
                    key="candidate_menu_setup",
                    icon=":material/person_edit:",
                    type="primary" if active_page == "setup" else "secondary",
                    use_container_width=True,
                ) and active_page != "setup":
                    st.switch_page("pages/candidate_details.py")
                if st.button(
                    "Live Video Interview",
                    key="candidate_menu_interview",
                    icon=":material/videocam:",
                    disabled=not interview_ready,
                    type="primary" if active_page == "interview" else "secondary",
                    use_container_width=True,
                ) and active_page != "interview":
                    st.switch_page("pages/video_interview.py")
                if st.button(
                    "Final Report",
                    key="candidate_menu_report",
                    icon=":material/assignment_turned_in:",
                    disabled=not report_ready,
                    type="primary" if active_page == "report" else "secondary",
                    use_container_width=True,
                ) and active_page != "report":
                    st.switch_page("pages/results.py")

            st.markdown(
                f"""
                <div class="candidate-sidebar-note">
                  <span class="candidate-sidebar-note-icon" aria-hidden="true">✧</span>
                  <p>Your resume and target role help personalise your live interview.</p>
                </div>
                <div class="candidate-sidebar-account">
                  <span class="candidate-sidebar-avatar">{html.escape(initials)}</span>
                  <span class="candidate-sidebar-user">
                    <strong>{html.escape(display_name)}</strong>
                    <small>{html.escape(email)}</small>
                  </span>
                  <span class="candidate-sidebar-online" title="Signed in"></span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key=f"candidate-signout-{theme}"):
                if st.button(
                    "Sign out",
                    key="candidate_sidebar_signout",
                    use_container_width=True,
                ):
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()
