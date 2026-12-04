"""Automatic Qdrant knowledge-base bootstrap on AI-Service startup."""

from __future__ import annotations

import asyncio
import json
import logging
import os
from pathlib import Path

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings
from app.modules.knowledge_base.service import ingest_knowledge
from app.schemas.chat import KnowledgeIngestRequest

logger = logging.getLogger(__name__)

_BUNDLE_PATH = Path(__file__).resolve().parents[3] / "data" / "knowledge_bundle.json"


async def bootstrap_knowledge_if_empty(settings: Settings) -> None:
    """Populate Qdrant smartojt_knowledge from data/knowledge_bundle.json when empty."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    if not settings.get_gemini_api_keys():
        logger.warning("GEMINI_API_KEY(S) is not configured; skipping Qdrant knowledge auto-bootstrap.")
        return
    if not _BUNDLE_PATH.exists():
        logger.warning("Knowledge bundle not found at %s; skipping auto-bootstrap.", _BUNDLE_PATH)
        return

    vs = QdrantVectorStore(settings)
    collection = settings.qdrant_collection

    # Wait briefly for Qdrant to become ready when started together via docker compose
    existing: set[str] = set()
    for attempt in range(1, 11):
        try:
            existing = {c.name for c in vs._client.get_collections().collections}
            break
        except Exception as exc:
            if attempt == 10:
                logger.warning("Qdrant unreachable during auto-bootstrap: %s", exc)
                return
            await asyncio.sleep(2.0)

    if collection in existing:
        try:
            info = vs._client.get_collection(collection)
            if (info.points_count or 0) > 0:
                logger.info(
                    "Qdrant collection '%s' already has %s points; skipping auto-bootstrap.",
                    collection,
                    info.points_count,
                )
                return
        except Exception as exc:
            logger.warning("Failed to inspect Qdrant collection '%s': %s", collection, exc)

    items = json.loads(_BUNDLE_PATH.read_text(encoding="utf-8"))
    logger.info(
        "Auto-bootstrapping Qdrant collection '%s' with %d documents...",
        collection,
        len(items),
    )
    llm = GeminiClient(settings)
    vs.ensure_collection(collection)

    ingested = 0
    for item in items:
        try:
            req = KnowledgeIngestRequest(
                knowledgeDocumentId=int(item["knowledgeDocumentId"]),
                documentTitle=str(item["documentTitle"]),
                sourceName=str(item["sourceName"]),
                contentText=str(item["contentText"]),
                isActive=True,
            )
            await ingest_knowledge(req, llm=llm, vector_store=vs, settings=settings)
            ingested += 1
        except Exception as exc:
            logger.warning(
                "Failed to ingest bundled doc %s: %s",
                item.get("knowledgeDocumentId"),
                exc,
            )

    logger.info("Qdrant auto-bootstrap completed: %d/%d documents indexed.", ingested, len(items))
