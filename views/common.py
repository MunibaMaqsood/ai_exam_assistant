"""Shared interface helpers."""
import base64
from html import escape

import streamlit as st

from core import config, database, llm, pdf_processor

PURPLE, PINK = "#7C3AED", "#EC4899"
GRADIENT = f"linear-gradient(120deg,{PURPLE},{PINK})"


def is_dark() -> bool:
    try:
        return st.context.theme.type == "dark"
    except Exception:  # older Streamlit, or no browser connected yet
        return False


def palette(dark: bool) -> dict:
    if dark:
        return dict(panel="#1B1428", line="#3A2D54", text="#F4EEFF", muted="#BBAAD8",
                    accent="#B794F6", pink="#F472B6", side="#100B19", flow="#0F0A18",
                    active="#2E2150", activeline="#8B5CF6",
                    hero="radial-gradient(ellipse at 90% 0%,#5B2D8A 0,transparent 60%),"
                         "linear-gradient(135deg,#2A1A44,#1B1428)",
                    banner="linear-gradient(135deg,#34195A,#4A1A48)")
    return dict(panel="#FFFFFF", line="#E3D6F7", text="#241A35", muted="#6B5A86",
                accent="#7C3AED", pink="#C026D3", side="#F3EBFE", flow="#F6F0FE",
                active="#E9DDFC", activeline="#A78BFA",
                hero="radial-gradient(ellipse at 90% 0%,#E9D5FF 0,transparent 60%),"
                     "linear-gradient(135deg,#FBF7FF,#F1E6FD)",
                banner="linear-gradient(135deg,#EFE2FD,#FCE4F1)")


def logo_uri(name: str, dark: bool) -> str:
    """The logo as an image address. Built here so it shows the configured app name."""
    text = "#F4EEFF" if dark else "#241A35"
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
    c = palette(is_dark())
    st.markdown(f"""
<style>
h1, h2, h3 {{letter-spacing:-.5px}}
h1 {{font-weight:850 !important}}
[data-testid="stSidebar"] {{background:{c['side']};border-right:1px solid {c['line']}}}
[data-testid="stSidebarNavItems"] {{counter-reset:nav}}
[data-testid="stSidebarNavLink"] {{counter-increment:nav;border:1px solid transparent;border-radius:9px}}
[data-testid="stSidebarNavLink"]::before {{content:counter(nav,decimal-leading-zero);color:{c['pink']};
       font-size:11px;font-weight:700;width:28px;flex:none;display:inline-block}}
[data-testid="stSidebarNavLink"][aria-current="page"] {{background:{c['active']} !important;
       border-color:{c['activeline']} !important}}
[data-testid^="stBaseButton-primary"] {{background:{GRADIENT} !important;border:none !important}}
[data-testid^="stBaseButton-primary"], [data-testid^="stBaseButton-primary"] p {{color:#fff !important;font-weight:700}}
.eyebrow {{color:{c['pink']};font-size:11px;letter-spacing:2px;text-transform:uppercase;font-weight:800}}
.side-note {{color:{c['muted']};font-size:12px;margin:6px 0}}
.bar {{height:6px;background:{c['line']};border-radius:10px;overflow:hidden}}
.bar span {{display:block;height:100%;background:{GRADIENT}}}
.st-key-hero {{background:{c['hero']};border:1px solid {c['line']};border-radius:19px;
       padding:clamp(22px,4vw,46px);margin-bottom:1rem}}
.hero-title {{font-size:clamp(30px,4.4vw,56px);font-weight:850;line-height:1.1;letter-spacing:-2px;
       margin:.4rem 0 .9rem;max-width:900px}}
.hero-text {{color:{c['muted']};font-size:1.05rem;max-width:760px;margin-bottom:.4rem}}
.tag {{display:inline-block;border:1px solid {c['line']};padding:3px 11px;border-radius:20px;
       color:{c['muted']};font-size:12px;margin:.6rem .4rem 0 0}}
.st-key-hero a[data-testid="stPageLink-NavLink"] {{background:{GRADIENT};border-radius:10px;
       padding:.55rem 1.1rem;width:fit-content}}
.st-key-hero a[data-testid="stPageLink-NavLink"] p {{color:#fff !important;font-weight:700}}
.st-key-banner {{background:{c['banner']};border:1px solid {c['line']};border-radius:14px;
       padding:.5rem 1.2rem;margin-bottom:1rem}}
.banner-text {{font-weight:750;font-size:1.1rem;color:{c['pink']};margin:.35rem 0}}
.st-key-banner a[data-testid="stPageLink-NavLink"] {{border:1px solid {c['pink']};border-radius:999px;
       padding:.3rem 1rem;width:fit-content}}
.st-key-banner a[data-testid="stPageLink-NavLink"] p {{color:{c['pink']} !important;font-weight:700}}
.st-key-banner [data-testid="stPageLink"] {{display:flex;justify-content:flex-end}}
.stat {{background:{c['panel']};border:1px solid {c['line']};border-radius:13px;padding:18px;height:100%}}
.stat .n {{font-size:30px;font-weight:800;line-height:1.2;width:fit-content;background:{GRADIENT};
       -webkit-background-clip:text;background-clip:text;color:transparent}}
.stat .l {{font-weight:650;margin-top:2px}}
.stat .d {{color:{c['muted']};font-size:13px;margin-top:4px}}
.sec-title {{font-size:24px;font-weight:800;letter-spacing:-.4px;margin:1.6rem 0 .3rem}}
.sec-sub {{color:{c['muted']};margin-bottom:.8rem}}
[class*="st-key-card_"] {{background:{c['panel']};border:1px solid {c['line']} !important;border-radius:13px;
       transition:transform .15s ease,border-color .15s ease}}
[class*="st-key-card_"]:hover {{border-color:{PINK} !important;transform:translateY(-2px)}}
.cat {{color:{c['pink']};font-size:11px;letter-spacing:1.5px;text-transform:uppercase;font-weight:800}}
[class*="st-key-card_"] a[data-testid="stPageLink-NavLink"] {{padding:0}}
[class*="st-key-card_"] a[data-testid="stPageLink-NavLink"] p {{font-weight:750;font-size:1.05rem}}
.st-key-how {{background:{c['panel']};border:1px solid {c['line']};border-radius:16px;
       padding:1rem 1.2rem;margin-top:1.4rem}}
.flow {{background:{c['flow']};border-left:3px solid {PINK};border-radius:8px;
       padding:14px 18px;font-family:Georgia,serif;font-size:1.05rem;margin:.6rem 0 1rem}}
.foot {{border-top:1px solid {c['line']};margin-top:2rem;padding-top:.9rem;color:{c['muted']};font-size:12px}}
</style>""", unsafe_allow_html=True)


def sidebar_library():
    """Small progress panel at the bottom of the sidebar."""
    s = database.stats()
    average = s["average"]
    note = "No quizzes taken yet" if average is None else f"Average quiz score {average:.0f}%"
    st.markdown(
        '<div class="eyebrow">Study library</div>'
        f'<div class="side-note">{s["documents"]} document{"" if s["documents"] == 1 else "s"} · '
        f'{s["pages"]} page{"" if s["pages"] == 1 else "s"} indexed</div>'
        f'<div class="bar"><span style="width:{average or 0:.0f}%"></span></div>'
        f'<div class="side-note">{note}</div>', unsafe_allow_html=True)


def section(title: str, subtitle: str = ""):
    sub = f'<div class="sec-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="sec-title">{title}</div>{sub}', unsafe_allow_html=True)


def stat(column, number, label, description):
    column.markdown(f'<div class="stat"><div class="n">{number}</div><div class="l">{label}</div>'
                    f'<div class="d">{description}</div></div>', unsafe_allow_html=True)


def footer():
    st.markdown(
        f'<div class="foot">{escape(config.app_name())} · AI answers can contain mistakes, so check '
        "important facts against your own material. Your PDFs and questions are sent to Google's "
        "Gemini API to produce answers.</div>", unsafe_allow_html=True)


def document_selector():
    documents = {d["id"]: d["name"] for d in database.list_documents()}
    with st.sidebar:
        st.divider()
        sidebar_library()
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
