"""Qdrant vector store client for RAG knowledge and CV embeddings."""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from typing import Any

from qdrant_client import QdrantClient, models

from app.core.config import Settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class KnowledgeHit:
    """Single retrieved knowledge chunk from Qdrant."""

    knowledge_document_id: int
    document_title: str
    source_name: str
    chunk_text: str
    score: float
    effective_from_at: str | None = None
    effective_to_at: str | None = None


class QdrantVectorStore:
    """Wrapper over QdrantClient for SmartOJT collections."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key or None,
            timeout=5.0,
        )

    def ensure_collection(self, collection_name: str) -> None:
        """Create collection if it does not exist."""
        existing = {c.name for c in self._client.get_collections().collections}
        if collection_name not in existing:
            self._client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=self._settings.embedding_dimension,
                    distance=models.Distance.COSINE,
                ),
            )

    def upsert_knowledge_chunks(
        self,
        *,
        knowledge_document_id: int,
        document_title: str,
        source_name: str,
        chunks: list[str],
        vectors: list[list[float]],
        is_active: bool = True,
        effective_from_at: str | None = None,
        effective_to_at: str | None = None,
    ) -> list[str]:
        """Upsert document chunks into the knowledge collection."""
        collection = self._settings.qdrant_collection
        self.ensure_collection(collection)

        # Remove older points for this document before re-indexing
        self.delete_knowledge_document(knowledge_document_id)

        points: list[models.PointStruct] = []
        point_ids: list[str] = []
        for idx, (chunk, vector) in enumerate(zip(chunks, vectors)):
            pid = str(
                uuid.uuid5(
                    uuid.NAMESPACE_DNS,
                    f"knowledge:{knowledge_document_id}:{idx}",
                )
            )
            point_ids.append(pid)
            points.append(
                models.PointStruct(
                    id=pid,
                    vector=vector,
                    payload={
                        "knowledgeDocumentId": knowledge_document_id,
                        "documentTitle": document_title,
                        "sourceName": source_name,
                        "chunkIndex": idx,
                        "chunkText": chunk,
                        "isActive": is_active,
                        "effectiveFromAt": effective_from_at,
                        "effectiveToAt": effective_to_at,
                    },
                )
            )

        if points:
            self._client.upsert(collection_name=collection, points=points)
        return point_ids

    def delete_knowledge_document(self, knowledge_document_id: int) -> None:
        """Delete all vector points belonging to a knowledgeDocumentId."""
        collection = self._settings.qdrant_collection
        existing = {c.name for c in self._client.get_collections().collections}
        if collection not in existing:
            return
        self._client.delete(
            collection_name=collection,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="knowledgeDocumentId",
                            match=models.MatchValue(value=knowledge_document_id),
                        )
                    ]
                )
            ),
        )

    def get_knowledge_document_chunks(
        self, knowledge_document_id: int
    ) -> list[tuple[int, str, str, str]]:
        """Retrieve all stored chunks for a knowledgeDocumentId ordered by chunkIndex."""
        collection = self._settings.qdrant_collection
        existing = {c.name for c in self._client.get_collections().collections}
        if collection not in existing:
            return []

        rows: list[tuple[int, str, str, str]] = []
        offset = None
        flt = models.Filter(
            must=[
                models.FieldCondition(
                    key="knowledgeDocumentId",
                    match=models.MatchValue(value=knowledge_document_id),
                )
            ]
        )
        while True:
            pts, offset = self._client.scroll(
                collection_name=collection,
                scroll_filter=flt,
                limit=256,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            for p in pts:
                payload: dict[str, Any] = p.payload or {}
                rows.append(
                    (
                        int(payload.get("chunkIndex", 0)),
                        str(payload.get("chunkText", "")),
                        str(payload.get("documentTitle", "")),
                        str(payload.get("sourceName", "")),
                    )
                )
            if offset is None:
                break

        rows.sort(key=lambda r: r[0])
        return rows

    def search_knowledge(
        self,
        *,
        query_vector: list[float],
        limit: int = 6,
        min_score: float = 0.0,
    ) -> list[KnowledgeHit]:
        """Search active knowledge chunks in Qdrant."""
        collection = self._settings.qdrant_collection
        existing = {c.name for c in self._client.get_collections().collections}
        if collection not in existing:
            return []

        response = self._client.query_points(
            collection_name=collection,
            query=query_vector,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="isActive",
                        match=models.MatchValue(value=True),
                    )
                ]
            ),
            limit=limit,
            score_threshold=min_score if min_score > 0 else None,
        )

        hits: list[KnowledgeHit] = []
        for point in response.points:
            payload: dict[str, Any] = point.payload or {}
            hits.append(
                KnowledgeHit(
                    knowledge_document_id=int(payload.get("knowledgeDocumentId", 0)),
                    document_title=str(payload.get("documentTitle", "")),
                    source_name=str(payload.get("sourceName", "")),
                    chunk_text=str(payload.get("chunkText", "")),
                    score=float(point.score),
                    effective_from_at=payload.get("effectiveFromAt"),
                    effective_to_at=payload.get("effectiveToAt"),
                )
            )
        return hits

    def upsert_cv_chunks(
        self,
        *,
        cv_id: int,
        chunks: list[str],
        vectors: list[list[float]],
    ) -> list[str]:
        """Upsert CV chunks into Qdrant and return point IDs (no PII stored)."""
        collection = self._settings.qdrant_cv_collection
        self.ensure_collection(collection)

        points: list[models.PointStruct] = []
        point_ids: list[str] = []
        for idx, (chunk, vector) in enumerate(zip(chunks, vectors)):
            pid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"cv:{cv_id}:{idx}"))
            point_ids.append(pid)
            points.append(
                models.PointStruct(
                    id=pid,
                    vector=vector,
                    payload={
                        "cvId": cv_id,
                        "chunkIndex": idx,
                        "chunkText": chunk,
                    },
                )
            )

        if points:
            self._client.upsert(collection_name=collection, points=points)
        return point_ids

    def health_status(self) -> str:
        """Check Qdrant connectivity."""
        try:
            self._client.get_collections()
            return "ok"
        except Exception as exc:
            logger.warning("Qdrant health check failed: %s", type(exc).__name__)
            return "unavailable"
