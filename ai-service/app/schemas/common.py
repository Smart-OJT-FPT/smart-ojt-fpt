"""Shared Pydantic schemas used across AI-Service endpoints."""

from pydantic import BaseModel, Field


class SkillInput(BaseModel):
    skillName: str = Field(..., min_length=1)
    isRequired: bool = True


class PostingContext(BaseModel):
    title: str = Field(..., min_length=1)
    description: str = ""
    requirements: str = ""
    minimumGpa: float | None = None
    englishRequirement: str | None = None
    quotaCount: int | None = None
    skills: list[SkillInput] = Field(default_factory=list)


class EvidenceItem(BaseModel):
    itemOrder: int = Field(..., ge=1)
    quote: str = Field(..., min_length=1)
    page: int = Field(..., ge=1)
    startOffset: int = Field(..., ge=0)
    endOffset: int = Field(..., gt=0)


class MissingSkillItem(BaseModel):
    skillName: str = Field(..., min_length=1)


class RewriteTipItem(BaseModel):
    itemOrder: int = Field(..., ge=1)
    text: str = Field(..., min_length=1)
