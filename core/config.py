"""Settings, read from environment variables, .env or Streamlit secrets."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200
TOP_K = 6
EMBED_DIM = 768
EMBED_BATCH = 32
MAX_CONTEXT_CHARS = 300_000  # material sent to the model for notes, quizzes, etc.


def get(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value
    try:  # Streamlit Community Cloud stores secrets here
        import streamlit as st

        return str(st.secrets.get(name, default))
    except Exception:
        return default


def api_key() -> str:
    key = get("GEMINI_API_KEY").strip()
    return "" if key == "your_key_here" else key


def chat_models() -> list[str]:
    models = [get("GEMINI_MODEL", "gemini-3.8-flash"),
              get("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite")]
    return list(dict.fromkeys(m for m in models if m))


def embedding_model() -> str:
    return get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2")


def app_name() -> str:
    return get("APP_NAME", "ExamPrep AI").strip()[:30] or "ExamPrep AI"


def university() -> str:
    return get("UNIVERSITY_NAME").strip()[:80]


def db_path() -> Path:
    path = Path(get("DB_PATH", str(ROOT / "data" / "exam_assistant.db")))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
