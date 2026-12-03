"""Internal endpoint for Natural Language Reschedule (SV-AI2)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient
from app.core.security import verify_internal_key
from app.modules.nl_reschedule.service import suggest_reschedule_slots
from app.schemas.reschedule import NlRescheduleRequest, NlRescheduleResponse

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


@router.post("/nl-reschedule", response_model=NlRescheduleResponse)
def post_nl_reschedule(
    req: NlRescheduleRequest,
    llm: GeminiClient = Depends(get_llm_client),
) -> NlRescheduleResponse:
    return suggest_reschedule_slots(req, llm=llm)
