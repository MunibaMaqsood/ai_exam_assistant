import streamlit as st

from core import database


def render():
    from . import pages

    st.markdown('<div class="hero"><h1>🎓 AI Exam Preparation Assistant</h1>'
                "<p>Turn your lecture notes and books into answers, notes and practice tests.</p></div>",
                unsafe_allow_html=True)
    s = database.stats()
    columns = st.columns(4)
    columns[0].metric("Documents", s["documents"])
    columns[1].metric("Pages indexed", s["pages"])
    columns[2].metric("Saved chats", s["chats"])
    columns[3].metric("Average quiz score", "–" if s["average"] is None else f"{s['average']:.0f}%")

    cards = [
        (pages.UPLOAD, "Add lecture notes and PDF books."),
        (pages.CHAT, "Ask questions with page references."),
        (pages.NOTES, "Short notes, summaries and definitions."),
        (pages.MCQ, "Practise at three difficulty levels."),
        (pages.QUIZ, "Attempt a quiz and get scored."),
        (pages.IMPORTANT, "Likely topics and exam questions."),
        (pages.VOICE, "Ask aloud and hear the answer."),
        (pages.HISTORY, "Reopen earlier conversations."),
    ]
    st.subheader("What would you like to do?")
    for start in range(0, len(cards), 4):
        for column, (page, text) in zip(st.columns(4), cards[start:start + 4]):
            with column.container(border=True, height=150):
                st.page_link(page)
                st.caption(text)
