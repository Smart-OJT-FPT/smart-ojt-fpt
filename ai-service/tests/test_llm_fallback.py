"""Unit tests for multi-key Gemini API fallback and Groq backup in GeminiClient."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

from pydantic import BaseModel

from app.clients.llm import GeminiClient
from app.core.config import Settings


class _SampleSchema(BaseModel):
    answer: str


def test_get_gemini_api_keys_merges_and_deduplicates():
    settings = Settings(
        internal_api_key="test-key",
        gemini_api_key="key-1, key-2",
        gemini_api_keys="key-2, key-3, key-4",
    )
    assert settings.get_gemini_api_keys() == ["key-1", "key-2", "key-3", "key-4"]


def test_generate_structured_falls_back_across_keys(monkeypatch):
    created_keys: list[str] = []

    class FakeGenAIClient:
        def __init__(self, api_key: str, **kwargs):
            created_keys.append(api_key)
            self.api_key = api_key
            self.models = MagicMock()
            if api_key in ("k1", "k2"):
                self.models.generate_content.side_effect = RuntimeError("429 RESOURCE_EXHAUSTED")
            else:
                self.models.generate_content.return_value = SimpleNamespace(
                    text='{"answer": "ok-from-k3"}'
                )

    monkeypatch.setattr("app.clients.llm.genai.Client", FakeGenAIClient)

    settings = Settings(
        internal_api_key="test-key",
        gemini_api_key="k1",
        gemini_api_keys="k2,k3",
    )
    client = GeminiClient(settings)
    assert created_keys == ["k1", "k2", "k3"]
    assert client.key_count == 3

    res = client.generate_structured(
        system_instruction="sys",
        user_prompt="hi",
        response_schema=_SampleSchema,
    )
    assert res.answer == "ok-from-k3"
    assert client._active_key_index == 2


def test_embed_texts_falls_back_across_keys(monkeypatch):
    class FakeGenAIClient:
        def __init__(self, api_key: str, **kwargs):
            self.models = MagicMock()
            if api_key == "k1":
                self.models.embed_content.side_effect = RuntimeError("429 quota exceeded")
            else:
                self.models.embed_content.return_value = SimpleNamespace(
                    embeddings=[SimpleNamespace(values=[0.1, 0.2])]
                )

    monkeypatch.setattr("app.clients.llm.genai.Client", FakeGenAIClient)

    settings = Settings(
        internal_api_key="test-key",
        gemini_api_key="k1",
        gemini_api_keys="k2",
    )
    client = GeminiClient(settings)
    vecs = client.embed_texts(["hello"])
    assert vecs == [[0.1, 0.2]]
    assert client._active_key_index == 1
