"""Internal endpoints for Voice-to-Voice Multi-Agent Mock Interview Harness."""

from __future__ import annotations

import json
from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient
from app.core.config import Settings, get_settings
from app.core.security import verify_internal_key
from app.harness_core.schemas import (
    EvaluateMockInterviewRequest,
    EvaluationReportResponse,
    MockInterviewTurnResponse,
    SessionState,
    StartMockInterviewRequest,
    StartMockInterviewResponse,
    TurnRecord,
)
from app.harness_core.supervisor import MockInterviewSupervisor

router = APIRouter(prefix="/internal/mock-interview", dependencies=[Depends(verify_internal_key)])


def get_mock_interview_supervisor(
    llm: GeminiClient = Depends(get_llm_client),
    settings: Settings = Depends(get_settings),
) -> MockInterviewSupervisor:
    return MockInterviewSupervisor(llm=llm, settings=settings)


@router.post("/start", response_model=StartMockInterviewResponse)
async def start_mock_interview(
    req: StartMockInterviewRequest,
    supervisor: MockInterviewSupervisor = Depends(get_mock_interview_supervisor),
) -> StartMockInterviewResponse:
    return await supervisor.start_session(req)


@router.post("/turn", response_model=MockInterviewTurnResponse)
async def submit_mock_interview_turn(
    audio: UploadFile = File(...),
    stateJson: str = Form(...),
    historyJson: str = Form("[]"),
    supervisor: MockInterviewSupervisor = Depends(get_mock_interview_supervisor),
) -> MockInterviewTurnResponse:
    state = SessionState.model_validate_json(stateJson)
    raw_history = json.loads(historyJson)
    history = [TurnRecord.model_validate(item) for item in raw_history]
    audio_bytes = await audio.read()
    return await supervisor.process_turn(
        audio_bytes=audio_bytes,
        filename=audio.filename or "audio.webm",
        content_type=audio.content_type,
        state=state,
        history=history,
    )


@router.post("/evaluate", response_model=EvaluationReportResponse)
def evaluate_mock_interview(
    req: EvaluateMockInterviewRequest,
    supervisor: MockInterviewSupervisor = Depends(get_mock_interview_supervisor),
) -> EvaluationReportResponse:
    return supervisor.evaluate_session(req)
