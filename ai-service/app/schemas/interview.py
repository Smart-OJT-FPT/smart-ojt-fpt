"""Schemas for Interview Assistant (DN-AI4 / FN-AI-08 & DN-AI5 / FN-AI-09)."""

from pydantic import BaseModel, Field

from app.schemas.common import PostingContext


class InterviewQuestionsRequest(BaseModel):
    cvSignedUrl: str = Field(..., min_length=1)
    posting: PostingContext
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="interview-questions-v1", min_length=1)


class QuestionItem(BaseModel):
    itemOrder: int = Field(..., ge=1)
    question: str = Field(..., min_length=1)
    rationale: str = ""
    page: int | None = Field(default=None, ge=1)
    startOffset: int | None = Field(default=None, ge=0)
    endOffset: int | None = Field(default=None, gt=0)


class InterviewQuestionsResponse(BaseModel):
    questions: list[QuestionItem] = Field(default_factory=list)
    summary: str
    modelVersion: str
    promptVersion: str


class RubricEmailRequest(BaseModel):
    posting: PostingContext
    round: int = Field(default=1, ge=1)
    interviewFormat: str = Field(default="ONLINE")
    replyIntent: str = Field(..., pattern="^(NEXT_STEP|NOT_SELECTED|REQUEST_MORE_INFO)$")
    resultNote: str | None = None
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="rubric-email-v1", min_length=1)


class RubricCriterion(BaseModel):
    itemOrder: int = Field(..., ge=1)
    name: str
    description: str
    maxScore: int = Field(..., ge=1, le=100)


class RubricEmailResponse(BaseModel):
    rubricCriteria: list[RubricCriterion] = Field(default_factory=list)
    emailSubject: str
    emailBody: str
    modelVersion: str
    promptVersion: str
