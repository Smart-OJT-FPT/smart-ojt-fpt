"""Evidence-Grounded CV-JD Matching module (DN-AI1 / FN-AI-02)."""

from __future__ import annotations

import json
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.core.config import Settings
from app.pipelines.evidence import ground_evidences
from app.pipelines.pdf_parser import fetch_and_parse_pdf
from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted
from app.harness_core.prompts import load_prompt
from app.schemas.common import MissingSkillItem
from app.schemas.cv import MatchingRequest, MatchingResponse


class _LlmMatchingOutput(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    evidenceQuotes: list[str] = Field(default_factory=list)
    missingSkills: list[str] = Field(default_factory=list)


async def match_cv_to_jd(
    req: MatchingRequest,
    *,
    llm: GeminiClient,
    settings: Settings,
) -> MatchingResponse:
    """Score candidate CV against JD with verbatim PDF coordinates."""
    parsed = await fetch_and_parse_pdf(
        req.cvSignedUrl,
        timeout_seconds=settings.pdf_download_timeout_seconds,
        max_bytes=settings.max_pdf_size_bytes,
    )
    masked_cv = mask_pii(parsed.full_text)

    prompt_payload = {
        "locale": req.locale,
        "posting": req.posting.model_dump(),
        "cvText": wrap_untrusted(masked_cv, "UNTRUSTED_CV_TEXT"),
    }
    llm_result = llm.generate_structured(
        system_instruction=load_prompt("matching_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmMatchingOutput,
    )

    evidences = ground_evidences(parsed, llm_result.evidenceQuotes)
    missing = [MissingSkillItem(skillName=s.strip()) for s in llm_result.missingSkills if s.strip()]

    return MatchingResponse(
        score=round(llm_result.score, 2),
        summary=llm_result.summary.strip(),
        evidences=evidences,
        missingSkills=missing,
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
