"""Unified Agent Harness Runner providing tracing, timing, and error normalization."""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable
from typing import TypeVar

from pydantic import BaseModel

from app.core.logging import correlation_id_var

logger = logging.getLogger(__name__)

TResult = TypeVar("TResult")


class AgentTrace(BaseModel):
    correlationId: str
    agentName: str
    action: str
    latencyMs: float
    status: str


class AgentHarnessRunner:
    """Executes sync/async worker agent actions under uniform observability and guardrails."""

    def run_sync(
        self,
        *,
        agent_name: str,
        action: str,
        fn: Callable[[], TResult],
    ) -> TResult:
        cid = correlation_id_var.get() or "no-cid"
        t0 = time.perf_counter()
        try:
            result = fn()
            elapsed = round((time.perf_counter() - t0) * 1000.0, 2)
            logger.info(
                "HARNESS_TRACE cid=%s agent=%s action=%s status=ok latency_ms=%.2f",
                cid,
                agent_name,
                action,
                elapsed,
            )
            return result
        except Exception as exc:
            elapsed = round((time.perf_counter() - t0) * 1000.0, 2)
            logger.warning(
                "HARNESS_TRACE cid=%s agent=%s action=%s status=error err=%s latency_ms=%.2f",
                cid,
                agent_name,
                action,
                type(exc).__name__,
                elapsed,
            )
            raise

    async def run_async(
        self,
        *,
        agent_name: str,
        action: str,
        fn: Callable[[], Awaitable[TResult]],
    ) -> TResult:
        cid = correlation_id_var.get() or "no-cid"
        t0 = time.perf_counter()
        try:
            result = await fn()
            elapsed = round((time.perf_counter() - t0) * 1000.0, 2)
            logger.info(
                "HARNESS_TRACE cid=%s agent=%s action=%s status=ok latency_ms=%.2f",
                cid,
                agent_name,
                action,
                elapsed,
            )
            return result
        except Exception as exc:
            elapsed = round((time.perf_counter() - t0) * 1000.0, 2)
            logger.warning(
                "HARNESS_TRACE cid=%s agent=%s action=%s status=error err=%s latency_ms=%.2f",
                cid,
                agent_name,
                action,
                type(exc).__name__,
                elapsed,
            )
            raise
