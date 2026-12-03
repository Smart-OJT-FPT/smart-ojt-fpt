"""JD Review (DN-AI2 / FN-AI-10) and Skill-Gap Analysis (AD-05) module."""

from __future__ import annotations

import json
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.harness_core.prompts import load_prompt
from app.schemas.common import MissingSkillItem, RewriteTipItem
from app.schemas.jd_skill import (
    JdReviewRequest,
    JdReviewResponse,
    SkillGapRecommendation,
    SkillGapRequest,
    SkillGapResponse,
)


class _LlmJdReviewOutput(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    scarceSkills: list[str] = Field(default_factory=list)
    rewriteTips: list[str] = Field(default_factory=list)


class _LlmSkillGapOutput(BaseModel):
    summary: str
    recommendations: list[str] = Field(default_factory=list)


def review_jd(req: JdReviewRequest, *, llm: GeminiClient) -> JdReviewResponse:
    """Evaluate a job posting against aggregated student pool statistics."""
    prompt_payload = {
        "locale": req.locale,
        "posting": req.posting.model_dump(),
        "poolStats": req.poolStats.model_dump(),
    }
    llm_result = llm.generate_structured(
        system_instruction=load_prompt("jd_review_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmJdReviewOutput,
    )

    scarce = [MissingSkillItem(skillName=s.strip()) for s in llm_result.scarceSkills if s.strip()]
    tips = [
        RewriteTipItem(itemOrder=i, text=t.strip())
        for i, t in enumerate((t for t in llm_result.rewriteTips if t.strip()), start=1)
    ]

    return JdReviewResponse(
        score=round(llm_result.score, 2),
        summary=llm_result.summary.strip(),
        scarceSkills=scarce,
        rewriteTips=tips,
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )


def analyze_skill_gap(req: SkillGapRequest, *, llm: GeminiClient) -> SkillGapResponse:
    """Compute top skill gaps and generate curriculum/training recommendations."""
    sorted_skills = sorted(
        req.skills,
        key=lambda s: (s.resolved_demand - s.resolved_supply),
        reverse=True,
    )
    top = sorted_skills[:5]

    prompt_payload = {
        "locale": req.locale,
        "termCode": req.termCode,
        "totalStudents": req.totalStudents,
        "topGaps": [
            {
                "skillName": s.skillName,
                "demandCount": s.resolved_demand,
                "supplyCount": s.resolved_supply,
            }
            for s in top
        ],
    }
    llm_result = llm.generate_structured(
        system_instruction=load_prompt("jd_review_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmSkillGapOutput,
    )

    recs: list[SkillGapRecommendation] = []
    for idx, s in enumerate(top):
        demand = s.resolved_demand
        supply = s.resolved_supply
        gap_ratio = round((demand - supply) / demand, 2) if demand > 0 else 0.0
        rec_text = (
            llm_result.recommendations[idx].strip()
            if idx < len(llm_result.recommendations)
            else f"Tổ chức workshop bổ sung kỹ năng {s.skillName}."
        )
        recs.append(
            SkillGapRecommendation(
                skillName=s.skillName,
                gapRatio=gap_ratio,
                recommendation=rec_text,
            )
        )

    return SkillGapResponse(
        summary=llm_result.summary.strip(),
        topGaps=recs,
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
