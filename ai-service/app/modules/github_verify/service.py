"""GitHub Evidence Verification module (DN-AI3 / FN-AI-11, BR-AI-GIT-001)."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.core.config import Settings
from app.pipelines.pdf_parser import fetch_and_parse_pdf
from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted
from app.harness_core.prompts import load_prompt
from app.schemas.github import (
    GithubFindingItem,
    GithubVerifyRequest,
    GithubVerifyResponse,
)

_GITHUB_URL_RE = re.compile(
    r"https?://(?:www\.)?github\.com/([A-Za-z0-9\-]+)(?:/([A-Za-z0-9._\-]+))?",
    re.IGNORECASE,
)


class _LlmGithubFinding(BaseModel):
    skillName: str
    repoUrl: str | None = None
    verified: bool = False
    text: str


class _LlmGithubOutput(BaseModel):
    summary: str
    findings: list[_LlmGithubFinding] = Field(default_factory=list)


def extract_github_targets(text: str, extra_urls: list[str] | None = None) -> list[tuple[str, str | None]]:
    """Extract unique (owner, repo_or_none) pairs from CV text and explicit URLs."""
    sources = [text] + (extra_urls or [])
    targets: list[tuple[str, str | None]] = []
    seen: set[tuple[str, str | None]] = set()
    for src in sources:
        for owner, repo in _GITHUB_URL_RE.findall(src or ""):
            clean_repo = repo.rstrip(".,;)") if repo else None
            key = (owner, clean_repo)
            if key not in seen:
                seen.add(key)
                targets.append(key)
    return targets[:10]


async def fetch_public_repos(
    targets: list[tuple[str, str | None]],
    *,
    timeout_seconds: float = 10.0,
) -> list[dict[str, Any]]:
    """Fetch public GitHub repository metadata via GitHub REST API (no private access)."""
    repos: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "SmartOJT-AI"}

    async with httpx.AsyncClient(timeout=timeout_seconds, headers=headers) as client:
        for owner, repo in targets:
            try:
                if repo:
                    resp = await client.get(f"https://api.github.com/repos/{owner}/{repo}")
                    items = [resp.json()] if resp.status_code == 200 else []
                else:
                    resp = await client.get(
                        f"https://api.github.com/users/{owner}/repos",
                        params={"type": "public", "sort": "updated", "per_page": 6},
                    )
                    items = resp.json() if resp.status_code == 200 and isinstance(resp.json(), list) else []
            except Exception:
                continue

            for item in items:
                if not isinstance(item, dict) or item.get("private"):
                    continue
                html_url = item.get("html_url")
                if not html_url or html_url in seen_urls:
                    continue
                seen_urls.add(html_url)
                repos.append(
                    {
                        "name": item.get("name"),
                        "url": html_url,
                        "description": item.get("description") or "",
                        "language": item.get("language"),
                        "topics": item.get("topics") or [],
                        "stars": item.get("stargazers_count", 0),
                    }
                )
    return repos


async def verify_github_evidence(
    req: GithubVerifyRequest,
    *,
    llm: GeminiClient,
    settings: Settings,
) -> GithubVerifyResponse:
    """Cross-check claimed CV skills against student's public GitHub repositories."""
    parsed = await fetch_and_parse_pdf(
        req.cvSignedUrl,
        timeout_seconds=settings.pdf_download_timeout_seconds,
        max_bytes=settings.max_pdf_size_bytes,
    )
    targets = extract_github_targets(parsed.full_text, req.githubUrls)
    if not targets:
        return GithubVerifyResponse(
            summary="Không tìm thấy liên kết GitHub công khai trong CV.",
            findings=[],
            scannedRepos=[],
            modelVersion=llm.model_name,
            promptVersion=req.promptVersion,
        )

    public_repos = await fetch_public_repos(targets, timeout_seconds=10.0)
    if not public_repos:
        return GithubVerifyResponse(
            summary="Không truy cập được repository GitHub công khai nào (hoặc tài khoản chưa có repo công khai).",
            findings=[],
            scannedRepos=[],
            modelVersion=llm.model_name,
            promptVersion=req.promptVersion,
        )

    masked_cv = mask_pii(parsed.full_text)
    prompt_payload = {
        "locale": req.locale,
        "claimedSkills": req.claimedSkills,
        "cvSummary": wrap_untrusted(masked_cv[:2000], "UNTRUSTED_CV_TEXT"),
        "publicRepos": wrap_untrusted(
            json.dumps(public_repos, ensure_ascii=False), "UNTRUSTED_REPO_DATA"
        ),
    }
    llm_result = llm.generate_structured(
        system_instruction=load_prompt("github_verify_v1"),
        user_prompt=json.dumps(prompt_payload, ensure_ascii=False),
        response_schema=_LlmGithubOutput,
    )

    findings = [
        GithubFindingItem(
            itemOrder=idx,
            skillName=f.skillName.strip(),
            repoUrl=f.repoUrl,
            verified=f.verified,
            text=f.text.strip(),
        )
        for idx, f in enumerate(llm_result.findings, start=1)
    ]
    return GithubVerifyResponse(
        summary=llm_result.summary.strip(),
        findings=findings,
        scannedRepos=[r["url"] for r in public_repos],
        modelVersion=llm.model_name,
        promptVersion=req.promptVersion,
    )
