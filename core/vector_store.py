"""FAISS similarity search over the chunks of the selected documents."""
import faiss
import numpy as np


def _normalise(vectors) -> np.ndarray:
    v = np.array(vectors, dtype="float32", copy=True)
    faiss.normalize_L2(v)
    return v


def search(chunks: list[dict], query_vector, k: int) -> list[dict]:
    """Return the k chunks most similar to the query (cosine similarity)."""
    if not chunks:
        return []
    matrix = _normalise(np.vstack([c["vector"] for c in chunks]))
    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(matrix)
    scores, ids = index.search(_normalise([query_vector]), min(k, len(chunks)))
    return [{**{key: chunks[i][key] for key in ("document", "page", "text")},
             "score": float(s)} for s, i in zip(scores[0], ids[0]) if i >= 0]
