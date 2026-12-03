"""RAG Chatbot module with strict citation & escalation guardrails (SV-AI3 / FN-AI-05)."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.clients.vector_store import KnowledgeHit, QdrantVectorStore
from app.pipelines.embedding import embed_query
from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted
from app.harness_core.prompts import load_prompt
from app.schemas.chat import ChatRequest, ChatResponse, CitationItem

_RISKY_PATTERNS = re.compile(
    r"(?i)(đặc\s*cách|miễn\s*tín\s*chỉ|hoãn\s*ojt|bảo\s*lưu|đổi\s*doanh\s*nghiệp|"
    r"chuyển\s*công\s*ty\s*sau\s*chốt|tranh\s*chấp|khiếu\s*nại|quỵt\s*lương|hợp\s*đồng\s*lao\s*động)"
)


class _LlmRagOutput(BaseModel):
    answer: str
    citedDocumentIds: list[int] = Field(default_factory=list)
    isRisky: bool = False
    hasConflict: bool = False
    escalationReason: str | None = None


def _is_currently_effective(hit: KnowledgeHit, now: datetime) -> bool:
    if hit.effective_from_at:
        try:
            start = datetime.fromisoformat(hit.effective_from_at.replace("Z", "+00:00"))
            if start > now:
                return False
        except ValueError:
            pass
    if hit.effective_to_at:
        try:
            end = datetime.fromisoformat(hit.effective_to_at.replace("Z", "+00:00"))
            if end <= now:
                return False
        except ValueError:
            pass
    return True


def answer_rag_chat(
    req: ChatRequest,
    *,
    llm: GeminiClient,
    vector_store: QdrantVectorStore,
) -> ChatResponse:
    """Answer an OJT process question from Qdrant knowledge + backend structuredFacts."""
    masked_question = mask_pii(req.question)
    keyword_risky = bool(_RISKY_PATTERNS.search(masked_question))

    query_vector = embed_query(llm, masked_question)
    raw_hits = vector_store.search_knowledge(
        query_vector=query_vector,
        limit=6,
        min_score=req.minSimilarity,
    )
    now = datetime.now(timezone.utc)
    hits = [h for h in raw_hits if _is_currently_effective(h, now)]

    if not hits and not req.structuredFacts:
        return ChatResponse(
            answer=(
                "Hiện chưa tìm thấy tài liệu quy định phù hợp với ngưỡng tin cậy cho câu hỏi này. "
                "Câu hỏi của bạn đã được chuyển tới Phòng Quan hệ Doanh nghiệp (QHDN) để được hỗ trợ chính xác."
            ),
            citations=[],
            isRisky=True,
            hasConflict=False,
            escalationReason="LOW_SIMILARITY_OR_NO_KNOWLEDGE",
            modelVersion=llm.model_name,
            promptVersion=req.promptVersion,
        )

    prompt_payload = {
        "question": wrap_untrusted(masked_question, "UNTRUSTED_STUDENT_QUESTION"),
        "contextTermCode": req.contextTermCode,
        "history": [h.model_dump() for h in req.history[-6:]],
        "structuredFacts": req.structuredFacts,
        "knowledgeChunks": [
            {
                "knowledgeDocumentId": h.knowledge_document_id,
                "documentTitle": h.document_title,
                "sourceName": h.source_name,
                "relevanceScore": round(h.score, 4),
                "text": h.chunk_text,
            }
            for h in hits
        ],
    }

    llm_result = llm.generate_structured(
        system_instruction=load_prompt("rag_chat_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmRagOutput,
    )

    best_by_doc: dict[int, KnowledgeHit] = {}
    for h in hits:
        prev = best_by_doc.get(h.knowledge_document_id)
        if prev is None or h.score > prev.score:
            best_by_doc[h.knowledge_document_id] = h

    citations: list[CitationItem] = []
    seen_doc_ids: set[int] = set()
    target_ids = llm_result.citedDocumentIds or list(best_by_doc.keys())
    for doc_id in target_ids:
        if doc_id in seen_doc_ids or doc_id not in best_by_doc:
            continue
        seen_doc_ids.add(doc_id)
        hit = best_by_doc[doc_id]
        citations.append(
            CitationItem(
                citationOrder=len(citations) + 1,
                knowledgeDocumentId=hit.knowledge_document_id,
                documentTitle=hit.document_title,
                sourceName=hit.source_name,
                relevanceScore=round(min(max(hit.score, 0.0), 1.0), 4),
            )
        )

    is_risky = llm_result.isRisky or keyword_risky
    reason = llm_result.escalationReason
    if is_risky and not reason:
        reason = "RISKY_TOPIC_ESCALATED_TO_QHDN"
    elif llm_result.hasConflict and not reason:
        reason = "CONFLICTING_KNOWLEDGE_SOURCES"

    return ChatResponse(
        answer=llm_result.answer.strip(),
        citations=citations,
        isRisky=is_risky,
        hasConflict=llm_result.hasConflict,
        escalationReason=reason,
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
