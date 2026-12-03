"""Internal endpoints for JD Review (DN-AI2) and Skill-Gap Analysis (AD-05)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.harness_core.global_supervisor import GlobalSupervisor
from app.schemas.jd_skill import (
    JdReviewRequest,
    JdReviewResponse,
    SkillGapRequest,
    SkillGapResponse,
)

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/jd-review", response_model=JdReviewResponse)
def post_jd_review(
    req: JdReviewRequest,
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> JdReviewResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings)
    return sup.matching_jd.review_jd(req)


@router.post("/skill-gap", response_model=SkillGapResponse)
def post_skill_gap(
    req: SkillGapRequest,
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> SkillGapResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings)
    return sup.matching_jd.analyze_skill_gap(req)
