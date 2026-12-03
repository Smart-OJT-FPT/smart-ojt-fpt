"""Retrieve Worker Agent (wraps rag_chat + Qdrant retrieval under Harness)."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.harness_core.agent_runner import AgentHarnessRunner
from app.modules.rag_chat.service import answer_rag_chat
from app.schemas.chat import ChatRequest, ChatResponse


class RetrieveAgent:
    AGENT_NAME = "retrieve_agent"

    def __init__(
        self,
        *,
        runner: AgentHarnessRunner,
        llm: GeminiClient,
        vector_store: QdrantVectorStore,
    ) -> None:
        self._runner = runner
        self._llm = llm
        self._vector_store = vector_store

    def answer_chat(self, req: ChatRequest) -> ChatResponse:
        return self._runner.run_sync(
            agent_name=self.AGENT_NAME,
            action="answer_rag_chat",
            fn=lambda: answer_rag_chat(req, llm=self._llm, vector_store=self._vector_store),
        )
