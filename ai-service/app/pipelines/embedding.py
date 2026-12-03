"""Embedding generation helpers (CO-13)."""

from __future__ import annotations

from app.clients.llm import GeminiClient


def embed_chunks(llm: GeminiClient, chunks: list[str]) -> list[list[float]]:
    """Generate dense vector embeddings for a list of text chunks."""
    if not chunks:
        return []
    return llm.embed_texts(chunks)


def embed_query(llm: GeminiClient, query: str) -> list[float]:
    """Generate a dense vector embedding for a single search query."""
    cleaned = query.strip()
    if not cleaned:
        raise ValueError("Query text for embedding must not be empty.")
    return llm.embed_texts([cleaned])[0]
