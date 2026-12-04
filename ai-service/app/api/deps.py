"""FastAPI dependency providers for LLM and Vector Store clients."""

from functools import lru_cache
from fastapi import Depends

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings, get_settings


@lru_cache(maxsize=1)
def _cached_llm(
    api_key: str,
    api_keys: str,
    model: str,
    emb_model: str,
    dim: int,
) -> GeminiClient:
    settings = get_settings()
    return GeminiClient(settings)


@lru_cache(maxsize=1)
def _cached_vector_store(url: str, api_key: str, col: str, cv_col: str) -> QdrantVectorStore:
    settings = get_settings()
    return QdrantVectorStore(settings)


def get_llm_client(settings: Settings = Depends(get_settings)) -> GeminiClient:
    return _cached_llm(
        settings.gemini_api_key,
        settings.gemini_api_keys,
        settings.gemini_model,
        settings.gemini_embedding_model,
        settings.embedding_dimension,
    )


def get_vector_store(settings: Settings = Depends(get_settings)) -> QdrantVectorStore:
    return _cached_vector_store(
        settings.qdrant_url,
        settings.qdrant_api_key,
        settings.qdrant_collection,
        settings.qdrant_cv_collection,
    )
