"""SQLite storage for documents, chunks (with embeddings) and chat history."""
import json
import sqlite3
from contextlib import contextmanager

import numpy as np

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sha256 TEXT NOT NULL UNIQUE,
    pages INTEGER NOT NULL,
    embedding_model TEXT NOT NULL,
    created TEXT DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS chunks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    page INTEGER NOT NULL,
    text TEXT NOT NULL,
    embedding BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS pages(
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    page INTEGER NOT NULL,
    text TEXT NOT NULL,
    PRIMARY KEY (document_id, page));
CREATE TABLE IF NOT EXISTS conversations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    created TEXT DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    sources TEXT NOT NULL DEFAULT '[]');
CREATE TABLE IF NOT EXISTS quiz_results(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    score REAL NOT NULL,
    total INTEGER NOT NULL,
    created TEXT DEFAULT (datetime('now','localtime')));
"""


@contextmanager
def connect():
    conn = sqlite3.connect(config.db_path(), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:  # commits, or rolls back on error
            conn.executescript(SCHEMA)
            yield conn
    finally:
        conn.close()


# ---------- documents ----------
def find_document(sha256: str):
    with connect() as c:
        return c.execute("SELECT * FROM documents WHERE sha256=?", (sha256,)).fetchone()


def add_document(name, sha256, pages, chunks, vectors, model) -> int:
    """pages: [(page_no, text)], chunks: [(page_no, text)], vectors: (n, dim) array."""
    with connect() as c:
        doc_id = c.execute(
            "INSERT INTO documents(name, sha256, pages, embedding_model) VALUES(?,?,?,?)",
            (name, sha256, len(pages), model)).lastrowid
        c.executemany("INSERT INTO pages VALUES(?,?,?)",
                      [(doc_id, p, t) for p, t in pages])
        c.executemany(
            "INSERT INTO chunks(document_id, page, text, embedding) VALUES(?,?,?,?)",
            [(doc_id, p, t, np.asarray(v, dtype="float32").tobytes())
             for (p, t), v in zip(chunks, vectors)])
        return doc_id


def list_documents() -> list[dict]:
    with connect() as c:
        return [dict(r) for r in c.execute(
            "SELECT d.*, (SELECT COUNT(*) FROM chunks WHERE document_id=d.id) AS chunks "
            "FROM documents d ORDER BY d.id")]


def delete_document(doc_id: int):
    with connect() as c:
        c.execute("DELETE FROM documents WHERE id=?", (doc_id,))


def get_chunks(doc_ids, model: str) -> list[dict]:
    if not doc_ids:
        return []
    marks = ",".join("?" * len(doc_ids))
    with connect() as c:
        rows = c.execute(
            f"SELECT c.page, c.text, c.embedding, d.name FROM chunks c "
            f"JOIN documents d ON d.id=c.document_id "
            f"WHERE d.id IN ({marks}) AND d.embedding_model=? ORDER BY c.id",
            (*doc_ids, model)).fetchall()
    return [{"document": r["name"], "page": r["page"], "text": r["text"],
             "vector": np.frombuffer(r["embedding"], dtype="float32")} for r in rows]


def get_pages(doc_ids, first=1, last=10**9) -> list[dict]:
    if not doc_ids:
        return []
    marks = ",".join("?" * len(doc_ids))
    with connect() as c:
        return [dict(r) for r in c.execute(
            f"SELECT d.name AS document, p.page, p.text FROM pages p "
            f"JOIN documents d ON d.id=p.document_id "
            f"WHERE d.id IN ({marks}) AND p.page BETWEEN ? AND ? ORDER BY d.id, p.page",
            (*doc_ids, first, last))]


# ---------- chat history ----------
def create_conversation(title: str) -> int:
    with connect() as c:
        return c.execute("INSERT INTO conversations(title) VALUES(?)",
                         (title.strip()[:60] or "New chat",)).lastrowid


def add_message(conversation_id, role, content, sources=None):
    with connect() as c:
        c.execute("INSERT INTO messages(conversation_id, role, content, sources) VALUES(?,?,?,?)",
                  (conversation_id, role, content, json.dumps(sources or [])))


def get_messages(conversation_id) -> list[dict]:
    with connect() as c:
        rows = c.execute("SELECT role, content, sources FROM messages "
                         "WHERE conversation_id=? ORDER BY id", (conversation_id,)).fetchall()
    return [{"role": r["role"], "content": r["content"],
             "sources": json.loads(r["sources"])} for r in rows]


def list_conversations() -> list[dict]:
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM conversations ORDER BY id DESC")]


def delete_conversation(conversation_id):
    with connect() as c:
        c.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))


def clear_history():
    with connect() as c:
        c.execute("DELETE FROM conversations")


# ---------- quiz results ----------
def add_quiz_result(score, total):
    with connect() as c:
        c.execute("INSERT INTO quiz_results(score, total) VALUES(?,?)", (score, total))


def stats() -> dict:
    with connect() as c:
        one = lambda q: c.execute(q).fetchone()[0]
        return {"documents": one("SELECT COUNT(*) FROM documents"),
                "pages": one("SELECT COUNT(*) FROM pages"),
                "chats": one("SELECT COUNT(*) FROM conversations"),
                "average": one("SELECT AVG(100.0*score/total) FROM quiz_results")}
