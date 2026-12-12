"""Text-to-speech."""
import io
import re

from gtts import gTTS

from .llm import AIError

LANGUAGES = {"English": "en", "Urdu": "ur", "Arabic": "ar", "French": "fr", "Hindi": "hi"}


def clean_for_speech(text: str) -> str:
    text = re.sub(r"\[[^\]]*p\.\s*\d+[^\]]*\]", "", text)  # page citations
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)  # markdown links
    text = re.sub(r"[*_#`>|]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def speak(text: str, language="en") -> bytes:
    spoken = clean_for_speech(text)[:3000]
    if not spoken:
        raise AIError("There is nothing to read aloud.")
    buffer = io.BytesIO()
    try:
        gTTS(spoken, lang=language).write_to_fp(buffer)
    except Exception as e:
        raise AIError("Text-to-speech failed. It needs an internet connection; try again.") from e
    return buffer.getvalue()
