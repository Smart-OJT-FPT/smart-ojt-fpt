"""PII masking pipeline (BR-AI-PII-001).

Masks personal emails, Vietnamese/international phone numbers, ID/CCCD numbers,
labeled full names, and home addresses before any text is sent to an external LLM.
"""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?84|0)(?:[\s.\-]?\d){8,10}(?!\d)"
)
_CCCD_RE = re.compile(r"(?<!\d)\d{12}(?!\d)")
_DOB_RE = re.compile(
    r"(?i)\b(?:ngày\s*sinh|date\s*of\s*birth|dob|sinh\s*ngày)\s*[:\-]?\s*\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4}"
)
_NAME_LABEL_RE = re.compile(
    r"(?im)^((?:họ\s*(?:và\s*)?tên|full\s*name|name)\s*[:\-]\s*)(.+)$"
)
_ADDRESS_LABEL_RE = re.compile(
    r"(?im)^((?:địa\s*chỉ|address|nơi\s*ở|chỗ\s*ở\s*hiện\s*tại)\s*[:\-]\s*)(.+)$"
)
_RELATIVE_PHONE_RE = re.compile(
    r"(?im)^((?:sđt\s*người\s*thân|emergency\s*contact|người\s*liên\s*hệ)\s*[:\-]\s*)(.+)$"
)


def mask_pii(text: str) -> str:
    """Redact PII tokens from CV or user text while preserving character structure."""
    if not text:
        return text

    masked = _EMAIL_RE.sub("[EMAIL]", text)
    masked = _PHONE_RE.sub("[PHONE]", masked)
    masked = _CCCD_RE.sub("[ID_NUMBER]", masked)
    masked = _DOB_RE.sub("[DOB]", masked)
    masked = _NAME_LABEL_RE.sub(r"\1[NAME]", masked)
    masked = _ADDRESS_LABEL_RE.sub(r"\1[ADDRESS]", masked)
    masked = _RELATIVE_PHONE_RE.sub(r"\1[EMERGENCY_CONTACT]", masked)
    return masked
