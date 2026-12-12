import streamlit as st

from core import generators

from . import common

SECTIONS = [("short_questions", "Short questions"), ("long_questions", "Long questions"),
            ("likely_exam_questions", "Likely exam questions")]


def render():
    st.title("⭐ Important Questions")
    st.caption("AI practice suggestions based on your material, not a prediction of the real paper.")
    doc_ids = common.selected_documents()
    topic, first, last = common.scope_controls("imp")
    if st.button("Find important questions", type="primary"):
        def make():
            material, _ = generators.build_context(doc_ids, topic, first, last)
            return generators.important_questions(material).model_dump()
        if result := common.run_safely("Analysing your material…", make):
            st.session_state.important = result
    data = st.session_state.get("important")
    if not data:
        return
    tabs = st.tabs(["Important topics"] + [title for _, title in SECTIONS])
    lines = ["# Important topics"]
    with tabs[0]:
        for t in data["topics"]:
            st.markdown(f"**{t['topic']}**: {t['why_important']}")
            lines.append(f"- **{t['topic']}**: {t['why_important']}")
    for tab, (key, title) in zip(tabs[1:], SECTIONS):
        lines.append(f"\n# {title}")
        with tab:
            for n, q in enumerate(data[key], 1):
                with st.expander(f"{n}. {q['question']}"):
                    st.markdown(q["model_answer"])
                    st.caption(q["page_reference"])
                lines.append(f"{n}. {q['question']}\n\n   {q['model_answer']} ({q['page_reference']})")
    st.download_button("⬇️ Download (.md)", "\n".join(lines), "important_questions.md")
