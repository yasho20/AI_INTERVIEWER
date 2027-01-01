from pathlib import Path

from streamlit.testing.v1 import AppTest

import core.interview_manager as interview_manager
import services.beyond_presence_service as beyond_presence
import services.question_service as question_service
import services.resume_service as resume_service


def test_retry_reuses_successful_preparation_stages(monkeypatch):
    calls = {
        "extract": 0,
        "analyze": 0,
        "generate": 0,
        "agent": 0,
        "session": 0,
        "save_questions": 0,
    }

    def extract_resume(_filename, _content):
        calls["extract"] += 1
        return "Readable resume content with enough detail for interview practice."

    def analyze_resume(_text, _role):
        calls["analyze"] += 1
        if calls["analyze"] == 1:
            raise RuntimeError("Temporary Groq error")
        return {
            "summary": "Python developer",
            "skills": ["Python"],
            "education": [],
            "projects": ["Practice app"],
            "experience": [],
            "certifications": [],
        }

    def generate_questions(_text, _summary, _role):
        calls["generate"] += 1
        return [
            {"question": "Tell me about yourself.", "category": "Introduction"},
            {"question": "Describe a Python project.", "category": "Project"},
            {"question": "How would you debug an issue?", "category": "Problem-solving"},
        ]

    def create_agent(_role, _questions):
        calls["agent"] += 1
        return "agent-test-id", "https://bey.chat/agent-test-id"

    def create_session(*_args, **kwargs):
        calls["session"] += 1
        return kwargs["session_id"]

    def save_questions(_session_id, _questions):
        calls["save_questions"] += 1

    monkeypatch.setattr(resume_service, "extract_resume_text", extract_resume)
    monkeypatch.setattr(question_service, "analyze_resume", analyze_resume)
    monkeypatch.setattr(question_service, "generate_questions", generate_questions)
    monkeypatch.setattr(beyond_presence, "create_interview_agent", create_agent)
    monkeypatch.setattr(interview_manager, "create_session", create_session)
    monkeypatch.setattr(interview_manager, "save_questions", save_questions)

    app = AppTest.from_file(
        str(Path(__file__).resolve().parent.parent / "app.py"),
        default_timeout=30,
    )
    app.session_state["user"] = {"user_id": "test-user", "name": "Asha"}
    app.run()
    app.selectbox(key="target_role_choice").select("Python Developer").run()
    app.file_uploader(key="resume_upload_widget").set_value(
        ("resume.pdf", b"test resume", "application/pdf")
    ).run()
    app.button(key="start_video_interview").click().run()

    assert app.session_state["preparation_completed"] == {"1": True}
    assert "Analysing Your Profile failed" in app.error[0].value
    assert calls == {
        "extract": 1,
        "analyze": 1,
        "generate": 0,
        "agent": 0,
        "session": 0,
        "save_questions": 0,
    }

    app.button(key="retry_preparation").click().run()

    assert not app.exception
    assert app.session_state["preparation_completed"] == {
        "1": True,
        "2": True,
        "3": True,
        "4": True,
    }
    assert calls == {
        "extract": 1,
        "analyze": 2,
        "generate": 1,
        "agent": 1,
        "session": 1,
        "save_questions": 1,
    }
