"""Recruiter Copilot Worker Agent (wraps interview_assistant under Harness)."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.core.config import Settings
from app.harness_core.agent_runner import AgentHarnessRunner
from app.modules.interview_assistant.service import (
    draft_rubric_and_email,
    generate_interview_questions,
)
from app.schemas.interview import (
    InterviewQuestionsRequest,
    InterviewQuestionsResponse,
    RubricEmailRequest,
    RubricEmailResponse,
)


class RecruiterCopilotAgent:
    AGENT_NAME = "recruiter_copilot_agent"

    def __init__(self, *, runner: AgentHarnessRunner, llm: GeminiClient, settings: Settings) -> None:
        self._runner = runner
        self._llm = llm
        self._settings = settings

    async def generate_questions(self, req: InterviewQuestionsRequest) -> InterviewQuestionsResponse:
        return await self._runner.run_async(
            agent_name=self.AGENT_NAME,
            action="generate_interview_questions",
            fn=lambda: generate_interview_questions(req, llm=self._llm, settings=self._settings),
        )

    def draft_rubric_and_email(self, req: RubricEmailRequest) -> RubricEmailResponse:
        return self._runner.run_sync(
            agent_name=self.AGENT_NAME,
            action="draft_rubric_and_email",
            fn=lambda: draft_rubric_and_email(req, llm=self._llm),
        )
