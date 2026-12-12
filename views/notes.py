import streamlit as st

from core import generators

from . import common


def render():
    st.title("📝 Notes Generator")
    doc_ids = common.selected_documents()
    style = st.selectbox("Type of notes", list(generators.NOTE_STYLES))
    topic, first, last = common.scope_controls("notes")
    if st.button("Generate notes", type="primary"):
        def make():
            material, trimmed = generators.build_context(doc_ids, topic, first, last)
            return generators.notes(material, style), trimmed
        if result := common.run_safely("Writing your notes…", make):
            st.session_state.notes = result
    if "notes" in st.session_state:
        text, trimmed = st.session_state.notes
        if trimmed:
            st.warning("The material was too long to send in full, so each page was shortened. "
                       "Use a page range for complete notes on a chapter.")
        with st.container(border=True):
            st.markdown(text)
        st.download_button("⬇️ Download (.md)", text, "study_notes.md", "text/markdown")
