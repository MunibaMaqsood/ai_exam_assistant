"""Click through every screen with Streamlit's built-in test runner."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from core import database, rag

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def screen(module):
    script = f"""
from views import common, {module}
common.document_selector()
{module}.render()
"""
    return AppTest.from_string(script, default_timeout=30).run()


def click(at, label):
    next(b for b in at.button if b.label == label).click()
    return at.run()


def test_whole_app_starts():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert any("Documents" in m.value for m in at.markdown)


def test_every_screen_renders_with_a_document(pdf_bytes):
    rag.index_pdf("biology.pdf", pdf_bytes)
    for module in ["upload", "chat", "notes", "mcq", "quiz", "important", "voice"]:
        at = screen(module)
        assert not at.exception and not at.error, module


def test_chat_saves_history(pdf_bytes):
    rag.index_pdf("biology.pdf", pdf_bytes)
    at = screen("chat")
    at.chat_input[0].set_value("What is photosynthesis?").run()
    assert not at.exception and not at.error
    assert len(database.list_conversations()) == 1


def test_generators(pdf_bytes):
    rag.index_pdf("biology.pdf", pdf_bytes)
    for module, button in [("notes", "Generate notes"), ("mcq", "Generate MCQs"),
                           ("important", "Find important questions")]:
        at = click(screen(module), button)
        assert not at.exception and not at.error and len(at.markdown) > 0, module


def test_quiz_is_scored(pdf_bytes):
    rag.index_pdf("biology.pdf", pdf_bytes)
    at = click(screen("quiz"), "Create quiz")
    quiz = at.session_state["quiz"]
    for radio, q in zip(at.radio, quiz["mcqs"]):
        radio.set_value(q["correct_index"])
    for box in at.text_area:
        box.input("Cells divide")
    at = click(at, "Submit answers")
    assert not at.exception and not at.error
    assert at.session_state["quiz_results"][1] == 6.0  # 5 MCQs + two half marks
    assert database.stats()["average"] is not None


def test_dashboard_shows_custom_name_and_university(monkeypatch):
    monkeypatch.setenv("UNIVERSITY_NAME", "Test University")
    monkeypatch.setenv("APP_NAME", "StudyBuddy")
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert any("Test University" in m.value for m in at.markdown)


def test_logo_escapes_the_name():
    import base64

    from views import common
    uri = common.logo_uri("<script>x</script>", dark=True)
    svg = base64.b64decode(uri.split(",", 1)[1]).decode()
    assert "<script>" not in svg and "&lt;script&gt;" in svg
