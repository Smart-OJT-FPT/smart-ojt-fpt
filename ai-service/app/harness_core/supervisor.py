"""Supervisor Agent orchestrating Voice STT/TTS, State Machine, Interviewer, and Evaluator."""

from __future__ import annotations

from app.clients.llm import GeminiClient
from app.core.config import Settings
from app.harness_core.evaluator_agent import EvaluatorAgent
from app.harness_core.fluency_scorer import analyze_acoustic_fluency
from app.harness_core.guardrails import (
    sanitize_cv_or_jd,
    validate_audio_upload,
)
from app.harness_core.interviewer_agent import InterviewerAgent
from app.harness_core.schemas import (
    EvaluateMockInterviewRequest,
    EvaluationReportResponse,
    MockInterviewTurnResponse,
    SessionState,
    StartMockInterviewRequest,
    StartMockInterviewResponse,
    TurnRecord,
)
from app.harness_core.state import advance_state
from app.harness_core.stt_client import SttClient
from app.harness_core.tts_client import TtsClient


class MockInterviewSupervisor:
    """Central Supervisor coordinating the Multi-Agent Voice Interview Harness."""

    def __init__(
        self,
        *,
        llm: GeminiClient,
        settings: Settings,
        stt: SttClient | None = None,
        tts: TtsClient | None = None,
    ) -> None:
        self._settings = settings
        self._stt = stt or SttClient(settings)
        self._tts = tts or TtsClient(settings)
        self._interviewer = InterviewerAgent(llm)
        self._evaluator = EvaluatorAgent(llm)

    async def start_session(self, req: StartMockInterviewRequest) -> StartMockInterviewResponse:
        """Measure CV/JD baseline, initialize State Machine, and synthesize greeting audio."""
        safe_cv = sanitize_cv_or_jd(req.cvText, "UNTRUSTED_CV_TEXT")
        safe_jd = sanitize_cv_or_jd(req.jdText, "UNTRUSTED_JD_TEXT")

        budget_map = {
            "basic": (5, 0),
            "standard": (8, 1),
            "deep": (11, 2),
        }
        max_turns, max_followups = budget_map.get(
            req.difficultyLevel,
            (self._settings.mock_interview_max_turns, self._settings.mock_interview_max_followups),
        )

        baseline = self._interviewer.build_baseline_and_greeting(
            student_name=req.studentName.strip(),
            posting_title=req.postingTitle.strip(),
            safe_cv=safe_cv,
            safe_jd=safe_jd,
            locale=req.locale,
            gender=req.gender,
            previous_weaknesses=[w.model_dump() for w in req.previousWeaknesses],
        )

        state = SessionState(
            locale=req.locale,
            gender=req.gender,
            difficultyLevel=req.difficultyLevel,
            studentName=req.studentName.strip(),
            postingTitle=req.postingTitle.strip(),
            currentStage="GREETING_WARMUP",
            turnCount=1,
            stageTurnCount=1,
            followupCount=0,
            maxTurns=max_turns,
            maxFollowupsPerTopic=max_followups,
            cvSummary=baseline.cvSummary,
            jdSummary=baseline.jdSummary,
            skillGaps=baseline.skillGaps,
            previousWeaknesses=req.previousWeaknesses,
        )

        audio_b64, audio_mime, tts_fallback = await self._tts.synthesize(
            text=baseline.greetingQuestion,
            locale=req.locale,
            gender=req.gender,
        )

        return StartMockInterviewResponse(
            state=state,
            greetingText=baseline.greetingQuestion,
            audioBase64=audio_b64,
            audioMimeType=audio_mime,
            ttsFallback=tts_fallback,
        )

    async def process_turn(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        content_type: str | None,
        state: SessionState,
        history: list[TurnRecord],
    ) -> MockInterviewTurnResponse:
        """Execute 1 voice turn: Validate -> STT -> Fluency -> Interviewer -> State -> TTS."""
        validate_audio_upload(
            content_type=content_type,
            raw_bytes=audio_bytes,
            max_bytes=self._settings.max_audio_size_bytes,
        )

        last_q = history[-1].aiQuestion if history else ""
        stt_prompt = (
            f"Phỏng vấn vị trí {state.postingTitle}. "
            f"Từ khóa: {', '.join(state.skillGaps[:6])}. "
            f"React, ReactJS, useState, useEffect, TypeScript, JavaScript, .NET Core, Docker, CI/CD, GitHub. "
            f"Câu hỏi vừa hỏi: {last_q[:160]}"
        )

        transcript, words, duration_sec = await self._stt.transcribe(
            audio_bytes=audio_bytes,
            filename=filename,
            content_type=content_type or "audio/webm",
            locale=state.locale,
            domain_prompt=stt_prompt,
        )

        acoustic = analyze_acoustic_fluency(
            transcript=transcript,
            words=words,
            duration_seconds=duration_sec,
        )

        # Compute candidate next state for cooperative flow, then let InterviewerAgent evaluate studentBehavior + context
        should_followup = (
            state.maxFollowupsPerTopic > 0
            and state.currentStage in ("CV_DEEP_DIVE", "JD_TECHNICAL", "BEHAVIORAL_STAR")
            and state.followupCount < state.maxFollowupsPerTopic
            and not state.awaitingBehaviorAck
        )
        requested_decision = "FOLLOW_UP" if should_followup else "NEXT_QUESTION"
        candidate_state, effective_decision, is_ended = advance_state(
            state,
            requested_decision,
        )

        llm_turn = self._interviewer.generate_next_turn(
            state=candidate_state,
            recent_turns=history,
            latest_transcript=transcript,
            word_count=acoustic.wordCount,
            required_decision=effective_decision,
        )

        if llm_turn.studentBehavior == "DISRESPECTFUL":
            next_state = state.model_copy(deep=True)
            next_state.warningCount += 1
            next_state.awaitingBehaviorAck = True
            if next_state.warningCount >= 2:
                next_state.currentStage = "CLOSING"
                effective_decision = "END_INTERVIEW"
                is_ended = True
            else:
                effective_decision = "FOLLOW_UP"
                is_ended = False
        elif llm_turn.studentBehavior == "OFF_TOPIC":
            next_state = state.model_copy(deep=True)
            next_state.awaitingBehaviorAck = True
            effective_decision = "FOLLOW_UP"
            is_ended = False
        else:
            next_state = candidate_state
            next_state.awaitingBehaviorAck = False
            if llm_turn.targetSkill and llm_turn.targetSkill not in next_state.coveredTopics:
                next_state.coveredTopics.append(llm_turn.targetSkill)

        audio_b64, audio_mime, tts_fallback = await self._tts.synthesize(
            text=llm_turn.spokenResponse,
            locale=next_state.locale,
            gender=next_state.gender,
        )

        return MockInterviewTurnResponse(
            state=next_state,
            studentTranscript=transcript,
            acousticMetrics=acoustic,
            decision=effective_decision,
            aiText=llm_turn.spokenResponse,
            targetSkill=llm_turn.targetSkill,
            audioBase64=audio_b64,
            audioMimeType=audio_mime,
            ttsFallback=tts_fallback,
            isEnded=is_ended,
        )

    def evaluate_session(self, req: EvaluateMockInterviewRequest) -> EvaluationReportResponse:
        """Handover full interview transcript + acoustic metrics to independent Evaluator Agent."""
        return self._evaluator.evaluate(state=req.state, turns=req.turns)
