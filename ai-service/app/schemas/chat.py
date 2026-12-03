"""Schemas for RAG Chatbot (SV-AI3 / FN-AI-05) and Knowledge Base (FN-ADM-22, FN-ADM-23)."""

from typing import Any
from pydantic import BaseModel, Field


class ChatHistoryTurn(BaseModel):
    role: str = Field(..., pattern="^(STUDENT|BOT|ADMIN)$")
    text: str


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    history: list[ChatHistoryTurn] = Field(default_factory=list)
    contextTermCode: str | None = None
    structuredFacts: dict[str, Any] = Field(default_factory=dict)
    minSimilarity: float = Field(default=0.65, ge=0.0, le=1.0)
    promptVersion: str = Field(default="rag-chat-v1", min_length=1)


class CitationItem(BaseModel):
    citationOrder: int = Field(..., ge=1)
    knowledgeDocumentId: int
    documentTitle: str
    sourceName: str
    relevanceScore: float = Field(..., ge=0.0, le=1.0)


class ChatResponse(BaseModel):
    answer: str
    citations: list[CitationItem] = Field(default_factory=list)
    isRisky: bool = False
    hasConflict: bool = False
    escalationReason: str | None = None
    modelVersion: str
    promptVersion: str


class KnowledgeIngestRequest(BaseModel):
    knowledgeDocumentId: int = Field(..., gt=0)
    documentTitle: str = Field(..., min_length=1)
    sourceName: str = Field(..., min_length=1)
    contentText: str | None = None
    fileSignedUrl: str | None = None
    isActive: bool = True
    effectiveFromAt: str | None = None
    effectiveToAt: str | None = None


class KnowledgeIngestResponse(BaseModel):
    knowledgeDocumentId: int
    vectorPointId: str | None = None
    chunkCount: int
    vectorPointIds: list[str]


class KnowledgeRemoveRequest(BaseModel):
    knowledgeDocumentId: int = Field(..., gt=0)


class KnowledgeRemoveResponse(BaseModel):
    knowledgeDocumentId: int
    removed: bool


class KnowledgeDetailRequest(BaseModel):
    knowledgeDocumentId: int = Field(..., gt=0)


class KnowledgeDetailResponse(BaseModel):
    knowledgeDocumentId: int
    documentTitle: str = ""
    sourceName: str = ""
    contentText: str = ""
    chunkCount: int = 0
