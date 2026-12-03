"""Internal endpoints for Interview Assistant (DN-AI4, DN-AI5)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.modules.interview_assistant.service import (
    draft_rubric_and_email,
    generate_interview_questions,
)
from app.schemas.interview import (
    InterviewQuestionsRequest,
    InterviewQuestionsResponse,
    RubricEmailRequest,
    RubricEmailResponse,
)

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/interview-questions", response_model=InterviewQuestionsResponse)
async def post_interview_questions(
    req: InterviewQuestionsRequest,
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> InterviewQuestionsResponse:
    return await generate_interview_questions(req, llm=llm, settings=settings)


@router.post("/rubric-email", response_model=RubricEmailResponse)
def post_rubric_email(
    req: RubricEmailRequest,
    llm: GeminiClient = Depends(get_llm_client),
) -> RubricEmailResponse:
    return draft_rubric_and_email(req, llm=llm)
