"""Schemas for Natural Language Reschedule (SV-AI2 / FN-AI-03)."""

from pydantic import BaseModel, Field


class CandidateSlot(BaseModel):
    startsAt: str = Field(..., min_length=1)
    endsAt: str = Field(..., min_length=1)


class NlRescheduleRequest(BaseModel):
    availabilityText: str = Field(..., min_length=1, max_length=500)
    candidateSlots: list[CandidateSlot] = Field(default_factory=list)
    timezone: str = Field(default="Asia/Ho_Chi_Minh")
    topK: int = Field(default=3, ge=1, le=10)
    promptVersion: str = Field(default="nl-reschedule-v1", min_length=1)


class SuggestedSlot(BaseModel):
    itemOrder: int = Field(..., ge=1)
    startsAt: str
    endsAt: str
    reason: str


class NlRescheduleResponse(BaseModel):
    suggestions: list[SuggestedSlot] = Field(default_factory=list)
    summary: str
    modelVersion: str
    promptVersion: str
