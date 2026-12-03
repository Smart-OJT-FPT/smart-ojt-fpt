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

    def _pick_voice(self, locale: str, gender: str) -> str:
        if locale == "vi":
            return "vi-VN-NamMinhNeural" if gender == "male" else self._settings.tts_voice_vi
        return "en-US-AndrewMultilingualNeural" if gender == "male" else self._settings.tts_voice_en

    async def synthesize(
        self,
        *,
        text: str,
        locale: str = "vi",
        gender: str = "female",
    ) -> tuple[str | None, str | None, bool]:
        """Convert text to speech. Returns (audio_base64, mime_type, tts_fallback)."""
        if not text.strip():
            return None, None, True

        provider = self._settings.tts_provider.lower().strip()
        try:
            if provider == "azure" and self._settings.tts_api_key.strip():
                audio_bytes = await self._synthesize_azure(text, locale, gender)
                return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False
            if provider == "elevenlabs" and self._settings.tts_api_key.strip():
                audio_bytes = await self._synthesize_elevenlabs(text)
                return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False

            # Default / Dev mode: edge-tts with retry so voice stays 100% consistent across turns
            import asyncio
            last_exc: Exception | None = None
            for attempt_timeout in (7.0, 12.0):
                try:
                    audio_bytes = await asyncio.wait_for(
                        self._synthesize_edge(text, locale, gender),
                        timeout=attempt_timeout,
                    )
                    return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False
                except Exception as edge_exc:
                    last_exc = edge_exc
                    logger.info(
                        "edge-tts attempt (timeout=%.1fs) failed (%s), retrying...",
                        attempt_timeout,
                        type(edge_exc).__name__,
                    )
            logger.warning("edge-tts failed after retry (%s), using Google TTS fallback.", type(last_exc).__name__)
            audio_bytes = await self._synthesize_google_tts(text, locale, gender)
            return base64.b64encode(audio_bytes).decode("ascii"), "audio/mpeg", False
        except Exception as exc:
            logger.warning("TTS synthesis failed (%s), falling back to text-only.", type(exc).__name__)
            return None, None, True

    async def _synthesize_azure(self, text: str, locale: str, gender: str = "female") -> bytes:
        voice = self._pick_voice(locale, gender)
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

    async def _synthesize_edge(self, text: str, locale: str, gender: str = "female") -> bytes:
        import edge_tts  # lazy import so tests without network don't fail

        voice = self._pick_voice(locale, gender)
        comm = edge_tts.Communicate(text, voice, rate="+8%")
        chunks: list[bytes] = []
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                chunks.append(chunk["data"])
        if not chunks:
            raise RuntimeError("Empty audio stream from edge-tts")
        return b"".join(chunks)

    async def _synthesize_google_tts(self, text: str, locale: str, gender: str = "female") -> bytes:
        import asyncio
        import re
        import shutil
        import subprocess
        import urllib.parse

        tl = "vi" if locale == "vi" else "en"
        # Split text into <=180 char chunks along sentence/comma boundaries
        parts = [p.strip() for p in re.split(r"(?<=[.!?,;])\s+", text.strip()) if p.strip()]
        chunks_txt: list[str] = []
        buf = ""
        for p in parts:
            if len(buf) + len(p) + 1 <= 180:
                buf = f"{buf} {p}".strip()
            else:
                if buf:
                    chunks_txt.append(buf)
                buf = p[:180]
        if buf:
            chunks_txt.append(buf)

        def _fetch_all() -> bytes:
            out: list[bytes] = []
            with httpx.Client(timeout=6.0) as client:
                for chunk in chunks_txt:
                    q = urllib.parse.quote(chunk)
                    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl={tl}&client=tw-ob"
                    r = client.get(url, headers={"User-Agent": "Mozilla/5.0"})
                    r.raise_for_status()
                    out.append(r.content)
            raw = b"".join(out)
            if raw and gender == "male" and shutil.which("ffmpeg"):
                af = "asetrate=24000*0.78,aresample=24000,atempo=1.28"
                proc = subprocess.run(
                    ["ffmpeg", "-y", "-f", "mp3", "-i", "pipe:0", "-af", af, "-f", "mp3", "pipe:1"],
                    input=raw,
                    capture_output=True,
                )
                if proc.returncode == 0 and proc.stdout:
                    return proc.stdout
            return raw

        audio = await asyncio.to_thread(_fetch_all)
        if not audio:
            raise RuntimeError("Empty audio from Google TTS")
        return audio
