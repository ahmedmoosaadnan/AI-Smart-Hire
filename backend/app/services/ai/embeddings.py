"""Sentence Transformers embeddings: one shared model for JD, CV, and RAG."""
from __future__ import annotations
import math
from functools import lru_cache
from typing import Sequence

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384  # PostgreSQL pgvector VECTOR(384).

@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)

def embed_texts(texts: Sequence[str]) -> list[list[float]]:
    if not texts:
        return []
    if any(not isinstance(x, str) or not x.strip() for x in texts):
        raise ValueError("Embedding input strings must be nonempty.")
    encoded = _model().encode(list(texts), normalize_embeddings=True, show_progress_bar=False)
    vectors = [[float(x) for x in row] for row in encoded]
    if any(len(vector) != EMBEDDING_DIM for vector in vectors):
        raise RuntimeError("Embedding model dimension mismatch.")
    return vectors

def embed_query(question: str) -> list[float]:
    return embed_texts([question])[0]

def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b) or not a:
        raise ValueError("Embedding vectors must have the same nonzero dimensions.")
    n1 = math.sqrt(sum(x*x for x in a))
    n2 = math.sqrt(sum(x*x for x in b))
    if n1 == 0 or n2 == 0:
        return 0.0
    return max(-1.0, min(1.0, sum(x*y for x,y in zip(a,b)) / (n1*n2)))
