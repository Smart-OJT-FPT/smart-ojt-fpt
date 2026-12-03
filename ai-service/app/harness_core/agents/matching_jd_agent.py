"""Matching & JD Worker Agent (wraps evidence_matching + jd_review under Harness)."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.core.config import Settings
from app.harness_core.agent_runner import AgentHarnessRunner
from app.modules.evidence_matching.service import match_cv_to_jd
from app.modules.jd_review.service import analyze_skill_gap, review_jd
from app.schemas.cv import MatchingRequest, MatchingResponse
from app.schemas.jd_skill import (
    JdReviewRequest,
    JdReviewResponse,
    SkillGapRequest,
    SkillGapResponse,
)


class MatchingJdAgent:
    AGENT_NAME = "matching_jd_agent"

    def __init__(self, *, runner: AgentHarnessRunner, llm: GeminiClient, settings: Settings) -> None:
        self._runner = runner
        self._llm = llm
        self._settings = settings

    async def match_cv_jd(self, req: MatchingRequest) -> MatchingResponse:
        return await self._runner.run_async(
            agent_name=self.AGENT_NAME,
            action="match_cv_to_jd",
            fn=lambda: match_cv_to_jd(req, llm=self._llm, settings=self._settings),
        )

    def review_jd(self, req: JdReviewRequest) -> JdReviewResponse:
        return self._runner.run_sync(
            agent_name=self.AGENT_NAME,
            action="review_jd",
            fn=lambda: review_jd(req, llm=self._llm),
        )

    def analyze_skill_gap(self, req: SkillGapRequest) -> SkillGapResponse:
        return self._runner.run_sync(
            agent_name=self.AGENT_NAME,
            action="analyze_skill_gap",
            fn=lambda: analyze_skill_gap(req, llm=self._llm),
        )
