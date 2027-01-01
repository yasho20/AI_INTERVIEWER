from io import BytesIO
from pathlib import Path

import database.db as db
from pypdf import PdfReader
from streamlit.testing.v1 import AppTest

from services.report_pdf import build_interview_report_pdf


ROOT = Path(__file__).resolve().parent.parent


def _report_app(tmp_path, monkeypatch):
    database_path = tmp_path / "report-test.sqlite3"
    monkeypatch.setattr(db, "DATABASE_PATH", database_path)
    db.init_db()
    with db.get_connection() as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("report-user", "Asha", "report@example.com", "hash", "2026-01-01"),
        )
        conn.execute(
            """
            INSERT INTO interview_sessions
                (session_id, user_id, candidate_name, target_role, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "report-session",
                "report-user",
                "Asha Candidate",
                "Python Developer",
                "2026-04-04T10:00:00+00:00",
            ),
        )
        conn.commit()

    app = AppTest.from_file(str(ROOT / "pages" / "results.py"), default_timeout=20)
    app.session_state["user"] = {"user_id": "report-user", "name": "Asha"}
    app.session_state["session_id"] = "report-session"
    app.session_state["questions"] = [{"question": "Tell me about yourself."}]
    app.session_state["answers"] = {
        0: {
            "status": "answered",
            "transcript": "I build Python applications.",
            "evaluation": {
                "question_score": float("nan"),
                "scores": {
                    "technical_correctness": True,
                    "answer_relevance": None,
                },
                "strengths": [],
                "weaknesses": [],
                "mistakes": [],
            },
        }
    }
    app.session_state["final_report"] = {}
    return app


def test_report_page_handles_missing_and_invalid_evaluation_fields(tmp_path, monkeypatch):
    app = _report_app(tmp_path, monkeypatch).run()

    assert not app.exception
    rendered = "\n".join(element.value for element in app.markdown)
    assert "AI Interview Report" in rendered
    assert "Asha Candidate" in rendered
    assert "Python Developer" in rendered
    assert "No information was returned" in rendered
    assert "N/A" in rendered
    assert "Download PDF Report" in [
        element.label for element in app.get("download_button")
    ]


def test_report_pdf_includes_evidence_and_marks_unavailable_fields():
    pdf_data = {
        "candidate_name": "Asha Candidate",
        "target_role": "Python Developer",
        "interview_date": "04 Apr 2026",
        "overall_score": None,
        "evaluated_count": 1,
        "unavailable_count": 0,
        "performance_summary": "No valid question scores are available.",
        "analysis_sections": {"Strengths demonstrated": []},
        "questions": [
            {
                "question": "Tell me about yourself.",
                "answer": "I build Python applications.",
                "score": float("nan"),
                "dimensions": {
                    "Technical correctness": True,
                    "Answer relevance": None,
                },
                "feedback": "",
                "corrections": [],
            }
        ],
    }

    pdf = build_interview_report_pdf(pdf_data)
    text = "\n".join(
        page.extract_text() or "" for page in PdfReader(BytesIO(pdf)).pages
    )

    assert pdf.startswith(b"%PDF")
    assert "Asha Candidate" in text
    assert "Tell me about yourself." in text
    assert "I build Python applications." in text
    assert "Not available" in text
