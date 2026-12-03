"""Independent Post-Interview Evaluator Agent (Audits full transcript + acoustic fluency)."""

from __future__ import annotations

import json
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.harness_core.guardrails import sanitize_student_transcript
from app.harness_core.prompts import load_prompt
from app.harness_core.schemas import (
    AcousticSummary,
    EvaluationReportResponse,
    SessionState,
    SkillUpdate,
    SubScores,
    TurnBreakdown,
    TurnRecord,
)


def _load_evaluator_prompt() -> str:
    return load_prompt("evaluator_v1")


class _LlmTurnBreakdown(BaseModel):
    turnOrder: int
    score: float = Field(ge=0.0, le=10.0)
    feedback: str
    suggestedAnswer: str


class _LlmEvaluationOutput(BaseModel):
    subScores: SubScores
    summaryFeedback: str
    turnBreakdowns: list[_LlmTurnBreakdown]
    improvementPlan: list[str]
    skillUpdates: list[SkillUpdate] = Field(default_factory=list)


def compute_acoustic_summary(turns: list[TurnRecord]) -> AcousticSummary:
    """Aggregate Tier-1 acoustic metrics across all student turns."""
    metrics_list = [t.acousticMetrics for t in turns if t.acousticMetrics is not None]
    if not metrics_list:
        return AcousticSummary(
            avgWpm=0.0,
            totalFillerWords=0,
            totalLongPauses=0,
            avgAcousticFluency=0.0,
        )
    avg_wpm = round(sum(m.wpm for m in metrics_list) / len(metrics_list), 1)
    total_fillers = sum(m.fillerWordCount for m in metrics_list)
    total_pauses = sum(m.longPauseCount for m in metrics_list)
    avg_fluency = round(sum(m.acousticFluencyScore for m in metrics_list) / len(metrics_list), 1)
    return AcousticSummary(
        avgWpm=avg_wpm,
        totalFillerWords=total_fillers,
        totalLongPauses=total_pauses,
        avgAcousticFluency=avg_fluency,
    )


class EvaluatorAgent:
    """Independent post-interview auditor that reads the entire transcript + CV + JD."""

    def __init__(self, llm: GeminiClient) -> None:
        self._llm = llm

    def evaluate(
        self,
        *,
        state: SessionState,
        turns: list[TurnRecord],
    ) -> EvaluationReportResponse:
        acoustic_summary = compute_acoustic_summary(turns)

        turns_payload = [
            {
                "turnOrder": t.turnOrder,
                "stage": t.stage,
                "aiQuestion": t.aiQuestion,
                "studentAnswer": sanitize_student_transcript(t.studentTranscript),
                "acousticMetrics": t.acousticMetrics.model_dump() if t.acousticMetrics else None,
            }
            for t in turns
        ]

        payload = {
            "locale": state.locale,
            "postingTitle": state.postingTitle,
            "cvSummary": state.cvSummary,
            "jdSummary": state.jdSummary,
            "skillGaps": state.skillGaps,
            "acousticSummary": acoustic_summary.model_dump(),
            "turns": turns_payload,
        }

        llm_out = self._llm.generate_structured(
            system_instruction=_load_evaluator_prompt(),
            user_prompt=json.dumps(payload, ensure_ascii=False),
            response_schema=_LlmEvaluationOutput,
            temperature=0.15,
        )

        # Deterministic weighted overall score: 25% fluency, 25% clarity, 30% technical, 20% CV
        s = llm_out.subScores
        overall = round(
            0.25 * s.fluency
            + 0.25 * s.clarity
            + 0.30 * s.technicalAccuracy
            + 0.20 * s.cvConsistency,
            1,
        )

        turn_by_order = {t.turnOrder: t for t in turns}
        llm_by_order = {b.turnOrder: b for b in llm_out.turnBreakdowns}

        breakdowns: list[TurnBreakdown] = []
        for t in turns:
            b = llm_by_order.get(t.turnOrder)
            breakdowns.append(
                TurnBreakdown(
                    turnOrder=t.turnOrder,
                    stage=t.stage,
                    question=t.aiQuestion,
                    studentAnswer=t.studentTranscript,
                    score=b.score if b else 5.0,
                    feedback=b.feedback if b else "",
                    suggestedAnswer=b.suggestedAnswer if b else "",
                )
            )

        return EvaluationReportResponse(
            overallScore=overall,
            subScores=llm_out.subScores,
            acousticSummary=acoustic_summary,
            summaryFeedback=llm_out.summaryFeedback.strip(),
            turnBreakdowns=breakdowns,
            improvementPlan=llm_out.improvementPlan[:5],
            skillUpdates=llm_out.skillUpdates,
            modelVersion=self._llm.model_name,
        )
