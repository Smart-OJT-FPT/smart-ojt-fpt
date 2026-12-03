"""Schemas for GitHub Evidence Verification (DN-AI3 / FN-AI-11)."""

from pydantic import BaseModel, Field


class GithubVerifyRequest(BaseModel):
    cvSignedUrl: str = Field(..., min_length=1)
    claimedSkills: list[str] = Field(default_factory=list)
    githubUrls: list[str] = Field(default_factory=list)
    locale: str = Field(default="vi", pattern="^(vi|en)$")
    promptVersion: str = Field(default="github-verify-v1", min_length=1)


class GithubFindingItem(BaseModel):
    itemOrder: int = Field(..., ge=1)
    skillName: str
    repoUrl: str | None = None
    verified: bool = False
    text: str


class GithubVerifyResponse(BaseModel):
    summary: str
    findings: list[GithubFindingItem] = Field(default_factory=list)
    scannedRepos: list[str] = Field(default_factory=list)
    modelVersion: str
    promptVersion: str
