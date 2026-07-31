from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass

TOKEN_RE = re.compile(r"[a-zA-Z0-9çğıöşüÇĞİÖŞÜ]+")
STOPWORDS = {"a", "an", "are", "is", "the", "to", "what", "when", "how", "does"}


def tokenize(text: str) -> list[str]:
    tokens = []
    for raw_token in TOKEN_RE.findall(text):
        token = raw_token.casefold()
        if token in STOPWORDS:
            continue
        if len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        tokens.append(token)
    return tokens


def chunk_text(text: str, max_words: int = 90, overlap: int = 15) -> list[str]:
    words = text.split()
    if not words:
        return []
    chunks: list[str] = []
    step = max_words - overlap
    for start in range(0, len(words), step):
        chunk = words[start : start + max_words]
        if chunk:
            chunks.append(" ".join(chunk))
        if start + max_words >= len(words):
            break
    return chunks


def hashed_embedding(text: str, dimensions: int = 192) -> list[float]:
    """Stable local embedding used for deterministic demos and CI.

    Production deployments can replace this adapter with an embedding API while
    preserving the retrieval and evaluation contracts.
    """
    vector = [0.0] * dimensions
    for token in tokenize(text):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] & 1 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


@dataclass(frozen=True)
class Chunk:
    document_id: str
    title: str
    chunk_id: str
    text: str
    embedding: list[float]


@dataclass(frozen=True)
class SearchResult:
    chunk: Chunk
    score: float


class HybridRetriever:
    def __init__(self) -> None:
        self._chunks: list[Chunk] = []

    def add_document(self, document_id: str, title: str, text: str) -> int:
        new_chunks = [
            Chunk(
                document_id=document_id,
                title=title,
                chunk_id=f"{document_id}:{index}",
                text=chunk,
                embedding=hashed_embedding(chunk),
            )
            for index, chunk in enumerate(chunk_text(text))
        ]
        self._chunks = [c for c in self._chunks if c.document_id != document_id]
        self._chunks.extend(new_chunks)
        return len(new_chunks)

    @staticmethod
    def _lexical_score(question: str, chunk: Chunk) -> float:
        query_counts = Counter(tokenize(question))
        chunk_counts = Counter(tokenize(chunk.text))
        if not query_counts or not chunk_counts:
            return 0.0
        matched = sum(min(count, chunk_counts[token]) for token, count in query_counts.items())
        return matched / sum(query_counts.values())

    def search(self, question: str, top_k: int = 3) -> list[SearchResult]:
        if not self._chunks:
            return []

        query_vector = hashed_embedding(question)
        vector_rank = sorted(
            self._chunks,
            key=lambda chunk: cosine_similarity(query_vector, chunk.embedding),
            reverse=True,
        )
        lexical_rank = sorted(
            self._chunks,
            key=lambda chunk: self._lexical_score(question, chunk),
            reverse=True,
        )

        # Reciprocal Rank Fusion avoids fragile score calibration between retrievers.
        rrf_k = 60
        fused: dict[str, float] = {chunk.chunk_id: 0.0 for chunk in self._chunks}
        by_id = {chunk.chunk_id: chunk for chunk in self._chunks}
        for ranking in (vector_rank, lexical_rank):
            for rank, chunk in enumerate(ranking, start=1):
                fused[chunk.chunk_id] += 1 / (rrf_k + rank)

        ranked = sorted(fused.items(), key=lambda item: item[1], reverse=True)
        return [
            SearchResult(chunk=by_id[chunk_id], score=round(score, 6))
            for chunk_id, score in ranked[:top_k]
        ]
