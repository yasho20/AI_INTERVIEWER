from core.scoring import calculate_overall_score, calculate_question_score


def test_question_score_is_average():
    scores = {
        "technical_correctness": 4,
        "answer_relevance": 5,
        "communication_clarity": 4,
        "completeness": 3,
        "problem_solving": 4,
    }
    assert calculate_question_score(scores) == 4.0


def test_overall_score_uses_evaluated_questions():
    assert calculate_overall_score([4.0, 3.0]) == 70.0


def test_overall_score_is_zero_when_no_answers():
    assert calculate_overall_score([]) == 0.0
