import html
import json
import math
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import streamlit as st
from groq import APIError

from core.candidate_sidebar import render_candidate_sidebar
from core.scoring import calculate_overall_score
from core.session_state import initialize_session
from core.theme import render_theme_control
from database.db import get_connection
from services.evaluation_service import generate_report
from services.groq_service import GroqConfigurationError, GroqResponseError
from services.report_pdf import build_interview_report_pdf


_DIMENSIONS = (
    ("Technical correctness", "technical_correctness"),
    ("Answer relevance", "answer_relevance"),
    ("Communication clarity", "communication_clarity"),
    ("Completeness", "completeness"),
    ("Problem-solving ability", "problem_solving"),
)


def _record_value(record: Any, key: str) -> Any:
    try:
        return record[key]
    except (IndexError, KeyError, TypeError):
        return None


def _text(value: Any, fallback: str = "") -> str:
    if isinstance(value, str):
        return value.strip() or fallback
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return fallback


def _text_items(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if not isinstance(value, (list, tuple)):
        return []
    items = []
    for item in value:
        if isinstance(item, str) and item.strip():
            items.append(item.strip())
        elif isinstance(item, dict):
            item_text = _text(item.get("text"))
            if item_text:
                items.append(item_text)
    return items


def _safe_score(value: Any) -> float | None:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(float(value))
        or not 0 <= float(value) <= 5
    ):
        return None
    return float(value)


def _format_date(value: Any) -> str:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return "Date not available"
    else:
        return "Date not available"
    return parsed.astimezone().strftime("%d %b %Y") if parsed.tzinfo else parsed.strftime("%d %b %Y")


def _answer_for(answers: dict[Any, Any], index: int) -> dict[str, Any]:
    answer = answers.get(index, answers.get(str(index)))
    return answer if isinstance(answer, dict) else {}


def _evaluation_for(answer: dict[str, Any]) -> dict[str, Any]:
    evaluation = answer.get("evaluation")
    return evaluation if isinstance(evaluation, dict) else {}


def _roadmap_items(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, (list, tuple)):
        return []
    roadmap = []
    for item in value:
        if isinstance(item, dict):
            topic = _text(item.get("topic"))
            next_steps = _text(item.get("next_steps"))
            priority = _text(item.get("priority"))
            if topic or next_steps:
                roadmap.append(
                    {
                        "topic": topic or "Topic not specified",
                        "priority": priority or "Priority not specified",
                        "next_steps": next_steps,
                    }
                )
        elif isinstance(item, str) and item.strip():
            roadmap.append(
                {
                    "topic": item.strip(),
                    "priority": "Priority not specified",
                    "next_steps": "",
                }
            )
    return roadmap


def _render_analysis_card(title: str, icon: str, items: list[str], key: str) -> None:
    with st.container(key=key):
        st.markdown(
            f"""
            <div class="analysis-card-heading">
              <span class="analysis-icon">{icon}</span>
              <h3>{html.escape(title)}</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if items:
            for item in items:
                st.markdown(
                    f'<p class="analysis-list-item">{html.escape(item)}</p>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<p class="analysis-empty">No information was returned for this section.</p>',
                unsafe_allow_html=True,
            )


def _corrections(evaluation: dict[str, Any]) -> list[tuple[str, str]]:
    corrections: list[tuple[str, str]] = []
    mistakes = evaluation.get("mistakes")
    if isinstance(mistakes, (list, tuple)):
        for item in mistakes:
            if isinstance(item, dict):
                candidate_statement = _text(item.get("candidate_statement"))
                correction = _text(item.get("correction"))
                if correction:
                    corrections.append((candidate_statement, correction))
            elif isinstance(item, str) and item.strip():
                corrections.append(("", item.strip()))

    corrected_answer = _text(evaluation.get("corrected_answer"))
    if corrected_answer:
        corrections.append(("", corrected_answer))
    return corrections


def _question_report_data(
    index: int,
    question_data: Any,
    answers: dict[Any, Any],
) -> dict[str, Any]:
    question = (
        _text(question_data.get("question"), "Question not available")
        if isinstance(question_data, dict)
        else "Question not available"
    )
    answer = _answer_for(answers, index)
    evaluation = _evaluation_for(answer)
    raw_scores = evaluation.get("scores")
    raw_scores = raw_scores if isinstance(raw_scores, dict) else {}
    dimensions = {
        label: _safe_score(raw_scores.get(key))
        for label, key in _DIMENSIONS
    }
    return {
        "question": question,
        "answer": _text(answer.get("transcript")),
        "score": _safe_score(evaluation.get("question_score")),
        "dimensions": dimensions,
        "evaluation": evaluation,
        "corrections": _corrections(evaluation),
    }


st.set_page_config(page_title="AI Interview Report", page_icon="📊", layout="wide")
initialize_session()
theme = render_theme_control()

if not st.session_state.user:
    st.switch_page("app.py")
if not st.session_state.session_id:
    st.switch_page("pages/candidate_details.py")

css_path = Path(__file__).resolve().parent.parent / "assets" / "report.css"
st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)
render_candidate_sidebar("report")

with get_connection() as conn:
    session = conn.execute(
        "SELECT * FROM interview_sessions WHERE session_id=? AND user_id=?",
        (st.session_state.session_id, st.session_state.user["user_id"]),
    ).fetchone()

if session is None:
    st.error("This interview session is not available to the signed-in user.")
    st.stop()

questions_value = st.session_state.questions
questions = questions_value if isinstance(questions_value, list) else []
answers_value = st.session_state.answers
answers = answers_value if isinstance(answers_value, dict) else {}
evaluations: dict[int, dict[str, Any]] = {}
question_scores: list[float] = []
unavailable_count = 0

for index, question in enumerate(questions):
    answer = _answer_for(answers, index)
    if answer.get("status") != "answered":
        unavailable_count += 1
    evaluation = _evaluation_for(answer)
    if evaluation:
        evaluations[index] = evaluation
        score = _safe_score(evaluation.get("question_score"))
        if score is not None:
            question_scores.append(score)

evaluated_count = len(evaluations)
overall_score = calculate_overall_score(question_scores) if question_scores else None
candidate_name = _text(
    st.session_state.candidate_name,
    _text(_record_value(session, "candidate_name"), "Candidate"),
)
target_role = _text(
    st.session_state.target_role,
    _text(_record_value(session, "target_role"), "Role not provided"),
)
interview_date = _format_date(
    _record_value(session, "completed_at") or _record_value(session, "created_at")
)

report_key = "final_report"
stored_report = st.session_state.get(report_key)
report_generation_error = st.session_state.get("final_report_error", "")
if isinstance(stored_report, dict):
    report = stored_report
elif evaluations:
    try:
        generated = generate_report(
            candidate_name,
            target_role,
            (
                st.session_state.resume_summary
                if isinstance(st.session_state.resume_summary, dict)
                else {}
            ),
            questions,
            answers,
            overall_score,
        )
        if not isinstance(generated, dict):
            raise ValueError("The AI report service returned an invalid report.")
        report = generated
        st.session_state[report_key] = generated
        st.session_state.final_report_error = ""
        report_generation_error = ""
    except (
        APIError,
        GroqConfigurationError,
        GroqResponseError,
        TypeError,
        ValueError,
    ) as exc:
        report = {}
        report_generation_error = str(exc)
        st.session_state[report_key] = {}
        st.session_state.final_report_error = report_generation_error
else:
    report = {}
    st.session_state[report_key] = {}
    st.session_state.final_report_error = ""

strengths = _text_items(report.get("strengths"))
weaknesses = _text_items(report.get("weaknesses"))
missing_skills = _text_items(report.get("missing_role_skills"))
resume_suggestions = _text_items(report.get("resume_suggestions"))
mistakes_summary = _text_items(report.get("mistakes_summary"))
roadmap = _roadmap_items(report.get("learning_roadmap"))

performance_summary = (
    f"{len(question_scores)} question scores contribute to this result. "
    "Skipped and unavailable answers are excluded."
    if overall_score is not None
    else "No valid question scores are available, so an overall score is not shown."
)
score_display = f"{overall_score:.1f}%" if overall_score is not None else "N/A"
ring_circumference = 251.2
ring_offset = (
    ring_circumference * (1 - overall_score / 100)
    if overall_score is not None
    else ring_circumference
)

pdf_questions = []
for index, question_data in enumerate(questions):
    question_info = _question_report_data(index, question_data, answers)
    evaluation = question_info["evaluation"]
    feedback_parts = [
        _text(evaluation.get("improvement_suggestion")),
        *_text_items(evaluation.get("strengths")),
        *_text_items(evaluation.get("weaknesses")),
    ]
    pdf_questions.append(
        {
            "question": question_info["question"],
            "answer": question_info["answer"],
            "score": question_info["score"],
            "dimensions": question_info["dimensions"],
            "feedback": "\n".join(part for part in feedback_parts if part),
            "corrections": [
                f"Candidate: {candidate_statement}\nCorrection: {correction}"
                if candidate_statement
                else correction
                for candidate_statement, correction in question_info["corrections"]
            ],
        }
    )

pdf_roadmap = [
    f"{item['topic']} — {item['priority']}"
    + (f": {item['next_steps']}" if item["next_steps"] else "")
    for item in roadmap
]
pdf_data = {
    "candidate_name": candidate_name,
    "target_role": target_role,
    "interview_date": interview_date,
    "overall_score": overall_score,
    "evaluated_count": evaluated_count,
    "unavailable_count": unavailable_count,
    "performance_summary": performance_summary,
    "analysis_sections": {
        "Strengths demonstrated": strengths,
        "Areas for improvement": weaknesses,
        "Missing role-related skills": missing_skills,
        "Personalised learning roadmap": pdf_roadmap,
        "Resume improvement suggestions": resume_suggestions,
        "Mistakes summary": mistakes_summary,
    },
    "questions": pdf_questions,
}

try:
    pdf_bytes = build_interview_report_pdf(pdf_data)
    pdf_error = ""
except (OSError, TypeError, UnicodeError, ValueError) as exc:
    pdf_bytes = b""
    pdf_error = str(exc)

with get_connection() as conn:
    conn.execute(
        """
        UPDATE interview_sessions
        SET status='completed', completed_at=?, final_report_json=?
        WHERE session_id=? AND user_id=?
        """,
        (
            _record_value(session, "completed_at")
            or datetime.now(timezone.utc).isoformat(),
            json.dumps(report, ensure_ascii=False),
            st.session_state.session_id,
            st.session_state.user["user_id"],
        ),
    )
    conn.commit()

with st.container(key=f"report-dashboard-{theme}"):
    header_column, download_column = st.columns([0.75, 0.25], gap="medium")
    with header_column:
        st.markdown(
            f"""
            <header class="report-header">
              <p class="report-eyebrow">PERSONALISED ASSESSMENT</p>
              <h1>AI Interview Report</h1>
              <div class="report-meta">
                <span><small>CANDIDATE</small>{html.escape(candidate_name)}</span>
                <span><small>TARGET ROLE</small>{html.escape(target_role)}</span>
                <span><small>INTERVIEW DATE</small>{html.escape(interview_date)}</span>
              </div>
            </header>
            """,
            unsafe_allow_html=True,
        )
    with download_column:
        st.markdown('<div class="download-button-spacer"></div>', unsafe_allow_html=True)
        if pdf_bytes:
            st.download_button(
                "Download PDF Report",
                data=pdf_bytes,
                file_name="ai_interview_report.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
                key="download_interview_report_pdf",
            )
        else:
            st.button(
                "PDF unavailable",
                disabled=True,
                use_container_width=True,
                help=pdf_error or "The PDF could not be created.",
            )

    if report_generation_error:
        st.warning(
            "The question evaluations are still available, but the AI-generated "
            f"report recommendations could not be created: {report_generation_error}"
        )
        if st.button("Retry AI report analysis", key="retry_report_analysis"):
            st.session_state.pop(report_key, None)
            st.session_state.final_report_error = ""
            st.rerun()
    elif not evaluations:
        st.info(
            "No answer evaluations are available. An AI summary was not generated "
            "because there is no evaluated interview evidence."
        )

    with st.container(key="overall-performance-card"):
        st.markdown(
            '<h2 class="report-section-title">Overall Performance</h2>',
            unsafe_allow_html=True,
        )
        score_column, summary_column = st.columns([0.9, 1.6], gap="large")
        with score_column:
            st.markdown(
                f"""
                <div class="score-visual" role="img"
                     aria-label="Overall interview score: {html.escape(score_display)}">
                  <svg viewBox="0 0 100 100" aria-hidden="true">
                        <defs>
                          <linearGradient id="score-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#a27cff"></stop>
                            <stop offset="100%" stop-color="#4387ed"></stop>
                          </linearGradient>
                        </defs>
                    <circle class="score-ring-track" cx="50" cy="50" r="40"></circle>
                    <circle class="score-ring-value" cx="50" cy="50" r="40"
                      style="stroke-dasharray:{ring_circumference};
                             stroke-dashoffset:{ring_offset:.2f}"></circle>
                  </svg>
                  <div class="score-ring-label">
                    <strong>{html.escape(score_display)}</strong>
                    <span>OVERALL SCORE</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with summary_column:
            metric_column, unavailable_column = st.columns(2)
            metric_column.metric("Evaluated answers", evaluated_count)
            unavailable_column.metric("Unavailable answers", unavailable_count)
            st.markdown(
                f'<p class="performance-summary">{html.escape(performance_summary)}</p>',
                unsafe_allow_html=True,
            )
            st.caption(
                "Practice feedback only. Scores are approximate and are not an "
                "employment decision."
            )

    st.markdown(
        '<h2 class="report-section-title">Performance Analysis</h2>',
        unsafe_allow_html=True,
    )
    first_row = st.columns(2, gap="medium")
    second_row = st.columns(2, gap="medium")
    analysis_cards = (
        ("Strengths demonstrated", "✦", strengths, "strengths-card"),
        ("Areas for improvement", "↗", weaknesses, "improvement-card"),
        ("Missing role-related skills", "◇", missing_skills, "skills-card"),
        (
            "Personalised learning roadmap",
            "▤",
            [item["topic"] for item in roadmap],
            "roadmap-analysis-card",
        ),
    )
    for index, (title, icon, items, key) in enumerate(analysis_cards):
        with (first_row if index < 2 else second_row)[index % 2]:
            _render_analysis_card(title, icon, items, key)

    st.markdown(
        '<h2 class="report-section-title">Question-wise Evaluation</h2>',
        unsafe_allow_html=True,
    )
    if not questions:
        st.markdown(
            '<p class="analysis-empty">No interview questions are available for this session.</p>',
            unsafe_allow_html=True,
        )
    for index, question_data in enumerate(questions):
        question_info = _question_report_data(index, question_data, answers)
        with st.expander(
            f"{index + 1}. {question_info['question']}",
            expanded=False,
        ):
            st.markdown("#### Candidate answer")
            if question_info["answer"]:
                st.write(question_info["answer"])
            else:
                st.caption("No candidate answer transcript is available.")

            score_text = (
                f"{question_info['score']:.2f} / 5"
                if question_info["score"] is not None
                else "Not evaluated"
            )
            st.metric("Question score", score_text)
            st.markdown("#### Rubric scores")
            score_columns = st.columns(3)
            for dimension_index, (label, _) in enumerate(_DIMENSIONS):
                score = question_info["dimensions"][label]
                with score_columns[dimension_index % 3]:
                    st.metric(
                        label,
                        f"{score:.1f} / 5" if score is not None else "Not available",
                    )
                    if score is not None:
                        st.progress(score / 5)

            evaluation = question_info["evaluation"]
            st.markdown("#### AI feedback")
            suggestion = _text(evaluation.get("improvement_suggestion"))
            if suggestion:
                st.write(suggestion)
            feedback_strengths = _text_items(evaluation.get("strengths"))
            feedback_weaknesses = _text_items(evaluation.get("weaknesses"))
            if feedback_strengths:
                st.markdown("**Strengths**")
                st.write("\n".join(f"- {item}" for item in feedback_strengths))
            if feedback_weaknesses:
                st.markdown("**Areas to improve**")
                st.write("\n".join(f"- {item}" for item in feedback_weaknesses))
            if not (suggestion or feedback_strengths or feedback_weaknesses):
                st.caption("No additional AI feedback was returned.")

            st.markdown("#### Suggested corrected answer")
            if question_info["corrections"]:
                for candidate_statement, correction in question_info["corrections"]:
                    if candidate_statement:
                        st.markdown("**Candidate statement**")
                        st.write(candidate_statement)
                    st.markdown("**Correction**")
                    st.write(correction)
            else:
                st.caption("No corrected answer was returned for this question.")

    st.markdown(
        '<h2 class="report-section-title">Resume Improvement</h2>',
        unsafe_allow_html=True,
    )
    with st.container(key="resume-improvement-card"):
        if resume_suggestions:
            for suggestion in resume_suggestions:
                st.markdown(
                    f'<p class="analysis-list-item">{html.escape(suggestion)}</p>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<p class="analysis-empty">No resume suggestions were returned by the AI report.</p>',
                unsafe_allow_html=True,
            )

    st.markdown(
        '<h2 class="report-section-title">Final Recommendations</h2>',
        unsafe_allow_html=True,
    )
    with st.container(key="final-recommendations-card"):
        if roadmap:
            for index, item in enumerate(roadmap, start=1):
                st.markdown(
                    f"""
                    <article class="recommendation-item">
                      <div class="recommendation-number">{index:02d}</div>
                      <div class="recommendation-copy">
                        <div class="recommendation-title-row">
                          <h3>{html.escape(item['topic'])}</h3>
                          <span>{html.escape(item['priority'])}</span>
                        </div>
                        <p>{html.escape(item['next_steps'] or 'No next steps were provided.')}</p>
                      </div>
                    </article>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<p class="analysis-empty">No learning roadmap was returned by the AI report.</p>',
                unsafe_allow_html=True,
            )

    if mistakes_summary:
        with st.container(key="mistakes-summary-card"):
            st.markdown(
                '<h2 class="report-section-title">Mistakes summary</h2>',
                unsafe_allow_html=True,
            )
            for item in mistakes_summary:
                st.markdown(
                    f'<p class="analysis-list-item">{html.escape(item)}</p>',
                    unsafe_allow_html=True,
                )

if pdf_error:
    st.warning(f"The PDF could not be prepared: {pdf_error}")

if st.button("Start another AI video interview"):
    for key in (
        "candidate_name",
        "target_role",
        "candidate_name_input",
        "target_role_choice",
        "custom_target_role",
        "resume_text",
        "resume_summary",
        "resume_filename",
        "resume_upload_bytes",
        "resume_upload_widget",
        "questions",
        "questions_saved",
        "current_question",
        "synced_transcripts",
        "answers",
        "session_id",
        "video_agent_id",
        "video_agent_url",
        "final_report",
        "final_report_error",
        "transcript_synced",
        "beyond_presence_conversation_status",
        "beyond_presence_status_checked",
        "beyond_presence_status_error",
        "preparing_interview",
        "preparation_completed",
        "preparation_fingerprint",
        "preparation_error",
        "preparation_error_stage",
    ):
        st.session_state.pop(key, None)
    st.switch_page("pages/candidate_details.py")
