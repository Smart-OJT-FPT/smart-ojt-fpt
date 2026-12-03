"""Tier-1 Acoustic & Temporal Fluency Analyzer from STT word timestamps."""

from __future__ import annotations

import re

from app.harness_core.schemas import AcousticMetrics, WordTimestamp

LONG_PAUSE_THRESHOLD_SEC = 1.5

FILLER_PATTERNS = (
    r"\bờ+\b",
    r"\bà+\b",
    r"\bừm+\b",
    r"\bthì là\b",
    r"\bkiểu như\b",
    r"\bum+\b",
    r"\buh+\b",
    r"\berm+\b",
    r"\byou know\b",
)
_FILLER_REGEX = re.compile("|".join(FILLER_PATTERNS), flags=re.IGNORECASE)


def count_filler_words(transcript: str) -> int:
    """Count Vietnamese and English hesitation/filler tokens in transcript."""
    if not transcript.strip():
        return 0
    return len(_FILLER_REGEX.findall(transcript))


def analyze_acoustic_fluency(
    *,
    transcript: str,
    words: list[WordTimestamp],
    duration_seconds: float,
) -> AcousticMetrics:
    """Compute objective speech fluency metrics (WPM, pauses, fillers) and score 0..10."""
    tokens = [w for w in transcript.strip().split() if w]
    word_count = len(words) if words else len(tokens)

    effective_duration = duration_seconds
    if effective_duration <= 0.0 and len(words) >= 2:
        effective_duration = max(0.0, words[-1].end - words[0].start)

    if word_count == 0 or effective_duration <= 0.2:
        return AcousticMetrics(
            durationSeconds=round(max(0.0, effective_duration), 2),
            wordCount=word_count,
            wpm=0.0,
            longPauseCount=0,
            pauseRatio=0.0,
            fillerWordCount=count_filler_words(transcript),
            acousticFluencyScore=2.0 if word_count > 0 else 0.0,
        )

    wpm = (word_count / effective_duration) * 60.0

    long_pause_count = 0
    total_pause_time = 0.0
    if len(words) >= 2:
        for prev, curr in zip(words, words[1:]):
            gap = max(0.0, curr.start - prev.end)
            if gap > 0.25:
                total_pause_time += gap
            if gap >= LONG_PAUSE_THRESHOLD_SEC:
                long_pause_count += 1

    pause_ratio = min(1.0, total_pause_time / effective_duration)
    filler_count = count_filler_words(transcript)

    # Score calculation (start at 9.5, penalize extremes)
    score = 9.5
    if wpm < 95.0:
        score -= min(2.5, (95.0 - wpm) * 0.05)
    elif wpm > 185.0:
        score -= min(2.0, (wpm - 185.0) * 0.04)

    score -= min(3.0, long_pause_count * 0.8)
    if pause_ratio > 0.25:
        score -= min(2.0, (pause_ratio - 0.25) * 6.0)

    filler_rate = filler_count / max(1, word_count)
    if filler_rate > 0.04:
        score -= min(2.5, (filler_rate - 0.04) * 30.0)

    final_score = round(max(1.0, min(10.0, score)), 1)

    return AcousticMetrics(
        durationSeconds=round(effective_duration, 2),
        wordCount=word_count,
        wpm=round(wpm, 1),
        longPauseCount=long_pause_count,
        pauseRatio=round(pause_ratio, 3),
        fillerWordCount=filler_count,
        acousticFluencyScore=final_score,
    )
