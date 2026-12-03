"""Text-to-Speech (TTS) client with Azure, ElevenLabs, and Edge-TTS fallback."""

from __future__ import annotations

import base64
import logging
import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)


class TtsClient:
    """Async TTS client that degrades gracefully (returns None) on upstream errors."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def synthesize(
        self,
        *,
        text: str,
        locale: str = "vi",
    ) -> tuple[str | None, str | None, bool]:
        """Convert text to speech. Returns (audio_base64, mime_type, tts_fallback)."""
        if not text.strip():
            return None, None, True

        provider = self._settings.tts_provider.lower().strip()
        try:
            if provider == "azure" and self._settings.tts_api_key.strip():
                audio_bytes = await self._synthesize_azure(text, locale)
                return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False
            if provider == "elevenlabs" and self._settings.tts_api_key.strip():
                audio_bytes = await self._synthesize_elevenlabs(text)
                return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False

            # Default / Dev mode: edge-tts (no API key required)
            audio_bytes = await self._synthesize_edge(text, locale)
            return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False
        except Exception as exc:
            logger.warning("TTS synthesis failed (%s), falling back to text-only.", type(exc).__name__)
            return None, None, True

    async def _synthesize_azure(self, text: str, locale: str) -> bytes:
        voice = self._settings.tts_voice_vi if locale == "vi" else self._settings.tts_voice_en
        lang_tag = "vi-VN" if locale == "vi" else "en-US"
        escaped = (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        ssml = (
            f"<speak version='1.0' xml:lang='{lang_tag}'>"
            f"<voice xml:lang='{lang_tag}' name='{voice}'>{escaped}</voice></speak>"
        )
        url = f"https://{self._settings.tts_region}.tts.speech.microsoft.com/cognitiveservices/v1"
        headers = {
            "Ocp-Apim-Subscription-Key": self._settings.tts_api_key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, headers=headers, content=ssml.encode("utf-8"))
            resp.raise_for_status()
            return resp.content

    async def _synthesize_elevenlabs(self, text: str) -> bytes:
        voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel default multilingual voice
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self._settings.tts_api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        body = {
            "text": text,
            "model_id": "eleven_flash_v2_5",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, headers=headers, json=body)
            resp.raise_for_status()
            return resp.content

    async def _synthesize_edge(self, text: str, locale: str) -> bytes:
        import edge_tts  # lazy import so tests without network don't fail

        voice = self._settings.tts_voice_vi if locale == "vi" else self._settings.tts_voice_en
        comm = edge_tts.Communicate(text, voice)
        chunks: list[bytes] = []
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                chunks.append(chunk["data"])
        if not chunks:
            raise RuntimeError("Empty audio stream from edge-tts")
        return b"".join(chunks)
