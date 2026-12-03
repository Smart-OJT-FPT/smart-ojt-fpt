"""CV & Profile Worker Agent (wraps cv_coach + github_verify under Harness)."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings
from app.harness_core.agent_runner import AgentHarnessRunner
from app.modules.cv_coach.service import analyze_cv_coach, index_cv
from app.modules.github_verify.service import verify_github_evidence
from app.schemas.cv import (
    CvCoachRequest,
    CvCoachResponse,
    CvIndexRequest,
    CvIndexResponse,
)
from app.schemas.github import GithubVerifyRequest, GithubVerifyResponse


class CvProfileAgent:
    AGENT_NAME = "cv_profile_agent"

    def __init__(self, *, runner: AgentHarnessRunner, llm: GeminiClient, settings: Settings) -> None:
        self._runner = runner
        self._llm = llm
        self._settings = settings

    async def index_cv(self, req: CvIndexRequest, *, vector_store: QdrantVectorStore) -> CvIndexResponse:
        return await self._runner.run_async(
            agent_name=self.AGENT_NAME,
            action="index_cv",
            fn=lambda: index_cv(req, llm=self._llm, vector_store=vector_store, settings=self._settings),
        )

    async def analyze_cv(self, req: CvCoachRequest) -> CvCoachResponse:
        return await self._runner.run_async(
            agent_name=self.AGENT_NAME,
            action="analyze_cv_coach",
            fn=lambda: analyze_cv_coach(req, llm=self._llm, settings=self._settings),
        )

    async def verify_github(self, req: GithubVerifyRequest) -> GithubVerifyResponse:
        return await self._runner.run_async(
            agent_name=self.AGENT_NAME,
            action="verify_github_evidence",
            fn=lambda: verify_github_evidence(req, llm=self._llm, settings=self._settings),
        )
