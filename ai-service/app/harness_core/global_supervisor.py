"""Global Supervisor orchestrating all 6 Worker Agents under the Unified Harness."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import Settings
from app.harness_core.agent_runner import AgentHarnessRunner
from app.harness_core.agents import (
    CvProfileAgent,
    MatchingJdAgent,
    RecruiterCopilotAgent,
    RetrieveAgent,
)
from app.harness_core.supervisor import MockInterviewSupervisor


class GlobalSupervisor:
    """Single Supervisor entry point managing all 6 Worker Agents in AI-Service."""

    def __init__(
        self,
        *,
        llm: GeminiClient,
        settings: Settings,
        vector_store: QdrantVectorStore | None = None,
    ) -> None:
        self.runner = AgentHarnessRunner()
        self.cv_profile = CvProfileAgent(runner=self.runner, llm=llm, settings=settings)
        self.matching_jd = MatchingJdAgent(runner=self.runner, llm=llm, settings=settings)
        self.recruiter_copilot = RecruiterCopilotAgent(runner=self.runner, llm=llm, settings=settings)
        self.retrieve = (
            RetrieveAgent(runner=self.runner, llm=llm, vector_store=vector_store)
            if vector_store is not None
            else None
        )
        self.mock_interview = MockInterviewSupervisor(llm=llm, settings=settings)
