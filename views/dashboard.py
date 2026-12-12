import streamlit as st

from core import config, database

from . import common


def card(page, text, key):
    with st.container(border=True, height=135, key=f"card_{key}"):
        st.page_link(page)
        st.caption(text)


def grid(cards, columns=3):
    for start in range(0, len(cards), columns):
        for column, (page, text) in zip(st.columns(columns), cards[start:start + columns]):
            with column:
                card(page, text, page.url_path)


def render():
    from . import pages

    common.hero("🎓 AI Exam Preparation Assistant",
                "Turn your lecture notes and books into answers, notes and practice tests.",
                config.university())
    s = database.stats()
    columns = st.columns(4)
    columns[0].metric("Documents", s["documents"])
    columns[1].metric("Pages indexed", s["pages"])
    columns[2].metric("Saved chats", s["chats"])
    columns[3].metric("Average quiz score", "–" if s["average"] is None else f"{s['average']:.0f}%")

    if not s["documents"]:
        common.section("Get started in three steps")
        for column, (number, text) in zip(st.columns(3), [
                ("1", "Upload a PDF of your notes or book."),
                ("2", "Ask questions or generate notes."),
                ("3", "Practise with MCQs and quizzes.")]):
            with column.container(border=True):
                st.markdown(f'<span class="step">Step {number}</span>', unsafe_allow_html=True)
                st.write(text)

    common.section("Your library")
    grid([(pages.UPLOAD, "Add lecture notes and PDF books."),
          (pages.HISTORY, "Reopen earlier conversations.")])
    common.section("Learn")
    grid([(pages.CHAT, "Ask questions with page references."),
          (pages.NOTES, "Short notes, summaries and definitions."),
          (pages.VOICE, "Ask aloud and hear the answer.")])
    common.section("Practise")
    grid([(pages.MCQ, "Practise at three difficulty levels."),
          (pages.QUIZ, "Attempt a quiz and get scored."),
          (pages.IMPORTANT, "Likely topics and exam questions.")])
