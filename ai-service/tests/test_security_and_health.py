"""Tests for /health and X-Internal-Key enforcement (BR-AUTH-006)."""

from fastapi.testclient import TestClient

from app.api.deps import get_llm_client, get_vector_store
from app.core.config import get_settings
from app.main import app


class _StubLlm:
    model_name = "gemini-2.0-flash"

    def health_status(self) -> str:
        return "configured"


class _StubVectorStore:
    def health_status(self) -> str:
        return "ok"


def test_health_returns_200_without_internal_key() -> None:
    app.dependency_overrides[get_llm_client] = lambda: _StubLlm()
    app.dependency_overrides[get_vector_store] = lambda: _StubVectorStore()
    try:
        client = TestClient(app)
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok", "gemini": "configured", "qdrant": "ok"}
    finally:
        app.dependency_overrides.clear()


def test_internal_endpoint_rejects_missing_or_invalid_key() -> None:
    client = TestClient(app)
    payload = {
        "availabilityText": "Sang thu 5 ranh",
        "candidateSlots": [],
    }
    resp_missing = client.post("/internal/nl-reschedule", json=payload)
    assert resp_missing.status_code == 401
    assert resp_missing.json()["detail"]["code"] == "ERR_AUTH_INVALID_INTERNAL_KEY"

    resp_wrong = client.post(
        "/internal/nl-reschedule",
        json=payload,
        headers={"X-Internal-Key": "wrong-key"},
    )
    assert resp_wrong.status_code == 401


def test_internal_endpoint_accepts_valid_key() -> None:
    settings = get_settings()
    app.dependency_overrides[get_llm_client] = lambda: _StubLlm()
    try:
        client = TestClient(app)
        resp = client.post(
            "/internal/nl-reschedule",
            json={"availabilityText": "Sang thu 5 ranh", "candidateSlots": []},
            headers={"X-Internal-Key": settings.internal_api_key},
        )
        assert resp.status_code == 200
        assert resp.json()["suggestions"] == []
    finally:
        app.dependency_overrides.clear()
