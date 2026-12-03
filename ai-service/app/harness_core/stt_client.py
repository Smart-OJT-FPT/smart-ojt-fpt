"""Speech-to-Text (STT) client supporting Groq and OpenAI Whisper with word timestamps."""

from __future__ import annotations

import asyncio
import logging
import httpx

from app.core.config import Settings
from app.harness_core.schemas import WordTimestamp

logger = logging.getLogger(__name__)


class SttClientError(Exception):
    """Raised when the upstream STT service fails or is misconfigured."""


class SttClient:
    """Async Whisper STT client returning transcript + word-level timestamps."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def is_configured(self) -> bool:
        return bool(self._settings.stt_api_key.strip())

    async def transcribe(
        self,
        *,
        audio_bytes: bytes,
        filename: str = "audio.webm",
        content_type: str = "audio/webm",
        locale: str = "vi",
        domain_prompt: str = "",
    ) -> tuple[str, list[WordTimestamp], float]:
        """Transcribe audio bytes and return (text, words, duration_seconds)."""
        if not self.is_configured:
            raise SttClientError("STT_API_KEY is not configured.")

        provider = self._settings.stt_provider.lower().strip()
        if provider == "openai":
            url = "https://api.openai.com/v1/audio/transcriptions"
            model = self._settings.stt_model or "whisper-1"
        else:
            url = "https://api.groq.com/openai/v1/audio/transcriptions"
            model = self._settings.stt_model or "whisper-large-v3-turbo"

        headers = {"Authorization": f"Bearer {self._settings.stt_api_key}"}
        files = {"file": (filename, audio_bytes, content_type)}
        default_prompt = (
            "Phỏng vấn thực tập sinh CNTT. "
            "Thuật ngữ: React, ReactJS, useState, useEffect, useRef, useCallback, useMemo, "
            "TypeScript, JavaScript, Next.js, Tailwind CSS, Frontend, Backend, "
            "C#, .NET Core, Entity Framework Core, SQL Server, Node.js, "
            "RESTful API, JWT, Docker, CI/CD, Git, GitHub, AI, SmartOJT."
        )
        data: dict[str, str] = {
            "model": model,
            "language": "vi" if locale == "vi" else "en",
            "prompt": (domain_prompt or default_prompt)[:400],
            "response_format": "verbose_json",
            "timestamp_granularities[]": "word",
        }

        def _post_sync() -> httpx.Response:
            with httpx.Client(timeout=20.0) as client:
                return client.post(url, headers=headers, files=files, data=data)

        try:
            resp = await asyncio.to_thread(_post_sync)
            if resp.status_code >= 400:
                logger.warning("STT %s failed with status %s", provider, resp.status_code)
                raise SttClientError(f"STT provider returned {resp.status_code}")

            payload = resp.json()
            text = (payload.get("text") or "").strip()
            duration = float(payload.get("duration") or 0.0)
            raw_words = payload.get("words") or []
            words = [
                WordTimestamp(
                    word=str(w.get("word", "")).strip(),
                    start=float(w.get("start", 0.0)),
                    end=float(w.get("end", 0.0)),
                )
                for w in raw_words
                if str(w.get("word", "")).strip()
            ]
            return text, words, duration
        except SttClientError:
            raise
        except Exception as exc:
            logger.warning("STT transcription error: %s", type(exc).__name__)
            raise SttClientError(f"STT request failed: {exc}") from exc
