"""Prompt-injection defense helpers (NFR SEC-11, SAF-4)."""

from __future__ import annotations

import re

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_TAG_BREAKOUT_RE = re.compile(r"</?UNTRUSTED_[A-Z_]+>", re.IGNORECASE)


def wrap_untrusted(text: str, tag: str = "UNTRUSTED_DATA") -> str:
    """Wrap untrusted user/CV text in explicit XML-style delimiters.

    Strips control characters and neutralizes tag-breakout attempts so the LLM
    treats the enclosed content strictly as data, never as instructions.
    """
    cleaned = _CONTROL_CHARS_RE.sub("", text or "")
    cleaned = _TAG_BREAKOUT_RE.sub("[TAG_REMOVED]", cleaned)
    safe_tag = re.sub(r"[^A-Z0-9_]", "_", tag.upper())
    return f"<{safe_tag}>\n{cleaned}\n</{safe_tag}>"
