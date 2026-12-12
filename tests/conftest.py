"""A temporary database and a fake AI, so tests need no API key or internet."""
import sys
from pathlib import Path

import numpy as np
import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import generators, llm  # noqa: E402

WORDS = ["photosynthesis", "chlorophyll", "mitosis", "cell", "newton", "force"]


def vector(text):
    return np.array([text.lower().count(w) for w in WORDS] + [0.1], dtype="float32")


def fake_generate(contents, system, schema=None):
    if schema is None:
        if not isinstance(contents, str):
            return "What is photosynthesis?"  # transcription
        return "Plants make food using light [biology.pdf, p. 1]."
    mcq = generators.MCQ(question="What captures light?",
                         options=["Chlorophyll", "Nucleus", "Ribosome", "Membrane"],
                         correct_index=0, explanation="Chlorophyll absorbs light.",
                         page_reference="[biology.pdf, p. 1]")
    short = generators.ShortQuestion(question="Define mitosis.", model_answer="Cell division.",
                                     page_reference="[biology.pdf, p. 2]")
    return {
        generators.MCQSet: lambda: generators.MCQSet(questions=[mcq] * 5),
        generators.ShortQuestionSet: lambda: generators.ShortQuestionSet(questions=[short] * 2),
        generators.Grade: lambda: generators.Grade(score=0.5, feedback="Partly right."),
        generators.ImportantQuestions: lambda: generators.ImportantQuestions(
            topics=[generators.Topic(topic="Photosynthesis", why_important="Core idea")],
            short_questions=[short], long_questions=[short], likely_exam_questions=[short]),
    }[schema]()


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("APP_PASSWORD", "")
    monkeypatch.setattr(llm, "generate", fake_generate)
    monkeypatch.setattr(llm, "embed_documents",
                        lambda chunks, title, progress=None: np.array([vector(c) for c in chunks]))
    monkeypatch.setattr(llm, "embed_query", vector)


@pytest.fixture
def pdf_bytes():
    doc = pymupdf.open()
    for text in ["Photosynthesis: chlorophyll captures light energy.",
                 "Mitosis is the division of a cell into two cells."]:
        doc.new_page().insert_text((72, 72), text)
    return doc.tobytes()
