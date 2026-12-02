"""CLI script to ingest markdown/text OJT knowledge files into Qdrant.

Usage:
    python -m scripts.ingest_knowledge --dir data/knowledge
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import get_settings
from app.modules.knowledge_base.service import ingest_knowledge
from app.schemas.chat import KnowledgeIngestRequest


async def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest OJT knowledge docs into Qdrant.")
    parser.add_argument("--dir", default="data/knowledge", help="Directory containing .md/.txt files.")
    args = parser.parse_args()

    target_dir = Path(args.dir)
    if not target_dir.exists():
        raise SystemExit(f"Directory not found: {target_dir}")

    settings = get_settings()
    llm = GeminiClient(settings)
    vs = QdrantVectorStore(settings)

    files = sorted(
        [p for p in target_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".txt"}]
    )
    if not files:
        print("No .md or .txt files found to ingest.")
        return

    for idx, path in enumerate(files, start=1):
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if not text:
            continue
        req = KnowledgeIngestRequest(
            knowledgeDocumentId=idx,
            documentTitle=path.stem.replace("_", " "),
            sourceName="SmartOJT Seed Knowledge",
            contentText=text,
            isActive=True,
        )
        res = await ingest_knowledge(req, llm=llm, vector_store=vs, settings=settings)
        print(f"[{idx}] Ingested {path.name} -> {res.chunkCount} chunks")


if __name__ == "__main__":
    asyncio.run(main())
