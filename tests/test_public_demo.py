from pathlib import Path

import database.db as db
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parent.parent


def test_public_demo_works_without_login_and_never_asks_for_candidate_details(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "demo.sqlite3")
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20)
    app.query_params["demo"] = "true"
    app.run()

    assert not app.exception
    rendered = "\n".join(element.value for element in app.markdown)
    assert "See how a practice interview works." in rendered
    assert "fictional candidate and responses" in rendered
    assert "No sign-in, personal details, camera, microphone, or AI service calls." in rendered
    assert not app.text_input
    assert not app.file_uploader

    app.button(key="demo_toggle_answer").click().run()
    rendered = "\n".join(element.value for element in app.markdown)
    assert "I’m a Python developer who enjoys turning practical problems" in rendered

    app.button(key="demo_next_question").click().run()
    app.button(key="demo_next_question").click().run()
    assert app.session_state["public_demo_question_index"] == 2
    app.button(key="view_public_demo_report").click().run()

    rendered = "\n".join(element.value for element in app.markdown)
    assert "Interview Performance Report" in rendered
    assert "fictional data" in rendered.casefold()
    assert "Sample only" in rendered
    assert "Start a real interview" in [button.label for button in app.get("link_button")]
