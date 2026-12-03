"""Pydantic I/O contracts for the Mock Interview Multi-Agent Harness."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field

InterviewStage = Literal[
    "GREETING_WARMUP",
    "CV_DEEP_DIVE",
    "JD_TECHNICAL",
    "BEHAVIORAL_STAR",
    "CLOSING",
]

TurnDecision = Literal["FOLLOW_UP", "NEXT_QUESTION", "END_INTERVIEW"]


class SkillMasteryItem(BaseModel):
    skillName: str
    masteryLevel: float = Field(ge=0.0, le=10.0)
    lastFeedback: str | None = None


class WordTimestamp(BaseModel):
    word: str
    start: float = Field(ge=0.0)
    end: float = Field(ge=0.0)


class AcousticMetrics(BaseModel):
    durationSeconds: float = Field(ge=0.0)
    wordCount: int = Field(ge=0)
    wpm: float = Field(ge=0.0)
    longPauseCount: int = Field(ge=0)
    pauseRatio: float = Field(ge=0.0, le=1.0)
    fillerWordCount: int = Field(ge=0)
    acousticFluencyScore: float = Field(ge=0.0, le=10.0)


class TurnRecord(BaseModel):
    turnOrder: int = Field(ge=1)
    stage: InterviewStage
    aiQuestion: str
    studentTranscript: str = ""
    acousticMetrics: AcousticMetrics | None = None


InterviewGender = Literal["female", "male"]
InterviewDifficulty = Literal["basic", "standard", "deep"]


class SessionState(BaseModel):
    locale: Literal["vi", "en"] = "vi"
    gender: InterviewGender = "female"
    difficultyLevel: InterviewDifficulty = "basic"
    studentName: str = "Sinh viên"
    postingTitle: str
    currentStage: InterviewStage = "GREETING_WARMUP"
    turnCount: int = Field(default=1, ge=1)
    stageTurnCount: int = Field(default=1, ge=1)
    followupCount: int = Field(default=0, ge=0)
    maxTurns: int = Field(default=5, ge=2, le=15)
    maxFollowupsPerTopic: int = Field(default=0, ge=0, le=3)
    warningCount: int = Field(default=0, ge=0)
    awaitingBehaviorAck: bool = Field(default=False)
    cvSummary: str
    jdSummary: str
    skillGaps: list[str] = Field(default_factory=list)
    previousWeaknesses: list[SkillMasteryItem] = Field(default_factory=list)
    coveredTopics: list[str] = Field(default_factory=list)


class StartMockInterviewRequest(BaseModel):
    studentName: str = Field(min_length=1, max_length=120)
    postingTitle: str = Field(min_length=1, max_length=200)
    cvText: str = Field(min_length=10, max_length=30000)
    jdText: str = Field(min_length=10, max_length=15000)
    locale: Literal["vi", "en"] = "vi"
    gender: InterviewGender = "female"
    difficultyLevel: InterviewDifficulty = "basic"
    previousWeaknesses: list[SkillMasteryItem] = Field(default_factory=list)


class StartMockInterviewResponse(BaseModel):
    state: SessionState
    greetingText: str
    audioBase64: str | None = None
    audioMimeType: str | None = None
    ttsFallback: bool = False


class MockInterviewTurnResponse(BaseModel):
    state: SessionState
    studentTranscript: str
    acousticMetrics: AcousticMetrics
    decision: TurnDecision
    aiText: str
    targetSkill: str = ""
    audioBase64: str | None = None
    audioMimeType: str | None = None
    ttsFallback: bool = False
    isEnded: bool = False


class EvaluateMockInterviewRequest(BaseModel):
    state: SessionState
    turns: list[TurnRecord] = Field(min_length=1)


class SubScores(BaseModel):
    fluency: float = Field(ge=0.0, le=10.0)
    clarity: float = Field(ge=0.0, le=10.0)
    technicalAccuracy: float = Field(ge=0.0, le=10.0)
    cvConsistency: float = Field(ge=0.0, le=10.0)


class AcousticSummary(BaseModel):
    avgWpm: float = Field(ge=0.0)
    totalFillerWords: int = Field(ge=0)
    totalLongPauses: int = Field(ge=0)
    avgAcousticFluency: float = Field(ge=0.0, le=10.0)


class TurnBreakdown(BaseModel):
    turnOrder: int
    stage: InterviewStage
    question: str
    studentAnswer: str
    score: float = Field(ge=0.0, le=10.0)
    feedback: str
    suggestedAnswer: str


class SkillUpdate(BaseModel):
    skillName: str
    newMasteryLevel: float = Field(ge=0.0, le=10.0)
    feedback: str


class EvaluationReportResponse(BaseModel):
    overallScore: float = Field(ge=0.0, le=10.0)
    subScores: SubScores
    acousticSummary: AcousticSummary
    summaryFeedback: str
    turnBreakdowns: list[TurnBreakdown]
    improvementPlan: list[str]
    skillUpdates: list[SkillUpdate]
    modelVersion: str
