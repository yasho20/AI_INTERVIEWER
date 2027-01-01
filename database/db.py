import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from config.settings import DATABASE_PATH


def init_db() -> None:
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.executescript(
            """
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS interview_sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                candidate_name TEXT NOT NULL,
                target_role TEXT NOT NULL,
                job_description TEXT,
                interview_mode TEXT NOT NULL DEFAULT 'video',
                resume_reference TEXT,
                resume_text TEXT,
                resume_summary TEXT,
                status TEXT NOT NULL DEFAULT 'created',
                created_at TEXT NOT NULL,
                completed_at TEXT,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            );
            CREATE TABLE IF NOT EXISTS interview_questions (
                question_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                question_text TEXT NOT NULL,
                category TEXT NOT NULL,
                sequence_number INTEGER NOT NULL,
                resume_reference TEXT,
                FOREIGN KEY(session_id) REFERENCES interview_sessions(session_id)
            );
            CREATE TABLE IF NOT EXISTS interview_answers (
                answer_id TEXT PRIMARY KEY,
                question_id TEXT NOT NULL,
                audio_reference TEXT,
                transcript TEXT,
                submitted_at TEXT,
                answer_status TEXT NOT NULL,
                FOREIGN KEY(question_id) REFERENCES interview_questions(question_id)
            );
            CREATE TABLE IF NOT EXISTS answer_evaluations (
                evaluation_id TEXT PRIMARY KEY,
                answer_id TEXT NOT NULL,
                technical_correctness INTEGER NOT NULL,
                answer_relevance INTEGER NOT NULL,
                communication_clarity INTEGER NOT NULL,
                completeness INTEGER NOT NULL,
                problem_solving INTEGER NOT NULL,
                question_score REAL NOT NULL,
                strengths TEXT,
                weaknesses TEXT,
                corrections TEXT,
                improvement_suggestion TEXT,
                FOREIGN KEY(answer_id) REFERENCES interview_answers(answer_id)
            );
            """
        )
        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(interview_sessions)")
        }
        if "final_report_json" not in columns:
            conn.execute(
                "ALTER TABLE interview_sessions "
                "ADD COLUMN final_report_json TEXT"
            )


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()
