"""Unified Gemini LLM & Embedding client wrapper.

Only this module interacts directly with the google-genai SDK so swapping
models or switching to Vertex AI only requires editing this file.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any, TypeVar

import httpx
from google import genai
from google.genai import types
from pydantic import BaseModel

from app.core.config import Settings

logger = logging.getLogger(__name__)

TModel = TypeVar("TModel", bound=BaseModel)


class LlmClientError(Exception):
    """Raised when the upstream Gemini API fails or is unconfigured."""


class GeminiClient:
    """Thin async/sync wrapper around google.genai.Client."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: genai.Client | None = None
        if settings.gemini_api_key:
            timeout_ms = max(int(settings.ai_request_timeout_seconds * 1000), 3000)
            self._client = genai.Client(
                api_key=settings.gemini_api_key,
                http_options=types.HttpOptions(timeout=timeout_ms),
            )

    @property
    def is_configured(self) -> bool:
        return self._client is not None

    @property
    def model_name(self) -> str:
        return self._settings.gemini_model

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
        if prefer_fast_groq and self._settings.stt_provider == "groq" and self._settings.stt_api_key.strip():
            try:
                return self._generate_structured_groq(
                    system_instruction=system_instruction,
                    user_prompt=user_prompt,
                    response_schema=response_schema,
                    temperature=temperature,
                )
            except Exception as exc:
                logger.info("Fast Groq LLM failed (%s), falling back to Gemini...", type(exc).__name__)

        if not self._client:
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        fallback_models = [
            self._settings.gemini_model,
            "gemini-flash-lite-latest",
        ]
        # Deduplicate while preserving order
        models_to_try = list(dict.fromkeys(fallback_models))

        try:
            last_exc: Exception | None = None
            for model_id in models_to_try:
                try:
                    response = self._client.models.generate_content(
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
                except Exception as inner_exc:
                    last_exc = inner_exc
                    msg = str(inner_exc)
                    if any(code in msg for code in ("503", "504", "404", "429")):
                        logger.info("Model %s failed (%s), trying fallback...", model_id, type(inner_exc).__name__)
                        continue
                    raise
            if self._settings.stt_provider == "groq" and self._settings.stt_api_key.strip():
                logger.info("All Gemini models failed; falling back to Groq Llama 3.3 70B...")
                return self._generate_structured_groq(
                    system_instruction=system_instruction,
                    user_prompt=user_prompt,
                    response_schema=response_schema,
                    temperature=temperature,
                )
            assert last_exc is not None
            raise last_exc
        except LlmClientError:
            raise
        except Exception as exc:
            logger.warning("Gemini generate_structured failed: %s", type(exc).__name__)
            raise LlmClientError(f"Gemini call failed: {exc}") from exc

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
                        {"role": "system", "content": sys_msg},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
        if resp.status_code >= 400:
            raise LlmClientError(f"Groq LLM fallback failed ({resp.status_code})")
        content = resp.json()["choices"][0]["message"]["content"]
        return response_schema.model_validate_json(content)

    def generate_json_dict(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Call Gemini and return a parsed JSON dictionary."""
        if not self._client:
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        try:
            response = self._client.models.generate_content(
                model=self._settings.gemini_model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    response_mime_type="application/json",
                ),
            )
            raw_text = response.text or ""
            return json.loads(raw_text)
        except Exception as exc:
            logger.warning("Gemini generate_json_dict failed: %s", type(exc).__name__)
            raise LlmClientError(f"Gemini call failed: {exc}") from exc

    def embed_texts(self, texts: list[str], *, batch_size: int = 45) -> list[list[float]]:
        """Generate dense embeddings using Gemini embedding model with rate-limit retry."""
        if not texts:
            return []
        if not self._client:
            raise LlmClientError("GEMINI_API_KEY is not configured.")

        try:
            vectors: list[list[float]] = []
            for start in range(0, len(texts), batch_size):
                batch = texts[start : start + batch_size]
                for attempt in range(3):
                    try:
                        result = self._client.models.embed_content(
                            model=self._settings.gemini_embedding_model,
                            contents=batch,
                            config=types.EmbedContentConfig(
                                output_dimensionality=self._settings.embedding_dimension
                            ),
                        )
                        vectors.extend(list(emb.values) for emb in result.embeddings)
                        break
                    except Exception as inner_exc:
                        if "429" in str(inner_exc) and attempt < 2:
                            logger.info("Gemini embed rate-limited, waiting 35s before retry...")
                            time.sleep(35)
                            continue
                        raise
            return vectors
        except Exception as exc:
            logger.warning("Gemini embed_texts failed: %s", type(exc).__name__)
            raise LlmClientError(f"Gemini embedding failed: {exc}") from exc

    def health_status(self) -> str:
        """Return lightweight configuration status without spending quota."""
        return "configured" if self.is_configured else "unconfigured"
