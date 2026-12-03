"""Natural Language Reschedule module (SV-AI2 / FN-AI-03)."""

from __future__ import annotations

import json
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted
from app.harness_core.prompts import load_prompt
from app.schemas.reschedule import (
    NlRescheduleRequest,
    NlRescheduleResponse,
    SuggestedSlot,
)


class _LlmSlotPick(BaseModel):
    startsAt: str
    endsAt: str
    reason: str


class _LlmRescheduleOutput(BaseModel):
    summary: str
    suggestions: list[_LlmSlotPick] = Field(default_factory=list)


def suggest_reschedule_slots(
    req: NlRescheduleRequest,
    *,
    llm: GeminiClient,
) -> NlRescheduleResponse:
    """Rank pre-verified candidateSlots based on student natural-language availability."""
    if not req.candidateSlots:
        return NlRescheduleResponse(
            suggestions=[],
            summary="Không có ca trống khả dụng để gợi ý.",
            modelVersion=llm.model_name,
            promptVersion=req.promptVersion,
        )

    allowed_pairs = {(s.startsAt, s.endsAt) for s in req.candidateSlots}
    masked_availability = mask_pii(req.availabilityText)

    prompt_payload = {
        "availabilityText": wrap_untrusted(masked_availability, "UNTRUSTED_STUDENT_TEXT"),
        "timezone": req.timezone,
        "topK": req.topK,
        "candidateSlots": [s.model_dump() for s in req.candidateSlots],
    }
    llm_result = llm.generate_structured(
        system_instruction=load_prompt("nl_reschedule_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmRescheduleOutput,
    )

    verified: list[SuggestedSlot] = []
    seen: set[tuple[str, str]] = set()
    for pick in llm_result.suggestions:
        key = (pick.startsAt.strip(), pick.endsAt.strip())
        if key not in allowed_pairs or key in seen:
            continue
        seen.add(key)
        verified.append(
            SuggestedSlot(
                itemOrder=len(verified) + 1,
                startsAt=key[0],
                endsAt=key[1],
                reason=pick.reason.strip(),
            )
        )
        if len(verified) >= req.topK:
            break

    return NlRescheduleResponse(
        suggestions=verified,
        summary=llm_result.summary.strip(),
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
