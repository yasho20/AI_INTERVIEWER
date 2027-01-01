from core.validators import clamp_score


def calculate_question_score(scores: dict) -> float:
    dimensions = [
        "technical_correctness",
        "answer_relevance",
        "communication_clarity",
        "completeness",
        "problem_solving",
    ]
    values = [clamp_score(scores.get(name)) for name in dimensions]
    return round(sum(values) / len(values), 2)


def calculate_overall_score(question_scores: list[float]) -> float:
    if not question_scores:
        return 0.0
    return round((sum(question_scores) / (len(question_scores) * 5)) * 100, 1)
