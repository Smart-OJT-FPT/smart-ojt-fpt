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

        baseline = self._interviewer.build_baseline_and_greeting(
            student_name=req.studentName.strip(),
            posting_title=req.postingTitle.strip(),
            safe_cv=safe_cv,
            safe_jd=safe_jd,
            locale=req.locale,
            previous_weaknesses=[w.model_dump() for w in req.previousWeaknesses],
        )

        state = SessionState(
            locale=req.locale,
            studentName=req.studentName.strip(),
            postingTitle=req.postingTitle.strip(),
            currentStage="GREETING_WARMUP",
            turnCount=1,
            stageTurnCount=1,
            followupCount=0,
            maxTurns=self._settings.mock_interview_max_turns,
            maxFollowupsPerTopic=self._settings.mock_interview_max_followups,
            cvSummary=baseline.cvSummary,
            jdSummary=baseline.jdSummary,
            skillGaps=baseline.skillGaps,
            previousWeaknesses=req.previousWeaknesses,
        )

        audio_b64, audio_mime, tts_fallback = await self._tts.synthesize(
            text=baseline.greetingQuestion,
            locale=req.locale,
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

        transcript, words, duration_sec = await self._stt.transcribe(
            audio_bytes=audio_bytes,
            filename=filename,
            content_type=content_type or "audio/webm",
            locale=state.locale,
        )

        acoustic = analyze_acoustic_fluency(
            transcript=transcript,
            words=words,
            duration_seconds=duration_sec,
        )

        # Advance stage BEFORE asking the next question so InterviewerAgent asks for the NEW stage
        next_state, effective_decision, is_ended = advance_state(
            state,
            "NEXT_QUESTION",
        )

        llm_turn = self._interviewer.generate_next_turn(
            state=next_state,
            recent_turns=history,
            latest_transcript=transcript,
            word_count=acoustic.wordCount,
        )

        if llm_turn.targetSkill and llm_turn.targetSkill not in next_state.coveredTopics:
            next_state.coveredTopics.append(llm_turn.targetSkill)

        audio_b64, audio_mime, tts_fallback = await self._tts.synthesize(
            text=llm_turn.spokenResponse,
            locale=state.locale,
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
