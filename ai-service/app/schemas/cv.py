"""Schemas for CV indexing, CV Coach (SV-AI1), and Evidence Matching (DN-AI1)."""

from pydantic import BaseModel, Field

from app.schemas.common import (
    EvidenceItem,
    MissingSkillItem,
    PostingContext,
    RewriteTipItem,
)


class CvIndexRequest(BaseModel):
    cvId: int = Field(..., gt=0)
    cvSignedUrl: str = Field(..., min_length=1)
    catalogSkills: list[str] = Field(default_factory=list)


class CvIndexResponse(BaseModel):
    cvId: int
    vectorPointId: str | None = None
    vectorPointIds: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    extractedSkills: list[str] = Field(default_factory=list)
    chunkCount: int
    pageCount: int


class CvCoachRequest(BaseModel):
    cvSignedUrl: str = Field(..., min_length=1)
    posting: PostingContext
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="cv-coach-v1", min_length=1)


class CvCoachResponse(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    evidences: list[EvidenceItem] = Field(default_factory=list)
    missingSkills: list[MissingSkillItem] = Field(default_factory=list)
    rewriteTips: list[RewriteTipItem] = Field(default_factory=list)
    modelVersion: str
    promptVersion: str


class MatchingRequest(BaseModel):
    cvSignedUrl: str = Field(..., min_length=1)
    posting: PostingContext
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="matching-v1", min_length=1)


class MatchingResponse(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    evidences: list[EvidenceItem] = Field(default_factory=list)
    missingSkills: list[MissingSkillItem] = Field(default_factory=list)
    modelVersion: str
    promptVersion: str
