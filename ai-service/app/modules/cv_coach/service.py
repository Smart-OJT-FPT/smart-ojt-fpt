"""CV Coach & CV Vector Indexing module (SV-AI1 / FN-AI-01 & FN-PROF-03)."""

from __future__ import annotations

import json
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings
from app.pipelines.chunker import chunk_text
from app.pipelines.embedding import embed_chunks
from app.pipelines.evidence import ground_evidences
from app.pipelines.pdf_parser import fetch_and_parse_pdf
from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted
from app.harness_core.prompts import load_prompt
from app.schemas.common import MissingSkillItem, RewriteTipItem
from app.schemas.cv import (
    CvCoachRequest,
    CvCoachResponse,
    CvIndexRequest,
    CvIndexResponse,
)


class _LlmCvSkillsOutput(BaseModel):
    skills: list[str] = Field(default_factory=list)


class _LlmCvCoachOutput(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    evidenceQuotes: list[str] = Field(default_factory=list)
    missingSkills: list[str] = Field(default_factory=list)
    rewriteTips: list[str] = Field(default_factory=list)


async def index_cv(
    req: CvIndexRequest,
    *,
    llm: GeminiClient,
    vector_store: QdrantVectorStore,
    settings: Settings,
) -> CvIndexResponse:
    """Download CV PDF, mask PII, chunk, embed, and upsert into Qdrant."""
    parsed = await fetch_and_parse_pdf(
        req.cvSignedUrl,
        timeout_seconds=settings.pdf_download_timeout_seconds,
        max_bytes=settings.max_pdf_size_bytes,
    )
    masked_text = mask_pii(parsed.full_text)
    chunks = chunk_text(masked_text)
    vectors = embed_chunks(llm, chunks)
    point_ids = vector_store.upsert_cv_chunks(
        cv_id=req.cvId,
        chunks=chunks,
        vectors=vectors,
    )

    extracted_skills: list[str] = []
    if masked_text.strip() and llm.is_configured:
        try:
            catalog_hint = (
                f"Canonical skill catalog (prefer exact names from this list when matched): {', '.join(req.catalogSkills[:150])}\n\n"
                if req.catalogSkills
                else ""
            )
            sk_res = llm.generate_structured(
                system_instruction=(
                    "Extract ONLY technical and professional skills explicitly mentioned in the CV. "
                    "Never invent or infer unmentioned skills. "
                    "When a CV skill matches an item in the canonical skill catalog (including common aliases like C# -> C# / .NET, ReactJS -> React, Postgres -> PostgreSQL), output the exact canonical catalog name."
                ),
                user_prompt=f"{catalog_hint}CV Content:\n{wrap_untrusted(masked_text[:12000], 'UNTRUSTED_CV_TEXT')}",
                response_schema=_LlmCvSkillsOutput,
                temperature=0.1,
            )
            seen: set[str] = set()
            for s in sk_res.skills:
                clean = s.strip()
                if clean and clean.lower() not in seen:
                    seen.add(clean.lower())
                    extracted_skills.append(clean)
            extracted_skills = extracted_skills[:30]
        except Exception:
            extracted_skills = []

    return CvIndexResponse(
        cvId=req.cvId,
        vectorPointId=point_ids[0] if point_ids else None,
        vectorPointIds=point_ids,
        skills=extracted_skills,
        extractedSkills=extracted_skills,
        chunkCount=len(chunks),
        pageCount=len(parsed.pages),
    )


async def analyze_cv_coach(
    req: CvCoachRequest,
    *,
    llm: GeminiClient,
    settings: Settings,
) -> CvCoachResponse:
    """Analyze a student's CV against a JD and return grounded evidence + STAR tips."""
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
        system_instruction=load_prompt("cv_coach_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmCvCoachOutput,
    )

    evidences = ground_evidences(parsed, llm_result.evidenceQuotes)
    missing = [MissingSkillItem(skillName=s.strip()) for s in llm_result.missingSkills if s.strip()]
    tips = [
        RewriteTipItem(itemOrder=i, text=t.strip())
        for i, t in enumerate((t for t in llm_result.rewriteTips if t.strip()), start=1)
    ]

    return CvCoachResponse(
        score=round(llm_result.score, 2),
        summary=llm_result.summary.strip(),
        evidences=evidences,
        missingSkills=missing,
        rewriteTips=tips,
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
