from __future__ import annotations

import json
import uuid
from pathlib import Path

from core.scoring import calculate_question_score
from core.validators import clamp_score
from database.db import get_connection
from services.groq_service import chat_json
from services.rag_service import retrieve_resume_chunks


def _prompt(name: str) -> str:
    path = Path(__file__).resolve().parent.parent / "prompts" / name
    return path.read_text(encoding="utf-8")


def evaluate_answer(
    session_id: str,
    question_index: int,
    question: str,
    transcript: str,
    resume_text: str,
    target_role: str,
) -> dict:
    context = "\n\n".join(
        retrieve_resume_chunks(resume_text, f"{target_role} {question}", limit=3)
    )
    system = _prompt("answer_evaluation.txt")
    user = (
        f"Target role: {target_role}\n"
        f"Question: {question}\n"
        f"Candidate transcript:\n{transcript[:8000]}\n\n"
        f"Relevant resume context:\n{context}"
    )
    result = chat_json(system, user)

    scores = result.get("scores")
    if not isinstance(scores, dict):
        raise ValueError("Groq returned invalid answer scores.")
    required = [
        "technical_correctness",
        "answer_relevance",
        "communication_clarity",
        "completeness",
        "problem_solving",
    ]
    for name in required:
        scores[name] = clamp_score(scores.get(name))
    question_score = calculate_question_score(scores)

    for key in ("strengths", "weaknesses"):
        if not isinstance(result.get(key), list):
            raise ValueError(f"Groq returned invalid {key}.")
    if not isinstance(result.get("mistakes"), list):
        raise ValueError("Groq returned invalid mistakes.")

    evaluation = {
        "scores": scores,
        "question_score": question_score,
        "strengths": result["strengths"],
        "weaknesses": result["weaknesses"],
        "mistakes": result["mistakes"],
        "improvement_suggestion": str(
            result.get("improvement_suggestion", "")
        ).strip(),
    }

    answer_id = None
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT a.answer_id
            FROM interview_answers a
            JOIN interview_questions q ON q.question_id=a.question_id
            WHERE q.session_id=? AND q.sequence_number=? AND a.answer_status='answered'
            ORDER BY a.submitted_at DESC LIMIT 1
            """,
            (session_id, question_index + 1),
        ).fetchone()
        if row:
            answer_id = row["answer_id"]
    if answer_id:
        save_evaluation(answer_id, evaluation)
    return evaluation


def save_evaluation(answer_id: str, evaluation: dict) -> None:
    scores = evaluation["scores"]
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO answer_evaluations
            (evaluation_id,answer_id,technical_correctness,answer_relevance,
             communication_clarity,completeness,problem_solving,question_score,
             strengths,weaknesses,corrections,improvement_suggestion)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                str(uuid.uuid4()),
                answer_id,
                scores["technical_correctness"],
                scores["answer_relevance"],
                scores["communication_clarity"],
                scores["completeness"],
                scores["problem_solving"],
                evaluation["question_score"],
                json.dumps(evaluation["strengths"]),
                json.dumps(evaluation["weaknesses"]),
                json.dumps(evaluation["mistakes"]),
                evaluation["improvement_suggestion"],
            ),
        )
        conn.commit()


def generate_report(
    candidate_name: str,
    target_role: str,
    resume_summary: dict,
    questions: list[dict],
    answers: dict,
    overall_score: float | None,
) -> dict:
    system = _prompt("report_generation.txt")
    evidence = {
        "candidate_name": candidate_name,
        "target_role": target_role,
        "resume_skills": resume_summary.get("skills", []),
        "resume_summary": resume_summary.get("summary", ""),
        "overall_score": overall_score,
        "question_evaluations": [
            {
                "question": item["question"],
                "answer": answers.get(index, {}).get("transcript"),
                "evaluation": answers.get(index, {}).get("evaluation"),
            }
            for index, item in enumerate(questions)
        ],
    }
    result = chat_json(
        system,
        json.dumps(evidence, ensure_ascii=False)[:16000],
        temperature=0.2,
    )
    required = [
        "strengths",
        "weaknesses",
        "missing_role_skills",
        "resume_suggestions",
        "learning_roadmap",
        "mistakes_summary",
    ]
    if not isinstance(result, dict) or not all(key in result for key in required):
        raise ValueError("Groq returned an incomplete final report.")
    return result
