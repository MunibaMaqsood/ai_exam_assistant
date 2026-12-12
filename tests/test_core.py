import pymupdf
import pytest

from core import database, generators, llm, pdf_processor, rag, voice


def test_index_retrieve_and_answer(pdf_bytes):
    added, _ = rag.index_pdf("biology.pdf", pdf_bytes)
    assert added
    assert not rag.index_pdf("copy.pdf", pdf_bytes)[0]  # duplicate is skipped
    ids = [d["id"] for d in database.list_documents()]
    assert rag.retrieve("what is mitosis", ids, k=1)[0]["page"] == 2
    reply, sources = rag.answer("What is photosynthesis?", ids)
    assert "light" in reply and sources[0]["page"] == 1


def test_no_documents_means_not_found():
    reply, sources = rag.answer("Anything?", [])
    assert reply.startswith(rag.NOT_FOUND) and sources == []


def test_bad_and_scanned_pdfs_are_rejected():
    with pytest.raises(pdf_processor.PDFError):
        pdf_processor.extract_pages(b"not a pdf")
    blank = pymupdf.open()
    blank.new_page()
    with pytest.raises(pdf_processor.PDFError, match="scanned"):
        pdf_processor.extract_pages(blank.tobytes())


def test_page_range_and_delete(pdf_bytes):
    rag.index_pdf("biology.pdf", pdf_bytes)
    doc_id = database.list_documents()[0]["id"]
    material, trimmed = generators.build_context([doc_id], first=2, last=2)
    assert "Mitosis" in material and "Photosynthesis" not in material and not trimmed
    database.delete_document(doc_id)
    assert database.get_chunks([doc_id], "gemini-embedding-2") == []
    assert database.stats()["pages"] == 0


def test_mcqs_are_validated_and_shuffled_safely():
    def make(options, index):
        return generators.MCQ(question="q", options=options, correct_index=index,
                              explanation="e", page_reference="p")
    good = make(["right", "b", "c", "d"], 0)
    bad = [make(["a", "a", "c", "d"], 0), make(["a", "b"], 0), make(["a", "b", "c", "d"], 7)]
    for _ in range(20):
        result = generators.clean_mcqs([good, *bad], 10)
        assert len(result) == 1
        assert result[0]["options"][result[0]["correct_index"]] == "right"


def test_grading_empty_answer():
    assert generators.grade_short_answer("q", "a", "  ")["score"] == 0


def test_history():
    cid = database.create_conversation("First question")
    database.add_message(cid, "user", "hello")
    assert database.get_messages(cid)[0]["content"] == "hello"
    database.clear_history()
    assert database.list_conversations() == [] and database.get_messages(cid) == []


def test_speech_text_is_cleaned():
    assert voice.clean_for_speech("**Light** [bio.pdf, p. 3] is `energy`") == "Light is energy"


def test_missing_key_is_explained(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "your_key_here")
    with pytest.raises(llm.AIError, match="API key"):
        llm._client()
