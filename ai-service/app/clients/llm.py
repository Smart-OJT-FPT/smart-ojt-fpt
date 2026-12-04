"""Unified Gemini LLM & Embedding client wrapper with multi-key & Groq fallback.

Only this module interacts directly with the google-genai SDK so swapping
models, rotating API keys, or switching to Vertex AI only requires editing this file.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any, Callable, TypeVar

import httpx
from google import genai
from google.genai import types
from pydantic import BaseModel

from app.core.config import Settings

logger = logging.getLogger(__name__)

TModel = TypeVar("TModel", bound=BaseModel)
TResult = TypeVar("TResult")

_KEY_ERROR_MARKERS = (
    "401",
    "403",
    "429",
    "api_key_invalid",
    "api key not valid",
    "permission_denied",
    "resource_exhausted",
    "quota",
)


class LlmClientError(Exception):
    """Raised when the upstream Gemini API fails or is unconfigured."""


class GeminiClient:
    """Wrapper around google.genai.Client supporting multi-key fallback and Groq backup."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        timeout_ms = max(int(settings.ai_request_timeout_seconds * 1000), 3000)
        keys = settings.get_gemini_api_keys()
        self._clients: list[genai.Client] = [
            genai.Client(
                api_key=key,
                http_options=types.HttpOptions(timeout=timeout_ms),
            )
            for key in keys
        ]
        # Keep _client for backward compatibility with callers/tests checking single client
        self._client: genai.Client | None = self._clients[0] if self._clients else None
        self._active_key_index: int = 0

    @property
    def is_configured(self) -> bool:
        return bool(self._clients)

    @property
    def model_name(self) -> str:
        return self._settings.gemini_model

    @property
    def key_count(self) -> int:
        return len(self._clients)

    def _has_groq_backup(self) -> bool:
        return (
            self._settings.stt_provider == "groq"
            and bool(self._settings.stt_api_key.strip())
        )

    def _iter_clients(self) -> list[tuple[int, genai.Client]]:
        """Yield (key_index, client) starting from the last known healthy key."""
        n = len(self._clients)
        if n == 0:
            return []
        start = self._active_key_index % n
        return [((start + offset) % n, self._clients[(start + offset) % n]) for offset in range(n)]

    @staticmethod
    def _is_key_level_error(exc: Exception) -> bool:
        msg = str(exc).lower()
        return any(marker in msg for marker in _KEY_ERROR_MARKERS)

    def _models_to_try(self) -> list[str]:
        return list(dict.fromkeys([self._settings.gemini_model, "gemini-flash-lite-latest"]))

    def _run_with_key_and_model_fallback(
        self,
        fn: Callable[[genai.Client, str], TResult],
        *,
        operation: str,
    ) -> TResult:
        """Execute a Gemini call across all configured API keys and fallback models."""
        if not self._clients:
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        models = self._models_to_try()
        last_exc: Exception | None = None

        for key_idx, client in self._iter_clients():
            for model_id in models:
                try:
                    result = fn(client, model_id)
                    self._active_key_index = key_idx
                    return result
                except Exception as exc:
                    last_exc = exc
                    if self._is_key_level_error(exc):
                        logger.warning(
                            "Gemini %s key #%d failed (%s); switching to next API key.",
                            operation,
                            key_idx + 1,
                            type(exc).__name__,
                        )
                        break  # Key itself is exhausted/invalid; skip remaining models on this key
                    logger.info(
                        "Gemini %s key #%d model %s failed (%s); trying fallback...",
                        operation,
                        key_idx + 1,
                        model_id,
                        type(exc).__name__,
                    )

        assert last_exc is not None
        raise last_exc

    def generate_structured(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        response_schema: type[TModel],
        temperature: float = 0.2,
        prefer_fast_groq: bool = False,
    ) -> TModel:
        """Call LLM and parse JSON output into a strict Pydantic model."""
        if prefer_fast_groq and self._has_groq_backup():
            try:
                return self._generate_structured_groq(
                    system_instruction=system_instruction,
                    user_prompt=user_prompt,
                    response_schema=response_schema,
                    temperature=temperature,
                )
            except Exception as exc:
                logger.info("Fast Groq LLM failed (%s), falling back to Gemini...", type(exc).__name__)

        if not self._clients and not self._has_groq_backup():
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        def _call(client: genai.Client, model_id: str) -> TModel:
            response = client.models.generate_content(
                model=model_id,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    response_mime_type="application/json",
                    response_schema=response_schema,
                ),
            )
            raw_text = response.text or ""
            if not raw_text.strip():
                raise LlmClientError("Empty response from Gemini.")
            return response_schema.model_validate_json(raw_text)

        try:
            return self._run_with_key_and_model_fallback(_call, operation="generate_structured")
        except Exception as exc:
            if self._has_groq_backup():
                logger.warning(
                    "All %d Gemini API key(s) failed (%s); falling back to Groq LLM...",
                    len(self._clients),
                    type(exc).__name__,
                )
                return self._generate_structured_groq(
                    system_instruction=system_instruction,
                    user_prompt=user_prompt,
                    response_schema=response_schema,
                    temperature=temperature,
                )
            if isinstance(exc, LlmClientError):
                raise
            logger.warning("Gemini generate_structured failed across all keys: %s", type(exc).__name__)
            raise LlmClientError(f"Gemini call failed: {exc}") from exc

    def _call_groq_json(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        temperature: float,
    ) -> str:
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self._settings.stt_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "openai/gpt-oss-120b",
                    "temperature": temperature,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
        if resp.status_code >= 400:
            raise LlmClientError(f"Groq LLM fallback failed ({resp.status_code})")
        return resp.json()["choices"][0]["message"]["content"]

    def _generate_structured_groq(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        response_schema: type[TModel],
        temperature: float,
    ) -> TModel:
        schema_hint = json.dumps(response_schema.model_json_schema(), ensure_ascii=False)
        sys_msg = (
            f"{system_instruction}\n\n"
            f"Return ONLY a valid JSON object strictly matching this JSON Schema:\n{schema_hint}"
        )
        content = self._call_groq_json(
            system_instruction=sys_msg,
            user_prompt=user_prompt,
            temperature=temperature,
        )
        return response_schema.model_validate_json(content)

    def generate_json_dict(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Call Gemini and return a parsed JSON dictionary with multi-key & Groq fallback."""
        if not self._clients and not self._has_groq_backup():
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        def _call(client: genai.Client, model_id: str) -> dict[str, Any]:
            response = client.models.generate_content(
                model=model_id,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    response_mime_type="application/json",
                ),
            )
            raw_text = response.text or ""
            if not raw_text.strip():
                raise LlmClientError("Empty response from Gemini.")
            return json.loads(raw_text)

        try:
            return self._run_with_key_and_model_fallback(_call, operation="generate_json_dict")
        except Exception as exc:
            if self._has_groq_backup():
                logger.warning(
                    "All %d Gemini API key(s) failed (%s); falling back to Groq JSON...",
                    len(self._clients),
                    type(exc).__name__,
                )
                content = self._call_groq_json(
                    system_instruction=f"{system_instruction}\n\nReturn ONLY a valid JSON object.",
                    user_prompt=user_prompt,
                    temperature=temperature,
                )
                return json.loads(content)
            if isinstance(exc, LlmClientError):
                raise
            logger.warning("Gemini generate_json_dict failed across all keys: %s", type(exc).__name__)
            raise LlmClientError(f"Gemini call failed: {exc}") from exc

    def embed_texts(self, texts: list[str], *, batch_size: int = 45) -> list[list[float]]:
        """Generate dense embeddings using Gemini embedding model with multi-key fallback."""
        if not texts:
            return []
        if not self._clients:
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        try:
            vectors: list[list[float]] = []
            for start in range(0, len(texts), batch_size):
                batch = texts[start : start + batch_size]
                batch_vectors = self._embed_batch_with_fallback(batch)
                vectors.extend(batch_vectors)
            return vectors
        except LlmClientError:
            raise
        except Exception as exc:
            logger.warning("Gemini embed_texts failed across all keys: %s", type(exc).__name__)
            raise LlmClientError(f"Gemini embedding failed: {exc}") from exc

    def _embed_batch_with_fallback(self, batch: list[str]) -> list[list[float]]:
        last_exc: Exception | None = None
        for round_idx in range(2):
            all_rate_limited = True
            for key_idx, client in self._iter_clients():
                try:
                    result = client.models.embed_content(
                        model=self._settings.gemini_embedding_model,
                        contents=batch,
                        config=types.EmbedContentConfig(
                            output_dimensionality=self._settings.embedding_dimension
                        ),
                    )
                    self._active_key_index = key_idx
                    return [list(emb.values) for emb in result.embeddings]
                except Exception as exc:
                    last_exc = exc
                    if "429" not in str(exc) and "resource_exhausted" not in str(exc).lower():
                        all_rate_limited = False
                    logger.warning(
                        "Gemini embed key #%d failed (%s); trying next API key.",
                        key_idx + 1,
                        type(exc).__name__,
                    )
            if all_rate_limited and round_idx == 0:
                logger.info("All Gemini keys rate-limited on embed; waiting 15s before retry round...")
                time.sleep(15)
                continue
            break

        assert last_exc is not None
        raise last_exc

    def health_status(self) -> str:
        """Return lightweight configuration status without spending quota."""
        return "configured" if self.is_configured else "unconfigured"
