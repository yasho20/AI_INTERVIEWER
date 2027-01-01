from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Iterable

from database.db import get_connection


def create_session(
    user_id: str,
    candidate_name: str,
    target_role: str,
    resume_filename: str,
    resume_text: str,
    resume_summary: dict,
    session_id: str | None = None,
) -> str:
    session_id = session_id or str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO interview_sessions
            (session_id,user_id,candidate_name,target_role,
             interview_mode,resume_reference,resume_text,resume_summary,status,created_at)
            VALUES (?,?,?,?, 'video',?,?,?, 'created',?)
            """,
            (
                session_id,
                user_id,
                candidate_name,
                target_role,
                resume_filename,
                resume_text,
                json.dumps(resume_summary),
                now,
            ),
        )
        if cursor.rowcount == 0:
            existing = conn.execute(
                """
                SELECT user_id,candidate_name,target_role
                FROM interview_sessions WHERE session_id=?
                """,
                (session_id,),
            ).fetchone()
            if existing is None or (
                existing["user_id"],
                existing["candidate_name"],
                existing["target_role"],
            ) != (user_id, candidate_name, target_role):
                raise ValueError("The interview session ID is already in use.")
        conn.commit()
    return session_id


def save_questions(session_id: str, questions: Iterable[dict]) -> None:
    with get_connection() as conn:
        for index, question in enumerate(questions, start=1):
            conn.execute(
                """
                INSERT OR REPLACE INTO interview_questions
                (question_id,session_id,question_text,category,sequence_number,resume_reference)
                VALUES (?,?,?,?,?,?)
                """,
                (
                    str(
                        uuid.uuid5(
                            uuid.NAMESPACE_URL,
                            f"ai-interviewer:{session_id}:{index}",
                        )
                    ),
                    session_id,
                    question["question"],
                    question.get("category", "Technical"),
                    index,
                    question.get("resume_reference"),
                ),
            )
        conn.execute(
            "UPDATE interview_sessions SET status='in_progress' WHERE session_id=?",
            (session_id,),
        )
        conn.commit()


def save_answer(
    session_id: str,
    question_index: int,
    transcript: str,
    status: str = "answered",
    audio_reference: str | None = None,
) -> str:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT question_id FROM interview_questions
            WHERE session_id=? ORDER BY sequence_number LIMIT 1 OFFSET ?
            """,
            (session_id, question_index),
        ).fetchone()
        if row is None:
            raise ValueError("Question not found.")
        answer_id = str(uuid.uuid4())
        conn.execute(
            """
            INSERT INTO interview_answers
            (answer_id,question_id,audio_reference,transcript,submitted_at,answer_status)
            VALUES (?,?,?,?,?,?)
            """,
            (
                answer_id,
                row["question_id"],
                audio_reference,
                transcript,
                datetime.now(timezone.utc).isoformat(),
                status,
            ),
        )
        conn.commit()
    return answer_id
