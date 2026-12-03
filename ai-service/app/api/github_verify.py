"""Internal endpoint for GitHub Evidence Verification (DN-AI3 / FN-AI-11)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.harness_core.global_supervisor import GlobalSupervisor
from app.schemas.github import GithubVerifyRequest, GithubVerifyResponse

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/github-verify", response_model=GithubVerifyResponse)
async def post_github_verify(
    req: GithubVerifyRequest,
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> GithubVerifyResponse:
    sup = GlobalSupervisor(llm=llm, settings=settings)
    return await sup.cv_profile.verify_github(req)
