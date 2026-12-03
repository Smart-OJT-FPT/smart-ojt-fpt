"""Shared Pydantic schemas used across AI-Service endpoints."""

from pydantic import BaseModel, Field, field_validator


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

    @field_validator("skills", mode="before")
    @classmethod
    def _coerce_skills(cls, value):
        if not value:
            return []
        result = []
        for item in value:
            if isinstance(item, str):
                s = item.strip()
                if s:
                    result.append(SkillInput(skillName=s, isRequired=True))
            else:
                result.append(item)
        return result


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
