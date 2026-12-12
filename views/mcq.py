import streamlit as st

from core import generators

from . import common


def as_text(questions) -> str:
    blocks = []
    for n, q in enumerate(questions, 1):
        options = "\n".join(f"   {'ABCD'[i]}. {o}" for i, o in enumerate(q["options"]))
        blocks.append(f"{n}. {q['question']}\n{options}\n   Answer: {'ABCD'[q['correct_index']]}. "
                      f"{q['explanation']} ({q['page_reference']})")
    return "\n\n".join(blocks)


def render():
    st.title("✅ MCQ Generator")
    doc_ids = common.selected_documents()
    a, b = st.columns(2)
    difficulty = a.radio("Difficulty", ["Easy", "Medium", "Hard"], index=1, horizontal=True)
    count = b.slider("Number of questions", 3, 20, 5)
    topic, first, last = common.scope_controls("mcq")
    if st.button("Generate MCQs", type="primary"):
        def make():
            material, _ = generators.build_context(doc_ids, topic, first, last)
            return generators.mcqs(material, count, difficulty)
        if result := common.run_safely("Creating questions…", make):
            st.session_state.mcqs = result
    questions = st.session_state.get("mcqs", [])
    for n, q in enumerate(questions, 1):
        with st.container(border=True):
            st.markdown(f"**Q{n}. {q['question']}**")
            for letter, option in zip("ABCD", q["options"]):
                st.markdown(f"{letter}. {option}")
            with st.expander("Show answer"):
                st.success(f"{'ABCD'[q['correct_index']]}. {q['options'][q['correct_index']]}")
                st.markdown(q["explanation"])
                st.caption(q["page_reference"])
    if questions:
        st.download_button("⬇️ Download with answers", as_text(questions), "mcqs.txt")
