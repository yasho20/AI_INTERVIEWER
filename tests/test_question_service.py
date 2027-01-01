import services.question_service as question_service


def test_question_generation_always_starts_with_self_introduction(monkeypatch):
    monkeypatch.setattr(
        question_service,
        "chat_json",
        lambda *args, **kwargs: {
            "questions": [
                {"question": "Tell me about yourself.", "category": "Introduction"},
                {"question": "Describe your main project.", "category": "Project"},
                {"question": "How do you test Python code?", "category": "Technical"},
                {"question": "How would you debug a slow API?", "category": "Problem-solving"},
            ]
        },
    )
    monkeypatch.setattr(
        question_service,
        "retrieve_resume_chunks",
        lambda *args, **kwargs: ["Python project context"],
    )

    questions = question_service.generate_questions(
        "Python project resume context",
        {
            "summary": "Python developer",
            "skills": ["Python"],
            "projects": ["Inventory API"],
        },
        "Python Developer",
    )

    assert questions[0]["question"] == "Tell me about yourself."
    assert questions[0]["question"] == question_service.INTRODUCTION_QUESTION
    assert questions[0]["category"] == "Introduction"
    assert len(questions) == 4
    assert sum(
        "introduce yourself" in question["question"].casefold()
        or "tell me about yourself" in question["question"].casefold()
        for question in questions
    ) == 1
