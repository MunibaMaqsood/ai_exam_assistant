"""Thin wrapper around the Gemini API with retries, model fallback and clear errors."""
import time

import numpy as np
from google import genai
from google.genai import errors, types

from . import config


class AIError(Exception):
    """An error with a message that is safe and useful to show to the student."""


def _client():
    key = config.api_key()
    if not key:
        raise AIError("No API key found. Add GEMINI_API_KEY to your .env file and restart the app.")
    # google-genai 3.x defaults to the "v1" API; v1beta supports system instructions
    # and structured (JSON schema) output, which this app relies on.
    return genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta"))


def _explain(error: Exception) -> str:
    code = getattr(error, "code", None)
    if code == 429:
        return "Gemini rate limit or quota reached. Wait a minute and try again."
    if code in (401, 403) or "API key" in str(error):
        return "Gemini rejected the API key. Check GEMINI_API_KEY in your .env file."
    if code == 404:
        return "The configured Gemini model is not available. Change the model name in .env."
    if code and code >= 500:
        return "Gemini is temporarily unavailable. Please try again shortly."
    return f"AI request failed: {str(error)[:300]}"


def _with_retry(call, attempts=3):
    for attempt in range(attempts):
        try:
            return call()
        except errors.APIError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
                time.sleep(5 * 3 ** attempt)  # 5s, 15s
                continue
            raise


def generate(contents, system: str, schema=None):
    """Return text, or a parsed Pydantic object when `schema` is given."""
    client = _client()
    kwargs = {"system_instruction": system}
    if schema is not None:
        kwargs.update(response_mime_type="application/json", response_schema=schema)
    cfg = types.GenerateContentConfig(**kwargs)
    models = config.chat_models()
    for i, model in enumerate(models):
        last = i == len(models) - 1
        try:
            response = _with_retry(
                lambda: client.models.generate_content(model=model, contents=contents, config=cfg),
                attempts=3 if last else 1)
        except errors.APIError as e:
            if not last and e.code in (404, 429, 500, 502, 503, 504):
                continue  # try the fallback model
            raise AIError(_explain(e)) from e
        except Exception as e:
            raise AIError(_explain(e)) from e
        if schema is None:
            if response.text:
                return response.text.strip()
        else:
            if isinstance(response.parsed, schema):
                return response.parsed
            try:
                return schema.model_validate_json(response.text or "")
            except ValueError as e:
                raise AIError("The AI returned an unreadable result. Please try again.") from e
        raise AIError("The AI returned an empty answer. Try rephrasing your request.")


def _embed(texts: list[str], progress=None) -> np.ndarray:
    client = _client()
    cfg = types.EmbedContentConfig(output_dimensionality=config.EMBED_DIM)
    vectors = []
    for start in range(0, len(texts), config.EMBED_BATCH):
        # One Content object per text: a plain list of strings would be merged into one vector.
        batch = [types.Content(parts=[types.Part.from_text(text=t)])
                 for t in texts[start:start + config.EMBED_BATCH]]
        try:
            result = _with_retry(lambda: client.models.embed_content(
                model=config.embedding_model(), contents=batch, config=cfg), attempts=4)
        except Exception as e:
            raise AIError(_explain(e)) from e
        if len(result.embeddings) != len(batch):
            raise AIError("The embedding service returned an unexpected number of vectors.")
        vectors.extend(e.values for e in result.embeddings)
        if progress:
            progress(len(vectors) / len(texts))
    return np.array(vectors, dtype="float32")


def embed_documents(chunks, title: str, progress=None) -> np.ndarray:
    return _embed([f"title: {title} | text: {c}" for c in chunks], progress)


def embed_query(query: str) -> np.ndarray:
    return _embed([f"task: search result | query: {query}"])[0]


def transcribe(audio_bytes: bytes, mime_type="audio/wav") -> str:
    return generate(
        [types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
         "Transcribe this recording."],
        "You transcribe speech. Return only the words spoken, with punctuation. "
        "Do not answer questions in the audio. If there is no speech, return [NO SPEECH].")
