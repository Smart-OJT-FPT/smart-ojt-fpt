"""Internal endpoint for Evidence-Grounded Matching (DN-AI1)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.harness_core.global_supervisor import GlobalSupervisor
from app.schemas.cv import MatchingRequest, MatchingResponse

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/matching", response_model=MatchingResponse)
async def post_matching(
    req: MatchingRequest,
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> MatchingResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings)
    return await sup.matching_jd.match_cv_jd(req)
