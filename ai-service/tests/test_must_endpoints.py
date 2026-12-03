"""Tests for MUST endpoints: cv-coach, matching, nl-reschedule, and 503 fallback."""

from fastapi.testclient import TestClient

from app.api.deps import get_llm_client
from app.clients.llm import LlmClientError
from app.core.config import get_settings
from app.main import app
from app.pipelines.pdf_parser import PageText, ParsedPdf


class _MockMustLlm:
    model_name = "gemini-2.0-flash"

    def generate_structured(self, *, system_instruction, user_prompt, response_schema, temperature=0.2):
        name = response_schema.__name__
        if name == "_LlmCvCoachOutput":
            return response_schema.model_validate(
                {
                    "score": 78.5,
                    "summary": "CV có kinh nghiệm Spring Boot tốt, thiếu Docker.",
                    "evidenceQuotes": [
                        "Xây dựng REST API bằng Spring Boot",
                        "Câu bịa không hề có trong CV",
                    ],
                    "missingSkills": ["Docker"],
                    "rewriteTips": ["Bổ sung số liệu latency trước và sau khi tối ưu."],
                }
            )
        if name == "_LlmMatchingOutput":
            return response_schema.model_validate(
                {
                    "score": 82.0,
                    "summary": "Phù hợp vị trí Backend Intern.",
                    "evidenceQuotes": ["Xây dựng REST API bằng Spring Boot"],
                    "missingSkills": ["Kafka"],
                }
            )
        if name == "_LlmRescheduleOutput":
            return response_schema.model_validate(
                {
                    "summary": "Đã chọn các ca phù hợp lịch rảnh.",
                    "suggestions": [
                        {
                            "startsAt": "2026-12-10T09:00:00+07:00",
                            "endsAt": "2026-12-10T10:00:00+07:00",
                            "reason": "Sáng thứ Năm rảnh.",
                        },
                        {
                            # Slot bịa ngoài candidateSlots -> phải bị lọc bỏ!
                            "startsAt": "2026-12-12T22:00:00+07:00",
                            "endsAt": "2026-12-12T23:00:00+07:00",
                            "reason": "Slot ngoài danh sách.",
                        },
                    ],
                }
            )
        raise AssertionError(f"Unexpected schema {name}")


class _FailingLlm:
    model_name = "gemini-2.0-flash"

    def generate_structured(self, **_kwargs):
        raise LlmClientError("Simulated Gemini outage")


def test_cv_coach_and_matching_ground_evidences(monkeypatch) -> None:
    async def _fake_fetch(_url, **_kwargs):
        return ParsedPdf(
            pages=[
                PageText(
                    page_number=1,
                    text="Học vấn: ĐH FPT\nDự án: Xây dựng REST API bằng Spring Boot cho hệ thống bán hàng.",
                )
            ]
        )

    monkeypatch.setattr("app.modules.cv_coach.service.fetch_and_parse_pdf", _fake_fetch)
    monkeypatch.setattr("app.modules.evidence_matching.service.fetch_and_parse_pdf", _fake_fetch)

    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    app.dependency_overrides[get_llm_client] = lambda: _MockMustLlm()
    try:
        client = TestClient(app)

        coach_resp = client.post(
            "/internal/cv-coach",
            headers=headers,
            json={
                "cvSignedUrl": "https://example.com/cv.pdf",
                "posting": {
                    "title": "Java Backend Intern",
                    "skills": [{"skillName": "Java", "isRequired": True}],
                },
                "locale": "vi",
            },
        )
        assert coach_resp.status_code == 200
        data = coach_resp.json()
        assert data["score"] == 78.5
        # Only verbatim quote present in PDF is retained
        assert len(data["evidences"]) == 1
        assert data["evidences"][0]["quote"] == "Xây dựng REST API bằng Spring Boot"
        assert data["evidences"][0]["page"] == 1
        assert data["evidences"][0]["endOffset"] > data["evidences"][0]["startOffset"]

        match_resp = client.post(
            "/internal/matching",
            headers=headers,
            json={
                "cvSignedUrl": "https://example.com/cv.pdf",
                "posting": {"title": "Java Backend Intern"},
            },
        )
        assert match_resp.status_code == 200
        assert match_resp.json()["missingSkills"] == [{"skillName": "Kafka"}]
    finally:
        app.dependency_overrides.clear()


def test_nl_reschedule_filters_hallucinated_slots() -> None:
    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    app.dependency_overrides[get_llm_client] = lambda: _MockMustLlm()
    try:
        client = TestClient(app)
        resp = client.post(
            "/internal/nl-reschedule",
            headers=headers,
            json={
                "availabilityText": "Chiều thứ Tư bận, sáng thứ Năm rảnh",
                "candidateSlots": [
                    {
                        "startsAt": "2026-12-10T09:00:00+07:00",
                        "endsAt": "2026-12-10T10:00:00+07:00",
                    }
                ],
                "topK": 3,
            },
        )
        assert resp.status_code == 200
        suggestions = resp.json()["suggestions"]
        assert len(suggestions) == 1
        assert suggestions[0]["startsAt"] == "2026-12-10T09:00:00+07:00"
    finally:
        app.dependency_overrides.clear()


def test_llm_outage_returns_503_fallback_code() -> None:
    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    app.dependency_overrides[get_llm_client] = lambda: _FailingLlm()
    try:
        client = TestClient(app)
        resp = client.post(
            "/internal/nl-reschedule",
            headers=headers,
            json={
                "availabilityText": "Sáng thứ Năm rảnh",
                "candidateSlots": [
                    {
                        "startsAt": "2026-12-10T09:00:00+07:00",
                        "endsAt": "2026-12-10T10:00:00+07:00",
                    }
                ],
            },
        )
        assert resp.status_code == 503
        assert resp.json()["code"] == "ERR_AI_SERVICE_FALLBACK_ACTIVE"
    finally:
        app.dependency_overrides.clear()
