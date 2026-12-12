"""Extract text from PDFs and split it into chunks that remember their page."""
import hashlib

import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

from . import config


class PDFError(Exception):
    pass


def file_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract_pages(data: bytes) -> list[tuple[int, str]]:
    """Return [(page_number, text)] for every page, numbered from 1."""
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as e:
        raise PDFError("This file could not be opened. Is it a valid PDF?") from e
    with doc:
        if doc.needs_pass:
            raise PDFError("This PDF is password protected. Remove the password and upload again.")
        pages = [(i + 1, page.get_text("text", sort=True).strip()) for i, page in enumerate(doc)]
    if not any(text for _, text in pages):
        raise PDFError("No text found. This looks like a scanned PDF; run OCR on it first.")
    return pages


def split_pages(pages) -> list[tuple[int, str]]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP)
    return [(number, chunk) for number, text in pages if text
            for chunk in splitter.split_text(text)]
