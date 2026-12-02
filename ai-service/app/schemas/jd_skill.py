"""Schemas for JD Review (DN-AI2 / FN-AI-10) and Skill Gap (AD-05)."""

from pydantic import BaseModel, Field

from app.schemas.common import MissingSkillItem, PostingContext, RewriteTipItem


class PoolSkillStat(BaseModel):
    skillName: str
    studentCount: int = Field(..., ge=0)


class PoolStats(BaseModel):
    totalStudents: int = Field(..., ge=0)
    gpaQualifiedCount: int = Field(default=0, ge=0)
    skills: list[PoolSkillStat] = Field(default_factory=list)


class JdReviewRequest(BaseModel):
    posting: PostingContext
    poolStats: PoolStats
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="jd-review-v1", min_length=1)


class JdReviewResponse(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    summary: str
    scarceSkills: list[MissingSkillItem] = Field(default_factory=list)
    rewriteTips: list[RewriteTipItem] = Field(default_factory=list)
    modelVersion: str
    promptVersion: str


class SkillGapInput(BaseModel):
    skillName: str
    demandCount: int = Field(..., ge=0)
    supplyCount: int = Field(..., ge=0)


class SkillGapRequest(BaseModel):
    termCode: str = Field(..., min_length=1)
    totalStudents: int = Field(..., ge=0)
    skills: list[SkillGapInput] = Field(default_factory=list)
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="skill-gap-v1", min_length=1)


class SkillGapRecommendation(BaseModel):
    skillName: str
    gapRatio: float
    recommendation: str


class SkillGapResponse(BaseModel):
    summary: str
    topGaps: list[SkillGapRecommendation] = Field(default_factory=list)
    modelVersion: str
    promptVersion: str
