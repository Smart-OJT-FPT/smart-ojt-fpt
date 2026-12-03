"""Internal endpoints for RAG Chatbot (SV-AI3) and Knowledge Base (FN-ADM-22/23)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client, get_vector_store
from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.modules.knowledge_base.service import (
    get_knowledge_detail,
    ingest_knowledge,
    remove_knowledge,
)
from app.harness_core.global_supervisor import GlobalSupervisor
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    KnowledgeDetailRequest,
    KnowledgeDetailResponse,
    KnowledgeIngestRequest,
    KnowledgeIngestResponse,
    KnowledgeRemoveRequest,
    KnowledgeRemoveResponse,
)

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/chat", response_model=ChatResponse)
def post_chat(
    req: ChatRequest,
    llm: GeminiClient = Depends(get_llm_client),
    vector_store: QdrantVectorStore = Depends(get_vector_store),
    settings: Settings = Depends(get_settings),
) -> ChatResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings, vector_store=vector_store)
    assert sup.retrieve is not None
    return sup.retrieve.answer_chat(req)


@router.post("/knowledge/ingest", response_model=KnowledgeIngestResponse)
async def post_knowledge_ingest(
    req: KnowledgeIngestRequest,
    llm: GeminiClient = Depends(get_llm_client),
    vector_store: QdrantVectorStore = Depends(get_vector_store),
    settings: Settings = Depends(get_settings),
) -> KnowledgeIngestResponse:
    return await ingest_knowledge(
        req, llm=llm, vector_store=vector_store, settings=settings
    )


@router.post("/knowledge/remove", response_model=KnowledgeRemoveResponse)
def post_knowledge_remove(
    req: KnowledgeRemoveRequest,
    vector_store: QdrantVectorStore = Depends(get_vector_store),
) -> KnowledgeRemoveResponse:
    return remove_knowledge(req, vector_store=vector_store)


@router.post("/knowledge/detail", response_model=KnowledgeDetailResponse)
def post_knowledge_detail(
    req: KnowledgeDetailRequest,
    vector_store: QdrantVectorStore = Depends(get_vector_store),
) -> KnowledgeDetailResponse:
    return get_knowledge_detail(req, vector_store=vector_store)
