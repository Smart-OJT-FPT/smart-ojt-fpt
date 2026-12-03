"""Interviewer Agent (Dialog Agent) grounded on CV, JD, and Skill Gaps."""

from __future__ import annotations

import json
from typing import Literal
from pydantic import BaseModel, Field

from app.clients.llm import GeminiClient
from app.harness_core.guardrails import clean_spoken_text, sanitize_student_transcript
from app.harness_core.prompts import load_prompt
from app.harness_core.schemas import SessionState, TurnDecision, TurnRecord
from app.harness_core.state import trim_recent_history


def _load_interviewer_prompt() -> str:
    return load_prompt("interviewer_v1")


class _LlmBaselineOutput(BaseModel):
    cvSummary: str
    jdSummary: str
    skillGaps: list[str] = Field(default_factory=list)
    greetingQuestion: str


class _LlmInterviewerTurnOutput(BaseModel):
    studentBehavior: Literal["COOPERATIVE", "OFF_TOPIC", "DISRESPECTFUL"] = "COOPERATIVE"
    decision: TurnDecision
    spokenResponse: str
    targetSkill: str = ""


class InterviewerAgent:
    """Conversational interviewer agent controlled by the Supervisor's State Machine."""

    def __init__(self, llm: GeminiClient) -> None:
        self._llm = llm

    def build_baseline_and_greeting(
        self,
        *,
        student_name: str,
        posting_title: str,
        safe_cv: str,
        safe_jd: str,
        locale: str,
        gender: str = "female",
        previous_weaknesses: list[dict],
    ) -> _LlmBaselineOutput:
        """Measure step: summarize CV & JD, detect skill gaps, and craft the opening question."""
        payload = {
            "task": "MEASURE_AND_GREET",
            "locale": locale,
            "interviewerGender": gender,
            "studentName": student_name,
            "postingTitle": posting_title,
            "previousWeaknesses": previous_weaknesses,
            "cvText": safe_cv,
            "jdText": safe_jd,
        }
        system_prompt = (
            _load_interviewer_prompt()
            + "\n\nFor MEASURE_AND_GREET: Summarize the CV (projects & claimed skills) into `cvSummary`, "
            "summarize the JD into `jdSummary`, list top 3-5 missing/weak skills as `skillGaps`, "
            "and write a warm, concise spoken opening + self-introduction question in `greetingQuestion`."
        )
        res = self._llm.generate_structured(
            system_instruction=system_prompt,
            user_prompt=json.dumps(payload, ensure_ascii=False),
            response_schema=_LlmBaselineOutput,
            temperature=0.3,
            prefer_fast_groq=True,
        )
        res.greetingQuestion = clean_spoken_text(res.greetingQuestion)
        return res

    def generate_next_turn(
        self,
        *,
        state: SessionState,
        recent_turns: list[TurnRecord],
        latest_transcript: str,
        word_count: int,
        required_decision: TurnDecision = "NEXT_QUESTION",
    ) -> _LlmInterviewerTurnOutput:
        """Generate the next spoken interview turn based on stage, CV/JD, and recent context."""
        trimmed = trim_recent_history(recent_turns, keep_last=4)
        history_payload = [
            {
                "turnOrder": t.turnOrder,
                "stage": t.stage,
                "aiQuestion": t.aiQuestion,
                "studentAnswer": sanitize_student_transcript(t.studentTranscript),
            }
            for t in trimmed
        ]
        payload = {
            "task": "NEXT_INTERVIEW_TURN",
            "locale": state.locale,
            "interviewerGender": state.gender,
            "difficultyLevel": state.difficultyLevel,
            "requiredDecision": required_decision,
            "currentStage": state.currentStage,
            "warningCount": state.warningCount,
            "awaitingBehaviorAck": state.awaitingBehaviorAck,
            "turnCount": state.turnCount,
            "maxTurns": state.maxTurns,
            "followupCount": state.followupCount,
            "maxFollowupsPerTopic": state.maxFollowupsPerTopic,
            "postingTitle": state.postingTitle,
            "cvSummary": state.cvSummary,
            "jdSummary": state.jdSummary,
            "skillGaps": state.skillGaps,
            "previousWeaknesses": [w.model_dump() for w in state.previousWeaknesses],
            "coveredTopics": state.coveredTopics,
            "recentHistory": history_payload,
            "latestStudentAnswer": sanitize_student_transcript(latest_transcript),
            "latestWordCount": word_count,
        }
        res = self._llm.generate_structured(
            system_instruction=_load_interviewer_prompt(),
            user_prompt=json.dumps(payload, ensure_ascii=False),
            response_schema=_LlmInterviewerTurnOutput,
            temperature=0.35,
            prefer_fast_groq=True,
        )
        res.spokenResponse = clean_spoken_text(res.spokenResponse)
        return res
