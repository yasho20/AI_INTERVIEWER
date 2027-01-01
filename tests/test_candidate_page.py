from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parent.parent


def test_candidate_setup_has_three_flow_steps_and_branded_sidebar():
    app = AppTest.from_file(
        str(ROOT / "pages" / "candidate_details.py"),
        default_timeout=20,
    )
    app.session_state["user"] = {
        "user_id": "candidate-sidebar-test",
        "name": "Asha Candidate",
        "email": "asha@example.com",
    }
    app.run()

    assert not app.exception
    progress = next(
        item.value for item in app.html if "candidate-progress" in item.value
    )
    assert "Profile &amp; resume" in progress
    assert "Live video interview" in progress
    assert "Final report" in progress
    assert "AI preparation" not in progress
    assert progress.count("<li") == 3

    sidebar = next(
        item.value
        for item in app.markdown
        if '<div class="candidate-sidebar-brand">' in item.value
    )
    assert "AI Interviewer" in sidebar
    assert "YOUR WORKSPACE" in sidebar
    account = next(
        item.value
        for item in app.markdown
        if '<div class="candidate-sidebar-account">' in item.value
    )
    assert "Asha Candidate" in account
    buttons = {button.label: button for button in app.button}
    assert "Profile & Resume" in buttons
    assert buttons["Live Video Interview"].disabled
    assert buttons["Final Report"].disabled
    assert "Sign out" in buttons
