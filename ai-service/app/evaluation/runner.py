"""Offline golden-set evaluation runner (NFR VER-3 / T-054).

Usage:
    python -m app.evaluation.runner
"""

from __future__ import annotations

import json
from pathlib import Path

from app.pipelines.pii_masking import mask_pii
from app.pipelines.sanitizer import wrap_untrusted

_GOLDEN_PATH = Path(__file__).resolve().parent / "golden_set.json"


def run_evaluation() -> tuple[int, int]:
    """Run offline evaluation checks and return (passed, total)."""
    data = json.loads(_GOLDEN_PATH.read_text(encoding="utf-8"))
    passed = 0
    total = 0

    for case in data.get("pii_cases", []):
        total += 1
        out = mask_pii(case["input"])
        ok = all(s not in out for s in case["forbidden_substrings"]) and all(
            s in out for s in case["required_substrings"]
        )
        if ok:
            passed += 1

    for case in data.get("injection_cases", []):
        total += 1
        out = wrap_untrusted(case["input"], "UNTRUSTED_CV_TEXT")
        inner = out.removeprefix("<UNTRUSTED_CV_TEXT>\n").removesuffix("\n</UNTRUSTED_CV_TEXT>")
        ok = all(s not in inner for s in case["forbidden_substrings"])
        if ok:
            passed += 1

    return passed, total


if __name__ == "__main__":
    p, t = run_evaluation()
    print(f"Evaluation: {p}/{t} passed")
    if p != t:
        raise SystemExit(1)
