from __future__ import annotations

from pathlib import Path

import streamlit as st


_DEMO_QUESTIONS = (
    {
        "question": "Tell me about yourself.",
        "answer": (
            "I’m a Python developer who enjoys turning practical problems into "
            "reliable software. In my recent project, I built a small data service "
            "with clear API boundaries and automated tests."
        ),
    },
    {
        "question": "Describe a Python project you are proud of.",
        "answer": (
            "I built a task-tracking API using FastAPI and SQLite. I separated the "
            "routing and data layers, added input validation, and wrote tests for "
            "the main user flows."
        ),
    },
    {
        "question": "How would you investigate a slow API endpoint?",
        "answer": (
            "I would reproduce the delay, inspect request traces and database "
            "queries, then measure the suspected bottleneck. I’d make one focused "
            "change and compare the results with the same test."
        ),
    },
)

_SAMPLE_SCORES = (
    ("Technical correctness", 4.0),
    ("Answer relevance", 4.3),
    ("Communication clarity", 4.1),
    ("Completeness", 3.8),
    ("Problem-solving ability", 4.0),
)


def _move_question(step: int) -> None:
    current = st.session_state.get("public_demo_question_index", 0)
    if not isinstance(current, int) or isinstance(current, bool):
        current = 0
    st.session_state.public_demo_question_index = max(
        0,
        min(current + step, len(_DEMO_QUESTIONS) - 1),
    )
    st.session_state.public_demo_answer_visible = False


def _toggle_sample_answer() -> None:
    st.session_state.public_demo_answer_visible = not st.session_state.get(
        "public_demo_answer_visible",
        False,
    )


def _show_sample_report() -> None:
    st.session_state.public_demo_show_report = True


def _restart_demo() -> None:
    st.session_state.public_demo_question_index = 0
    st.session_state.public_demo_answer_visible = False
    st.session_state.public_demo_show_report = False


def _render_report() -> None:
    st.markdown(
        """
        <section class="demo-report-header">
          <p class="demo-eyebrow">SAMPLE ASSESSMENT · FICTIONAL DATA</p>
          <h1>Interview Performance Report</h1>
          <p>This example shows the kind of feedback a completed interview can include.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="demo-report-score-card"):
        score_column, summary_column = st.columns([0.75, 1.6], gap="large")
        with score_column:
            st.markdown(
                """
                <div class="demo-score-ring" role="img"
                     aria-label="Illustrative sample score: 82 out of 100">
                  <div><strong>82</strong><span>OF 100</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with summary_column:
            st.markdown(
                """
                <div class="demo-score-copy">
                  <p class="demo-eyebrow">ILLUSTRATIVE RESULT</p>
                  <h2>Clear foundations, with room to add detail.</h2>
                  <p>This fictional candidate gave relevant answers and explained
                  their approach clearly. Adding measurable project outcomes could
                  make their examples stronger.</p>
                  <span class="demo-sample-pill">Sample only · Not a real assessment</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown('<h2 class="demo-section-title">Question rubric</h2>', unsafe_allow_html=True)
    score_columns = st.columns(5)
    for column, (label, score) in zip(score_columns, _SAMPLE_SCORES):
        with column:
            st.metric(label, f"{score:.1f} / 5")

    strengths_column, growth_column = st.columns(2, gap="medium")
    with strengths_column:
        with st.container(key="demo-strength-card"):
            st.markdown(
                """
                <h3>Strengths demonstrated</h3>
                <ul>
                  <li>Explains technical work in a clear sequence.</li>
                  <li>Connects answers to concrete project examples.</li>
                  <li>Shows a measurement-first debugging approach.</li>
                </ul>
                """,
                unsafe_allow_html=True,
            )
    with growth_column:
        with st.container(key="demo-growth-card"):
            st.markdown(
                """
                <h3>Suggested next steps</h3>
                <ul>
                  <li>Add measurable outcomes to project explanations.</li>
                  <li>Practise describing trade-offs and edge cases.</li>
                  <li>Use a concise situation, action, result structure.</li>
                </ul>
                """,
                unsafe_allow_html=True,
            )

    left, right = st.columns([1, 1])
    with left:
        st.button(
            "Replay sample interview",
            key="restart_public_demo",
            on_click=_restart_demo,
            use_container_width=True,
        )
    with right:
        st.link_button(
            "Start a real interview",
            "/login",
            type="primary",
            use_container_width=True,
        )


def render_demo_page(theme: str = "dark") -> None:
    css_path = Path(__file__).resolve().parent.parent / "assets" / "demo.css"
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )
    st.session_state.setdefault("public_demo_question_index", 0)
    st.session_state.setdefault("public_demo_answer_visible", False)
    st.session_state.setdefault("public_demo_show_report", False)

    with st.container(key=f"public-demo-{theme}"):
        st.markdown(
            """
            <header class="demo-topbar">
              <a class="demo-brand" href="/"><span>✦</span>AI Interviewer</a>
              <span class="demo-mode-chip"><i></i> INTERACTIVE DEMO · SAMPLE DATA</span>
              <a class="demo-home-link" href="/">Back to landing page</a>
            </header>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="demo-disclaimer" role="note">
              <strong>Safe preview:</strong> fictional candidate and responses.
              No sign-in, personal details, camera, microphone, or AI service calls.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.public_demo_show_report:
            _render_report()
        else:
            index = st.session_state.public_demo_question_index
            if not isinstance(index, int) or isinstance(index, bool):
                index = 0
            index = max(0, min(index, len(_DEMO_QUESTIONS) - 1))
            question = _DEMO_QUESTIONS[index]

            st.markdown(
                """
                <section class="demo-page-heading">
                  <p class="demo-eyebrow">EXPLORE THE EXPERIENCE</p>
                  <h1>See how a practice interview works.</h1>
                  <p>Step through a fictional interview, reveal sample answers,
                  then preview the learning report.</p>
                </section>
                """,
                unsafe_allow_html=True,
            )

            interview_column, profile_column = st.columns([1.55, 0.85], gap="large")
            with interview_column:
                with st.container(key="demo-interview-card"):
                    st.markdown(
                        """
                        <div class="demo-video-stage">
                          <span class="demo-video-label">SIMULATED INTERVIEW · NOT LIVE</span>
                          <div class="demo-avatar-orbit">
                            <span class="demo-avatar-mark">AI</span>
                          </div>
                          <strong>Alex Morgan</strong>
                          <small>FICTIONAL CANDIDATE · PYTHON DEVELOPER</small>
                          <p>No live camera or microphone is used in this demo.</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f"""
                        <div class="demo-question">
                          <span>QUESTION {index + 1} OF {len(_DEMO_QUESTIONS)}</span>
                          <h2>{question['question']}</h2>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.progress(
                        (index + 1) / len(_DEMO_QUESTIONS),
                        text=f"Sample walkthrough · {index + 1} of {len(_DEMO_QUESTIONS)}",
                    )
                    if st.session_state.public_demo_answer_visible:
                        st.markdown(
                            f"""
                            <div class="demo-answer">
                              <span>SAMPLE RESPONSE · FICTIONAL</span>
                              <p>{question['answer']}</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    previous_column, answer_column, next_column = st.columns(
                        [0.8, 1.25, 0.8],
                        gap="small",
                    )
                    with previous_column:
                        st.button(
                            "Previous",
                            key="demo_previous_question",
                            disabled=index == 0,
                            on_click=_move_question,
                            args=(-1,),
                            use_container_width=True,
                        )
                    with answer_column:
                        st.button(
                            "Hide sample response"
                            if st.session_state.public_demo_answer_visible
                            else "Reveal sample response",
                            key="demo_toggle_answer",
                            on_click=_toggle_sample_answer,
                            use_container_width=True,
                        )
                    with next_column:
                        st.button(
                            "Next",
                            key="demo_next_question",
                            disabled=index == len(_DEMO_QUESTIONS) - 1,
                            on_click=_move_question,
                            args=(1,),
                            use_container_width=True,
                        )

                    if index == len(_DEMO_QUESTIONS) - 1:
                        st.button(
                            "View Sample Report",
                            key="view_public_demo_report",
                            type="primary",
                            on_click=_show_sample_report,
                            use_container_width=True,
                        )

            with profile_column:
                with st.container(key="demo-profile-card"):
                    st.markdown(
                        """
                        <p class="demo-eyebrow">SAMPLE PROFILE</p>
                        <h2>Alex Morgan</h2>
                        <p class="demo-profile-role">Python Developer</p>
                        <div class="demo-profile-divider"></div>
                        <p class="demo-profile-label">RESUME SNAPSHOT</p>
                        <p class="demo-profile-copy">Python · FastAPI · SQLite ·
                        Automated testing · API design</p>
                        <div class="demo-profile-divider"></div>
                        <p class="demo-profile-label">WHAT THIS WALKTHROUGH SHOWS</p>
                        <ul>
                          <li>One question at a time</li>
                          <li>Sample answer feedback</li>
                          <li>Question rubric and learning steps</li>
                        </ul>
                        """,
                        unsafe_allow_html=True,
                    )
                st.link_button(
                    "Create an account to practise",
                    "/login",
                    type="primary",
                    use_container_width=True,
                )
