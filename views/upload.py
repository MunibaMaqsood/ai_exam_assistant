import streamlit as st

from core import database, rag

from . import common


def render():
    st.title("📤 Upload study material")
    if message := st.session_state.pop("upload_messages", None):
        for added, text in message:
            (st.success if added else st.info)(text)
    files = st.file_uploader("Choose one or more PDF files", type="pdf", accept_multiple_files=True)
    if st.button("Process documents", type="primary", disabled=not files):
        results, failed = [], False
        for file in files:
            bar = st.progress(0.0, f"Processing {file.name}…")
            result = common.run_safely(
                f"Indexing {file.name}…", rag.index_pdf, file.name, file.getvalue(),
                lambda done, bar=bar, name=file.name: bar.progress(done, f"Embedding {name}…"))
            bar.empty()
            if result:
                results.append(result)
            else:
                failed = True
        if failed:  # stay on this run so the error stays visible
            for added, text in results:
                (st.success if added else st.info)(text)
        else:
            st.session_state.upload_messages = results
            st.rerun()  # refresh the sidebar document list

    st.subheader("Your library")
    documents = database.list_documents()
    if not documents:
        st.caption("Nothing uploaded yet.")
    for d in documents:
        with st.container(border=True):
            info, action = st.columns([5, 1])
            info.text(d["name"])
            info.caption(f"{d['pages']} pages · {d['chunks']} chunks · added {d['created']}")
            if action.button("🗑️ Delete", key=f"del{d['id']}"):
                database.delete_document(d["id"])
                st.rerun()
