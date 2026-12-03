"""Unit and endpoint tests for the Voice-to-Voice Multi-Agent Harness Core."""

from __future__ import annotations

import json
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.harness_core.evaluator_agent import _LlmEvaluationOutput, _LlmTurnBreakdown
from app.harness_core.fluency_scorer import analyze_acoustic_fluency, count_filler_words
from app.harness_core.guardrails import (
    AudioValidationError,
    clean_spoken_text,
    validate_audio_upload,
)
from app.harness_core.interviewer_agent import _LlmBaselineOutput, _LlmInterviewerTurnOutput
from app.harness_core.schemas import (
    SessionState,
    SkillUpdate,
    SubScores,
    WordTimestamp,
)
from app.harness_core.state import advance_state, trim_recent_history
from app.harness_core.supervisor import MockInterviewSupervisor
from app.main import app


def test_fluency_scorer_penalizes_long_pauses_and_fillers() -> None:
    fluent_words = [
        WordTimestamp(word=f"w{i}", start=i * 0.4, end=i * 0.4 + 0.35)
        for i in range(25)
    ]
    fluent = analyze_acoustic_fluency(
        transcript=" ".join(w.word for w in fluent_words),
        words=fluent_words,
        duration_seconds=10.5,
    )
    assert fluent.longPauseCount == 0
    assert fluent.fillerWordCount == 0
    assert fluent.acousticFluencyScore >= 8.5

    hesitant_words = [
        WordTimestamp(word="ừm", start=0.0, end=0.3),
        WordTimestamp(word="em", start=2.2, end=2.5),  # 1.9s pause
        WordTimestamp(word="ờ", start=4.3, end=4.6),   # 1.8s pause
        WordTimestamp(word="làm", start=4.7, end=5.0),
        WordTimestamp(word="API", start=5.1, end=5.4),
    ]
    hesitant = analyze_acoustic_fluency(
        transcript="ừm em ờ làm API",
        words=hesitant_words,
        duration_seconds=6.0,
    )
    assert hesitant.longPauseCount == 2
    assert hesitant.fillerWordCount == 2
    assert hesitant.acousticFluencyScore < fluent.acousticFluencyScore


def test_count_filler_words_vietnamese_and_english() -> None:
    assert count_filler_words("Ờ thì là em dùng um React kiểu như vậy uh") == 5


def test_state_machine_enforces_followup_and_max_turn_budgets() -> None:
    state = SessionState(
        postingTitle="Backend Intern",
        cvSummary="CV",
        jdSummary="JD",
        currentStage="GREETING_WARMUP",
        turnCount=1,
        stageTurnCount=1,
        followupCount=0,
        maxTurns=4,
        maxFollowupsPerTopic=1,
    )
    # Greeting -> CV_DEEP_DIVE
    s1, d1, ended1 = advance_state(state, "NEXT_QUESTION", "Intro")
    assert not ended1
    assert d1 == "NEXT_QUESTION"
    assert s1.currentStage == "CV_DEEP_DIVE"
    assert s1.turnCount == 2

    # First follow-up allowed
    s2, d2, ended2 = advance_state(s1, "FOLLOW_UP", "JWT")
    assert not ended2
    assert d2 == "FOLLOW_UP"
    assert s2.followupCount == 1
    assert s2.turnCount == 3

    # Second consecutive follow-up blocked by budget -> NEXT_QUESTION
    s3, d3, ended3 = advance_state(s2, "FOLLOW_UP", "JWT")
    assert not ended3
    assert d3 == "NEXT_QUESTION"
    assert s3.turnCount == 4

    # Max turns reached -> forced END_INTERVIEW
    s4, d4, ended4 = advance_state(s3, "NEXT_QUESTION", "SQL")
    assert ended4 is True
    assert d4 == "END_INTERVIEW"


def test_guardrails_audio_and_clean_spoken_text() -> None:
    with pytest.raises(AudioValidationError):
        validate_audio_upload(content_type="audio/webm", raw_bytes=b"", max_bytes=1024)
    with pytest.raises(AudioValidationError):
        validate_audio_upload(content_type="text/plain", raw_bytes=b"123", max_bytes=1024)
    with pytest.raises(AudioValidationError):
        validate_audio_upload(content_type="audio/webm", raw_bytes=b"x" * 2000, max_bytes=1024)

    cleaned = clean_spoken_text("**Tuyệt vời!**\n- Bạn hãy giải thích *JWT* nhé.")
    assert "*" not in cleaned
    assert "- " not in cleaned
    assert "JWT" in cleaned


class _FakeGemini:
    model_name = "gemini-test"
    is_configured = True

    def generate_structured(self, *, system_instruction, user_prompt, response_schema, temperature=0.2, **kwargs):
        if response_schema is _LlmBaselineOutput:
            return _LlmBaselineOutput(
                cvSummary="Sinh viên làm dự án Node.js & PostgreSQL.",
                jdSummary="Cần Backend Intern biết REST API, JWT, SQL.",
                skillGaps=["Redis", "Docker"],
                greetingQuestion="Chào Tâm! Em hãy giới thiệu ngắn gọn về bản thân và dự án backend tâm đắc nhất nhé.",
            )
        if response_schema is _LlmInterviewerTurnOutput:
            return _LlmInterviewerTurnOutput(
                decision="NEXT_QUESTION",
                spokenResponse="Cảm ơn em. Trong dự án đó em đã xử lý xác thực JWT như thế nào?",
                targetSkill="JWT",
            )
        if response_schema is _LlmEvaluationOutput:
            return _LlmEvaluationOutput(
                subScores=SubScores(fluency=8.0, clarity=8.5, technicalAccuracy=8.0, cvConsistency=9.0),
                summaryFeedback="Trả lời mạch lạc, bám sát dự án trong CV.",
                turnBreakdowns=[
                    _LlmTurnBreakdown(
                        turnOrder=1,
                        score=8.5,
                        feedback="Giới thiệu gọn gàng, đúng trọng tâm.",
                        suggestedAnswer="Nêu thêm số liệu cụ thể về độ trễ API đã tối ưu.",
                    )
                ],
                improvementPlan=["Ôn thêm Redis caching", "Luyện trả lời theo mô hình STAR"],
                skillUpdates=[SkillUpdate(skillName="JWT", newMasteryLevel=8.0, feedback="Hiểu rõ luồng refresh token")],
            )
        raise AssertionError(f"Unexpected schema {response_schema}")


class _FakeStt:
    async def transcribe(self, **kwargs):
        words = [
            WordTimestamp(word="Em", start=0.0, end=0.2),
            WordTimestamp(word="làm", start=0.3, end=0.5),
            WordTimestamp(word="backend", start=0.6, end=0.9),
            WordTimestamp(word="JWT", start=1.0, end=1.3),
        ]
        return "Em làm backend JWT", words, 2.0


class _FailingTts:
    async def synthesize(self, **kwargs):
        # Simulate graceful fallback when TTS fails
        return None, None, True


def test_mock_interview_endpoints_end_to_end() -> None:
    from app.api.mock_interview import get_mock_interview_supervisor

    settings = Settings(internal_api_key="test-key", gemini_api_key="fake")
    fake_supervisor = MockInterviewSupervisor(
        llm=_FakeGemini(),  # type: ignore[arg-type]
        settings=settings,
        stt=_FakeStt(),     # type: ignore[arg-type]
        tts=_FailingTts(),  # type: ignore[arg-type]
    )
    app.dependency_overrides[get_mock_interview_supervisor] = lambda: fake_supervisor

    try:
        from app.core.config import get_settings
        client = TestClient(app)
        headers = {"X-Internal-Key": get_settings().internal_api_key}

        # 1. Start
        start_resp = client.post(
            "/internal/mock-interview/start",
            headers=headers,
            json={
                "studentName": "Nguyễn Văn Minh Tâm",
                "postingTitle": "Backend Developer Intern",
                "cvText": "Kinh nghiệm làm đồ án SmartOJT với Node.js, PostgreSQL, REST API.",
                "jdText": "Tuyển Backend Intern: biết REST API, JWT, SQL, Redis, Docker.",
                "locale": "vi",
                "previousWeaknesses": [],
            },
        )
        assert start_resp.status_code == 200, start_resp.text
        start_data = start_resp.json()
        assert start_data["ttsFallback"] is True
        assert start_data["state"]["skillGaps"] == ["Redis", "Docker"]

        # 2. Turn (multipart audio upload)
        turn_resp = client.post(
            "/internal/mock-interview/turn",
            headers=headers,
            data={
                "stateJson": json.dumps(start_data["state"]),
                "historyJson": "[]",
            },
            files={"audio": ("answer.webm", b"fake-webm-bytes", "audio/webm")},
        )
        assert turn_resp.status_code == 200, turn_resp.text
        turn_data = turn_resp.json()
        assert turn_data["studentTranscript"] == "Em làm backend JWT"
        assert turn_data["acousticMetrics"]["wpm"] == 120.0
        assert turn_data["state"]["currentStage"] == "CV_DEEP_DIVE"

        # 3. Evaluate (independent Evaluator Agent)
        eval_resp = client.post(
            "/internal/mock-interview/evaluate",
            headers=headers,
            json={
                "state": turn_data["state"],
                "turns": [
                    {
                        "turnOrder": 1,
                        "stage": "GREETING_WARMUP",
                        "aiQuestion": start_data["greetingText"],
                        "studentTranscript": turn_data["studentTranscript"],
                        "acousticMetrics": turn_data["acousticMetrics"],
                    }
                ],
            },
        )
        assert eval_resp.status_code == 200, eval_resp.text
        eval_data = eval_resp.json()
        # 0.25*8.0 + 0.25*8.5 + 0.30*8.0 + 0.20*9.0 = 8.325 -> 8.3
        assert eval_data["overallScore"] == 8.3
        assert eval_data["acousticSummary"]["avgWpm"] == 120.0
        assert len(eval_data["skillUpdates"]) == 1
    finally:
        app.dependency_overrides.clear()
