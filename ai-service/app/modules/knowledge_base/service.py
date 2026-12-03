"""Knowledge Base ingestion and removal module (FN-ADM-22, FN-ADM-23)."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings
from app.pipelines.chunker import chunk_text
from app.pipelines.embedding import embed_chunks
from app.pipelines.pdf_parser import fetch_and_parse_pdf
from app.schemas.chat import (
    KnowledgeDetailRequest,
    KnowledgeDetailResponse,
    KnowledgeIngestRequest,
    KnowledgeIngestResponse,
    KnowledgeRemoveRequest,
    KnowledgeRemoveResponse,
)


async def ingest_knowledge(
    req: KnowledgeIngestRequest,
    *,
    llm: GeminiClient,
    vector_store: QdrantVectorStore,
    settings: Settings,
) -> KnowledgeIngestResponse:
    """Extract text from contentText or fileSignedUrl, chunk, embed, and upsert to Qdrant."""
    raw_text = (req.contentText or "").strip()
    if not raw_text and req.fileSignedUrl:
        parsed = await fetch_and_parse_pdf(
            req.fileSignedUrl,
            timeout_seconds=settings.pdf_download_timeout_seconds,
            max_bytes=settings.max_pdf_size_bytes,
        )
        raw_text = parsed.full_text

    if not raw_text:
        raise ValueError("Either contentText or fileSignedUrl must provide indexable text.")

    chunks = chunk_text(raw_text, chunk_size=1600, overlap=150)
    vectors = embed_chunks(llm, chunks)
    point_ids = vector_store.upsert_knowledge_chunks(
        knowledge_document_id=req.knowledgeDocumentId,
        document_title=req.documentTitle,
        source_name=req.sourceName,
        chunks=chunks,
        vectors=vectors,
        is_active=req.isActive,
        effective_from_at=req.effectiveFromAt,
        effective_to_at=req.effectiveToAt,
    )
    return KnowledgeIngestResponse(
        knowledgeDocumentId=req.knowledgeDocumentId,
        vectorPointId=point_ids[0] if point_ids else None,
        chunkCount=len(chunks),
        vectorPointIds=point_ids,
    )


def remove_knowledge(
    req: KnowledgeRemoveRequest,
    *,
    vector_store: QdrantVectorStore,
) -> KnowledgeRemoveResponse:
    """Remove all vector points for a deactivated knowledge document."""
    vector_store.delete_knowledge_document(req.knowledgeDocumentId)
    return KnowledgeRemoveResponse(
        knowledgeDocumentId=req.knowledgeDocumentId,
        removed=True,
    )


def get_knowledge_detail(
    req: KnowledgeDetailRequest,
    *,
    vector_store: QdrantVectorStore,
) -> KnowledgeDetailResponse:
    """Assemble stored Qdrant chunks for a knowledge document."""
    rows = vector_store.get_knowledge_document_chunks(req.knowledgeDocumentId)
    if not rows:
        return KnowledgeDetailResponse(knowledgeDocumentId=req.knowledgeDocumentId)
    title = rows[0][2]
    source = rows[0][3]
    content = "\n\n".join(r[1].strip() for r in rows if r[1].strip())
    return KnowledgeDetailResponse(
        knowledgeDocumentId=req.knowledgeDocumentId,
        documentTitle=title,
        sourceName=source,
        contentText=content,
        chunkCount=len(rows),
    )
