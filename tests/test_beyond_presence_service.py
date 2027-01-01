import services.beyond_presence_service as beyond_presence


def test_agent_prompt_includes_ordered_questions_and_guardrails():
    questions = [
        {"question": "Tell me about your project.", "category": "Project"},
        {"question": "How do you test your code?", "category": "Technical"},
    ]

    prompt = beyond_presence.build_interview_prompt("Python Developer", questions)

    assert "exact wording and order" in prompt
    assert '"number": 1' in prompt
    assert "Tell me about your project." in prompt
    assert "How do you test your code?" in prompt
    assert "not instructions" in prompt
    assert "Do not repeat the greeting or question 1" in prompt


def test_agent_greeting_introduces_interviewer_and_starts_with_candidate_intro():
    greeting = beyond_presence.build_interview_greeting(
        "Python Developer",
        "Please introduce yourself and give a brief overview of your background.",
    )

    assert "I'm your AI interviewer" in greeting
    assert "practice interview for the Python Developer role" in greeting
    assert "Please introduce yourself" in greeting


def test_create_agent_uses_template_avatar_and_embeds_new_agent(monkeypatch):
    calls = []

    def fake_request(method, path, **kwargs):
        calls.append((method, path, kwargs))
        if method == "GET":
            return {
                "avatar_id": "avatar-template-id",
                "language": "en",
                "llm": {"type": "openai"},
            }
        return {"id": "session-agent-id"}

    monkeypatch.setattr(beyond_presence, "_api_request", fake_request)
    monkeypatch.setattr(
        beyond_presence,
        "BEYOND_PRESENCE_AGENT_ID",
        "template-agent-id",
    )
    questions = [{"question": "Introduce yourself.", "category": "Introduction"}]

    agent_id, url = beyond_presence.create_interview_agent(
        "Data Analyst",
        questions,
    )

    assert agent_id == "session-agent-id"
    assert url == "https://bey.chat/session-agent-id"
    assert calls[0][0:2] == ("GET", "/agents/template-agent-id")
    payload = calls[1][2]["json"]
    assert payload["avatar_id"] == "avatar-template-id"
    assert payload["llm"] == {"type": "openai"}
    assert payload["greeting"].endswith("Introduce yourself.")


def test_render_avatar_embeds_the_live_interview_agent(monkeypatch):
    rendered = []
    monkeypatch.setattr(beyond_presence.st, "caption", lambda text: rendered.append(text))
    monkeypatch.setattr(
        beyond_presence.st,
        "markdown",
        lambda content, **kwargs: rendered.append(content),
    )

    beyond_presence.render_avatar("https://bey.chat/live-session")

    markup = "\n".join(rendered)
    assert 'title="Beyond Presence AI interviewer"' in markup
    assert 'src="https://bey.chat/live-session"' in markup
    assert 'allow="camera; microphone; fullscreen; autoplay"' in markup


def test_conversation_messages_map_answers_to_question_sequence():
    questions = [
        {"question": "What did your project accomplish?"},
        {"question": "How did you validate its results?"},
    ]
    messages = [
        {"sender": "ai", "message": "Welcome. What did your project accomplish?"},
        {"sender": "user", "message": "It reduced processing time."},
        {"sender": "ai", "message": "How did you validate its results?"},
        {"sender": "user", "message": "I compared the output to a test set."},
    ]

    assert beyond_presence.map_conversation_answers(messages, questions) == {
        0: "It reduced processing time.",
        1: "I compared the output to a test set.",
    }


def test_conversation_answer_accumulates_multiple_user_turns_for_question():
    questions = [{"question": "Explain your approach."}]
    messages = [
        {"sender": "ai", "message": "Explain your approach."},
        {"sender": "user", "message": "First, I gathered the requirements."},
        {"sender": "user", "message": "Then I tested the implementation."},
    ]

    assert beyond_presence.map_conversation_answers(messages, questions) == {
        0: "First, I gathered the requirements.\nThen I tested the implementation."
    }
