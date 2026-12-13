import streamlit as st

from core import config, database

from . import common

GROUPS = {"upload": "Library", "chat": "Learn", "notes": "Learn", "voice": "Learn",
          "mcq": "Practise", "quiz": "Practise", "important": "Practise", "history": "Library"}
DESCRIPTIONS = {
    "upload": "Add lecture notes and PDF books.", "chat": "Ask questions, with page references.",
    "notes": "Short notes, summaries and definitions.", "voice": "Ask aloud and hear the answer.",
    "mcq": "Practise at three difficulty levels.", "quiz": "Attempt a quiz and get scored.",
    "important": "Likely topics and exam questions.", "history": "Reopen earlier conversations."}


def render():
    from . import pages

    s = database.stats()
    has_documents = bool(s["documents"])

    with st.container(key="hero"):
        st.markdown(
            f'<div class="eyebrow">{common.escape(config.university() or "AI exam preparation")}</div>'
            '<div class="hero-title">From notes to answers.<br>From answers to exam-ready.</div>'
            '<div class="hero-text">Upload your lecture notes and books, ask questions with page '
            "references, and practise with notes, MCQs and quizzes built only from your own "
            "material.</div>", unsafe_allow_html=True)
        st.page_link(pages.CHAT if has_documents else pages.UPLOAD,
                     label="Ask a question →" if has_documents else "Start studying →")
        st.markdown('<span class="tag">Page references</span><span class="tag">MCQs and quizzes</span>'
                    '<span class="tag">Voice questions</span>', unsafe_allow_html=True)

    if not has_documents:
        banner, target, label = "Start here · Upload your first PDF", pages.UPLOAD, "Upload +"
    elif s["average"] is None:
        banner, target, label = "Next up · Try a practice quiz", pages.QUIZ, "Open +"
    else:
        banner, target, label = "Keep going · Generate new MCQs", pages.MCQ, "Open +"
    with st.container(key="banner"):
        text, link = st.columns([4, 1], vertical_alignment="center")
        text.markdown(f'<div class="banner-text">{banner}</div>', unsafe_allow_html=True)
        with link:
            st.page_link(target, label=label)

    columns = st.columns(4)
    common.stat(columns[0], s["documents"], "Documents", "Study material uploaded")
    common.stat(columns[1], s["pages"], "Pages indexed", "Ready to search and quote")
    common.stat(columns[2], s["chats"], "Saved chats", "Chats you can reopen")
    common.stat(columns[3], "–" if s["average"] is None else f"{s['average']:.0f}%",
                "Average quiz score", "Across all your attempts")

    common.section("Explore the tools",
                   "Every tool works from the documents you pick under <b>Study from</b> in the sidebar.")
    tools = [(n, page) for n, page in enumerate(pages.PAGES, 1) if page.url_path in GROUPS]
    for start in range(0, len(tools), 3):
        for column, (number, page) in zip(st.columns(3), tools[start:start + 3]):
            with column.container(border=True, height=150, key=f"card_{page.url_path}"):
                st.markdown(f'<div class="cat">{number:02d} · {GROUPS[page.url_path]}</div>',
                            unsafe_allow_html=True)
                st.page_link(page)
                st.caption(DESCRIPTIONS[page.url_path])

    with st.container(key="how"):
        st.markdown(
            "### How your answers are made\n"
            "Your PDFs are split into small passages. For each question, the app finds the most "
            "relevant passages and asks Gemini to answer using only those.\n"
            '<div class="flow">Upload → Extract text → Split → Embed → Retrieve → Answer with pages</div>'
            "If the answer isn't in your material, the assistant says so instead of guessing. "
            "Use a page range or topic for focused notes and quizzes on one chapter.",
            unsafe_allow_html=True)
    common.footer()
