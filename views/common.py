"""Shared interface helpers."""
import streamlit as st

from core import database, llm, pdf_processor

STYLE = """
<style>
.hero {background:linear-gradient(120deg,#3949AB,#5C6BC0);color:#fff;padding:1.6rem 2rem;
       border-radius:16px;margin-bottom:1rem}
.hero h1 {color:#fff;margin:0;padding:0;font-size:1.9rem}
.hero p {margin:.4rem 0 0;opacity:.92}
div[data-testid="stMetric"] {background:#fff;border:1px solid #E1E4F2;border-radius:12px;padding:1rem}
</style>
"""


def apply_style():
    st.markdown(STYLE, unsafe_allow_html=True)


def document_selector():
    documents = {d["id"]: d["name"] for d in database.list_documents()}
    with st.sidebar:
        if not documents:
            st.caption("No documents yet. Start with **Upload PDF**.")
            st.session_state.doc_ids = []
            return
        previous = st.session_state.get("known_docs", set())
        # Newly uploaded files are selected automatically; earlier choices are kept.
        chosen = [i for i in st.session_state.get("doc_ids", []) if i in documents]
        chosen += [i for i in documents if i not in previous and i not in chosen]
        st.session_state.known_docs = set(documents)
        st.session_state.doc_ids = chosen
        st.multiselect("📚 Study from", list(documents), format_func=documents.get, key="doc_ids")


def selected_documents() -> list[int]:
    ids = st.session_state.get("doc_ids", [])
    if not ids:
        st.info("Upload a PDF, or select one under **Study from** in the sidebar.")
        st.stop()
    return ids


def run_safely(message, function, *args):
    """Run an AI task with a spinner. Returns None and shows the problem if it fails."""
    try:
        with st.spinner(message):
            return function(*args)
    except (llm.AIError, pdf_processor.PDFError) as e:
        st.error(str(e))
    except Exception as e:  # last resort, so the app never shows a raw traceback
        st.error(f"Something went wrong: {type(e).__name__}: {e}")
    return None


def scope_controls(key):
    """Topic and page-range inputs shared by the generator pages."""
    topic = st.text_input("Topic (leave empty to cover everything)", key=f"{key}_topic")
    first, last = 1, 10**9
    with st.expander("Limit to a page range (useful for one chapter)"):
        if st.checkbox("Use a page range", key=f"{key}_range"):
            a, b = st.columns(2)
            first = a.number_input("From page", 1, value=1, key=f"{key}_first")
            last = b.number_input("To page", 1, value=20, key=f"{key}_last")
            st.caption("Page numbers apply to every selected document.")
    return topic, int(first), int(last)


def show_sources(sources):
    if sources:
        with st.expander("📄 Retrieved passages"):
            for s in sources:
                st.caption(f"{s['document']}, page {s['page']}")
                st.text(s["text"])
