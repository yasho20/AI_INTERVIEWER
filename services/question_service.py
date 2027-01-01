from __future__ import annotations

from pathlib import Path

from services.groq_service import chat_json
from services.rag_service import retrieve_resume_chunks


INTRODUCTION_QUESTION = "Tell me about yourself."


def _prompt(name: str) -> str:
    path = Path(__file__).resolve().parent.parent / "prompts" / name
    return path.read_text(encoding="utf-8")


def analyze_resume(resume_text: str, target_role: str) -> dict:
    system = _prompt("resume_analysis.txt")
    user = (
        f"Target role: {target_role}\n"
        f"Resume content:\n{resume_text[:12000]}"
    )
    result = chat_json(system, user)
    required = {"summary", "skills", "education", "projects", "experience", "certifications"}
    if not required.issubset(result):
        raise ValueError("The resume analysis response is incomplete.")
    for key in ("skills", "education", "projects", "experience", "certifications"):
        if not isinstance(result[key], list):
            raise ValueError("The resume analysis lists must be arrays.")
    if not isinstance(result["summary"], str):
        raise ValueError("The resume summary must be text.")
    return result


def generate_questions(
    resume_text: str,
    resume_summary: dict,
    target_role: str,
) -> list[dict]:
    system = _prompt("question_generation.txt")
    relevant_context = "\n\n".join(
        retrieve_resume_chunks(
            resume_text,
            f"{target_role} {resume_summary['summary']}",
            limit=5,
        )
    )
    user = (
        f"Target role: {target_role}\n"
        f"Resume summary: {resume_summary['summary']}\n"
        f"Explicit skills: {', '.join(resume_summary['skills']) or 'None listed'}\n"
        f"Projects: {', '.join(resume_summary['projects']) or 'None listed'}\n\n"
        f"Relevant resume context:\n{relevant_context}"
    )
    result = chat_json(system, user, temperature=0.4)
    questions = result.get("questions")
    if not isinstance(questions, list) or not questions:
        raise ValueError("No valid interview questions were generated.")

    validated = []
    seen = set()
    for item in questions:
        if not isinstance(item, dict):
            continue
        question = str(item.get("question", "")).strip()
        category = str(item.get("category", "Technical")).strip()
        if not question or question.lower() in seen:
            continue
        seen.add(question.lower())
        validated.append({
            "question": question,
            "category": category,
            "resume_reference": item.get("resume_reference"),
        })
    if len(validated) < 3:
        raise ValueError("Fewer than three usable interview questions were generated.")

    def is_candidate_introduction(question: dict) -> bool:
        normalized = question["question"].casefold()
        return any(
            phrase in normalized
            for phrase in (
                "introduce yourself",
                "tell me about yourself",
                "brief overview of your background",
            )
        )

    remaining = [
        item for item in validated if not is_candidate_introduction(item)
    ]
    return [
        {
            "question": INTRODUCTION_QUESTION,
            "category": "Introduction",
            "resume_reference": None,
        },
        *remaining[:7],
    ]
