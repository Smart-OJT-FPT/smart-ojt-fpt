"""Interview Assistant module (DN-AI4 / FN-AI-08 & DN-AI5 / FN-AI-09)."""

from __future__ import annotations

import json
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.core.config import Settings
from app.pipelines.pdf_parser import fetch_and_parse_pdf
from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted
from app.harness_core.prompts import load_prompt
from app.schemas.interview import (
    InterviewQuestionsRequest,
    InterviewQuestionsResponse,
    QuestionItem,
    RubricCriterion,
    RubricEmailRequest,
    RubricEmailResponse,
)


class _LlmQuestion(BaseModel):
    question: str
    rationale: str = ""
    quote: str = ""


class _LlmQuestionsOutput(BaseModel):
    summary: str
    questions: list[_LlmQuestion] = Field(default_factory=list)


class _LlmRubricCriterion(BaseModel):
    name: str
    description: str
    maxScore: int = Field(default=10, ge=1, le=100)


class _LlmRubricEmailOutput(BaseModel):
    rubricCriteria: list[_LlmRubricCriterion] = Field(default_factory=list)
    emailSubject: str
    emailBody: str


async def generate_interview_questions(
    req: InterviewQuestionsRequest,
    *,
    llm: GeminiClient,
    settings: Settings,
) -> InterviewQuestionsResponse:
    """Generate targeted interview questions probing vague CV claims or missing skills."""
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
        system_instruction=load_prompt("interview_questions_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmQuestionsOutput,
    )

    items: list[QuestionItem] = []
    for idx, q in enumerate(llm_result.questions, start=1):
        loc = parsed.locate_quote(q.quote) if q.quote.strip() else None
        items.append(
            QuestionItem(
                itemOrder=idx,
                question=q.question.strip(),
                rationale=q.rationale.strip(),
                page=loc[0] if loc else None,
                startOffset=loc[1] if loc else None,
                endOffset=loc[2] if loc else None,
            )
        )

    return InterviewQuestionsResponse(
        questions=items,
        summary=llm_result.summary.strip(),
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )


def draft_rubric_and_email(
    req: RubricEmailRequest,
    *,
    llm: GeminiClient,
) -> RubricEmailResponse:
    """Draft an interview scoring rubric and a feedback email (Human-in-the-Loop)."""
    masked_note = mask_pii(req.resultNote or "")
    prompt_payload = {
        "locale": req.locale,
        "round": req.round,
        "interviewFormat": req.interviewFormat,
        "replyIntent": req.replyIntent,
        "resultNote": masked_note,
        "posting": req.posting.model_dump(),
    }
    llm_result = llm.generate_structured(
        system_instruction=load_prompt("rubric_email_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmRubricEmailOutput,
    )

    criteria = [
        RubricCriterion(
            itemOrder=idx,
            name=c.name.strip(),
            description=c.description.strip(),
            maxScore=c.maxScore,
        )
        for idx, c in enumerate(llm_result.rubricCriteria, start=1)
    ]

    return RubricEmailResponse(
        rubricCriteria=criteria,
        emailSubject=llm_result.emailSubject.strip(),
        emailBody=llm_result.emailBody.strip(),
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
