"""Internal endpoints for CV indexing & CV Coach (SV-AI1)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client, get_vector_store
from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.harness_core.global_supervisor import GlobalSupervisor
from app.schemas.cv import (
    CvCoachRequest,
    CvCoachResponse,
    CvIndexRequest,
    CvIndexResponse,
)

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/cv-index", response_model=CvIndexResponse)
async def post_cv_index(
    req: CvIndexRequest,
    llm: GeminiClient = Depends(get_llm_client),
    vector_store: QdrantVectorStore = Depends(get_vector_store),
    settings: Settings = Depends(get_settings),
) -> CvIndexResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings, vector_store=vector_store)
    return await sup.cv_profile.index_cv(req, vector_store=vector_store)


@router.post("/cv-coach", response_model=CvCoachResponse)
async def post_cv_coach(
    req: CvCoachRequest,
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> CvCoachResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings)
    return await sup.cv_profile.analyze_cv(req)
