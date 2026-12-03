"""Security, PII masking, audio validation, and TTS output guardrails."""

from __future__ import annotations

import re

from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted

ALLOWED_AUDIO_MIME_PREFIXES = (
    "audio/webm",
    "audio/wav",
    "audio/x-wav",
    "audio/wave",
    "audio/mpeg",
    "audio/mp3",
    "audio/mp4",
    "audio/m4a",
    "audio/ogg",
    "application/octet-stream",
)


class AudioValidationError(ValueError):
    """Raised when uploaded audio violates size or format guardrails."""


def validate_audio_upload(
    *,
    content_type: str | None,
    raw_bytes: bytes,
    max_bytes: int,
) -> None:
    """Ensure uploaded audio is non-empty, within size limits, and supported format."""
    if not raw_bytes:
        raise AudioValidationError("Audio file is empty.")
    if len(raw_bytes) > max_bytes:
        raise AudioValidationError(
            f"Audio file exceeds maximum allowed size ({max_bytes // (1024 * 1024)} MB)."
        )
    ct = (content_type or "application/octet-stream").split(";")[0].strip().lower()
    if ct and not any(ct.startswith(prefix) for prefix in ALLOWED_AUDIO_MIME_PREFIXES):
        raise AudioValidationError(f"Unsupported audio MIME type: {ct}")


def sanitize_cv_or_jd(raw_text: str, tag: str) -> str:
    """Mask PII and wrap untrusted text against prompt injection."""
    masked = mask_pii(raw_text.strip())
    return wrap_untrusted(masked, tag)


def sanitize_student_transcript(transcript: str) -> str:
    """Wrap STT transcript with untrusted boundary markers."""
    cleaned = mask_pii(transcript.strip())
    return wrap_untrusted(cleaned, "UNTRUSTED_STUDENT_ANSWER")


def clean_spoken_text(text: str) -> str:
    """Strip markdown, bullet points, and extra whitespace so TTS reads naturally."""
    no_md = re.sub(r"[*_`#>]+", "", text)
    no_bullets = re.sub(r"(?m)^\s*[-•\d+\.]+\s+", "", no_md)
    collapsed = re.sub(r"\s+", " ", no_bullets).strip()
    return collapsed
