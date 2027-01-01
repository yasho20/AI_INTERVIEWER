import database.db as db
from core.interview_manager import create_session, save_questions


def test_create_session_persists_candidate_name_and_role(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "interviews.sqlite3")
    db.init_db()

    with db.get_connection() as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("user-1", "Asha", "asha@example.com", "hash", "2026-01-01"),
        )
        conn.commit()

    session_id = "preparation-session-1"
    session_args = (
        "user-1",
        "Asha Candidate",
        "Python Developer",
        "resume.pdf",
        "Resume contents",
        {"summary": "Python developer"},
    )
    create_session(*session_args, session_id=session_id)
    create_session(*session_args, session_id=session_id)
    questions = [
        {"question": "Tell me about yourself.", "category": "Introduction"},
        {"question": "Describe a Python project.", "category": "Project"},
    ]
    save_questions(session_id, questions)
    save_questions(session_id, questions)

    with db.get_connection() as conn:
        session = conn.execute(
            """
            SELECT candidate_name, target_role, job_description
            FROM interview_sessions WHERE session_id=?
            """,
            (session_id,),
        ).fetchone()
        question_count = conn.execute(
            "SELECT COUNT(*) FROM interview_questions WHERE session_id=?",
            (session_id,),
        ).fetchone()[0]

    assert session["candidate_name"] == "Asha Candidate"
    assert session["target_role"] == "Python Developer"
    assert session["job_description"] is None
    assert question_count == len(questions)
