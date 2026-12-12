"""Shared interface helpers."""
import base64
from html import escape

import streamlit as st

from core import config, database, llm, pdf_processor

PURPLE, PINK = "#7C3AED", "#EC4899"


def is_dark() -> bool:
    try:
        return st.context.theme.type == "dark"
    except Exception:  # older Streamlit, or no browser connected yet
        return False


def logo_uri(name: str, dark: bool) -> str:
    """The logo as an image address. Built here so it shows the configured app name."""
    text = "#E9D5FF" if dark else "#5B21B6"
    width = 64 + int(len(name) * 13)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="48" viewBox="0 0 {width} 48">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PURPLE}"/>'
        f'<stop offset="1" stop-color="{PINK}"/></linearGradient></defs>'
        '<rect width="48" height="48" rx="12" fill="url(#g)"/>'
        '<path d="M24 12 42 20 24 28 6 20Z" fill="#fff"/>'
        '<path d="M14 26v7c6 5 14 5 20 0v-7l-10 4.5Z" fill="#fff" fill-opacity=".8"/>'
        '<path d="M40 22v10" stroke="#FFD54F" stroke-width="2.5" stroke-linecap="round"/>'
        f'<text x="60" y="31" font-family="Arial, sans-serif" font-size="20" font-weight="700" '
        f'fill="{text}">{escape(name)}</text></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def apply_style():
    accent = "#F472B6" if is_dark() else "#DB2777"
    st.markdown(f"""
<style>
.hero {{background:linear-gradient(120deg,{PURPLE},{PINK});color:#fff;padding:1.8rem 2rem;
       border-radius:18px;margin-bottom:1rem;box-shadow:0 6px 22px rgba(124,58,237,.25)}}
.hero h1 {{color:#fff;margin:0;padding:0;font-size:1.9rem}}
.hero p {{margin:.4rem 0 0;opacity:.95}}
.hero .badge {{display:inline-block;background:rgba(255,255,255,.22);border-radius:999px;
       padding:.15rem .8rem;margin-bottom:.6rem;font-size:.85rem;font-weight:600}}
div[data-testid="stMetric"] {{background:rgba(124,58,237,.07);border:1px solid rgba(124,58,237,.25);
       border-radius:14px;padding:1rem}}
.section {{font-size:.8rem;letter-spacing:.09em;text-transform:uppercase;font-weight:700;
       color:{accent};margin:1.4rem 0 .5rem}}
[class*="st-key-card_"] {{transition:transform .15s ease,border-color .15s ease,box-shadow .15s ease}}
[class*="st-key-card_"]:hover {{border-color:{PINK} !important;transform:translateY(-3px);
       box-shadow:0 6px 18px rgba(236,72,153,.18)}}
.step {{font-weight:700;color:{accent}}}
</style>""", unsafe_allow_html=True)


def hero(title: str, subtitle: str, badge: str = ""):
    tag = f'<span class="badge">🏫 {escape(badge)}</span><br>' if badge else ""
    st.markdown(f'<div class="hero">{tag}<h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def section(title: str):
    st.markdown(f'<div class="section">{title}</div>', unsafe_allow_html=True)


def document_selector():
    documents = {d["id"]: d["name"] for d in database.list_documents()}
    with st.sidebar:
        st.divider()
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
