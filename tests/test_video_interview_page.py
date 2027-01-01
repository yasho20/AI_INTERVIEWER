from pathlib import Path

import streamlit
from streamlit.testing.v1 import AppTest

import core.interview_manager as interview_manager
import services.evaluation_service as evaluation_service


ROOT = Path(__file__).resolve().parent.parent


def _video_app():
    app = AppTest.from_file(
        str(ROOT / "pages" / "video_interview.py"),
        default_timeout=20,
    )
    app.session_state["user"] = {"user_id": "video-test-user", "name": "Asha"}
    app.session_state["candidate_name"] = "Asha Candidate"
    app.session_state["target_role"] = "Python Developer"
    app.session_state["resume_summary"] = {"summary": "Python developer"}
    app.session_state["session_id"] = "video-session-test"
    app.session_state["video_agent_id"] = "agent-test-id"
    app.session_state["video_agent_url"] = "https://bey.chat/agent-test-id"
    app.session_state["questions"] = [
        {"question": "Tell me about yourself.", "category": "Introduction"},
        {"question": "Describe a project.", "category": "Project"},
    ]
    return app


def test_video_page_is_focused_on_full_width_beyond_presence_avatar():
    app = _video_app()
    app.session_state["beyond_presence_status_checked"] = True
    app.session_state["beyond_presence_conversation_status"] = "in_progress"
    app.run()

    assert not app.exception
    rendered = "\n".join(element.value for element in app.markdown)
    assert "Your AI Video Interview" in rendered
    assert "Your personal AI interviewer is ready" in rendered
    assert "Asha Candidate" in rendered
    assert "Python Developer" in rendered
    assert "Profile &amp; Resume" in (ROOT / "pages" / "video_interview.py").read_text(
        encoding="utf-8"
    )
    assert "Beyond Presence AI interviewer" in rendered
    assert "Interview Progress" not in rendered
    assert "Interview Guidelines" not in rendered
    assert "Question Categories" not in rendered
    assert "Interview Profile" not in rendered
    assert "Session statistics" not in rendered
    assert "Check interview status" in [button.label for button in app.button]
    assert not app.progress

    stylesheet = (ROOT / "assets" / "video_interview.css").read_text(
        encoding="utf-8"
    )
    assert "width: 100% !important" in stylesheet
    assert "[1.62, 0.88]" not in (ROOT / "pages" / "video_interview.py").read_text(
        encoding="utf-8"
    )


def test_report_action_remains_gated_by_completed_and_synced_session():
    app = _video_app()
    app.session_state["beyond_presence_status_checked"] = True
    app.session_state["beyond_presence_conversation_status"] = "completed"
    app.run()

    assert not app.exception
    labels = [button.label for button in app.button]
    assert "Retry transcript sync" in labels
    assert "Generate Interview Report" not in labels

    app = _video_app()
    app.session_state["beyond_presence_status_checked"] = True
    app.session_state["beyond_presence_conversation_status"] = "completed"
    app.session_state["transcript_synced"] = True
    app.session_state["synced_transcripts"] = {0: "I am a Python developer."}
    app.run()

    assert not app.exception
    assert "Generate Interview Report" in [button.label for button in app.button]


def test_report_button_evaluates_captured_answers_once_and_routes(monkeypatch):
    saved = []
    evaluated = []
    routes = []

    def save_answer(_session_id, index, transcript, status):
        saved.append((index, transcript, status))
        return f"answer-{index}"

    def evaluate_answer(*args):
        evaluated.append(args)
        return {
            "scores": {},
            "question_score": 4.0,
            "strengths": [],
            "weaknesses": [],
            "mistakes": [],
            "improvement_suggestion": "",
        }

    monkeypatch.setattr(interview_manager, "save_answer", save_answer)
    monkeypatch.setattr(evaluation_service, "evaluate_answer", evaluate_answer)
    monkeypatch.setattr(streamlit, "switch_page", routes.append)

    app = _video_app()
    app.session_state["beyond_presence_status_checked"] = True
    app.session_state["beyond_presence_conversation_status"] = "completed"
    app.session_state["transcript_synced"] = True
    app.session_state["synced_transcripts"] = {0: "I am a Python developer."}
    app.run()
    next(
        button
        for button in app.button
        if button.label == "Generate Interview Report"
    ).click().run()

    assert not app.exception
    assert len(evaluated) == 1
    assert saved == [
        (0, "I am a Python developer.", "answered"),
        (1, "", "unavailable"),
    ]
    assert app.session_state["current_question"] == 2
    assert "pages/results.py" in routes
