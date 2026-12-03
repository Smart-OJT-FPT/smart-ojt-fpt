"""Deterministic State Machine, Loop Budget, and Context Window Budgeting."""

from __future__ import annotations

from app.harness_core.schemas import InterviewStage, SessionState, TurnDecision, TurnRecord

STAGE_ORDER: tuple[InterviewStage, ...] = (
    "GREETING_WARMUP",
    "CV_DEEP_DIVE",
    "JD_TECHNICAL",
    "BEHAVIORAL_STAR",
    "CLOSING",
)

STAGE_QUOTA: dict[InterviewStage, int] = {
    "GREETING_WARMUP": 1,
    "CV_DEEP_DIVE": 1,
    "JD_TECHNICAL": 1,
    "BEHAVIORAL_STAR": 1,
    "CLOSING": 1,
}


def advance_state(
    state: SessionState,
    requested_decision: TurnDecision,
    target_skill: str = "",
) -> tuple[SessionState, TurnDecision, bool]:
    """Advance SessionState while enforcing loop budgets and stage transitions.

    Returns (updated_state, effective_decision, is_ended).
    """
    updated = state.model_copy(deep=True)
    if target_skill and target_skill not in updated.coveredTopics:
        updated.coveredTopics.append(target_skill)

    # Hard cap on total session turns
    if updated.turnCount >= updated.maxTurns or updated.currentStage == "CLOSING":
        updated.turnCount += 1
        return updated, "END_INTERVIEW", True

    # Enforce follow-up budget per topic
    effective_decision: TurnDecision = requested_decision
    if requested_decision == "FOLLOW_UP":
        if updated.followupCount >= updated.maxFollowupsPerTopic:
            effective_decision = "NEXT_QUESTION"
        else:
            updated.followupCount += 1
            updated.turnCount += 1
            return updated, "FOLLOW_UP", False

    if effective_decision == "END_INTERVIEW":
        # Allow early end only if already past CV_DEEP_DIVE; otherwise force next stage
        if STAGE_ORDER.index(updated.currentStage) >= STAGE_ORDER.index("JD_TECHNICAL"):
            updated.currentStage = "CLOSING"
            updated.turnCount += 1
            return updated, "END_INTERVIEW", True
        effective_decision = "NEXT_QUESTION"

    # Reset follow-up counter on topic switch
    updated.followupCount = 0
    updated.turnCount += 1

    quota = STAGE_QUOTA[updated.currentStage]
    if updated.stageTurnCount < quota:
        updated.stageTurnCount += 1
    else:
        idx = STAGE_ORDER.index(updated.currentStage)
        next_idx = min(idx + 1, len(STAGE_ORDER) - 1)
        updated.currentStage = STAGE_ORDER[next_idx]
        updated.stageTurnCount = 1

    return updated, effective_decision, False


def trim_recent_history(turns: list[TurnRecord], keep_last: int = 4) -> list[TurnRecord]:
    """Context window budgeting: keep only the most recent N turns for real-time latency."""
    if len(turns) <= keep_last:
        return turns
    return turns[-keep_last:]
