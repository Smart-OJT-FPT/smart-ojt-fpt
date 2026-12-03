"""Tests for SHOULD endpoints: RAG chat, interview assistant, jd-review, skill-gap."""

from fastapi.testclient import TestClient

from app.api.deps import get_llm_client, get_vector_store
from app.clients.vector_store import KnowledgeHit
from app.core.config import get_settings
from app.main import app


class _MockShouldLlm:
    model_name = "gemini-2.0-flash"

    def embed_texts(self, texts):
        return [[0.1] * 8 for _ in texts]

    def generate_structured(self, *, system_instruction, user_prompt, response_schema, temperature=0.2):
        name = response_schema.__name__
        if name == "_LlmRagOutput":
            return response_schema.model_validate(
                {
                    "answer": "Sinh viên cần đạt tối thiểu 90% tổng số tín chỉ.",
                    "citedDocumentIds": [12],
                    "isRisky": False,
                    "hasConflict": False,
                }
            )
        if name == "_LlmRubricEmailOutput":
            return response_schema.model_validate(
                {
                    "rubricCriteria": [
                        {"name": "Java Core", "description": "OOP, Collections", "maxScore": 10}
                    ],
                    "emailSubject": "Mời tham gia vòng tiếp theo",
                    "emailBody": "Chào bạn, cảm ơn bạn đã phỏng vấn.",
                }
            )
        if name == "_LlmJdReviewOutput":
            return response_schema.model_validate(
                {
                    "score": 68.0,
                    "summary": "Kubernetes ít ứng viên đáp ứng.",
                    "scarceSkills": ["Kubernetes"],
                    "rewriteTips": ["Chuyển Kubernetes sang mục ưu tiên."],
                }
            )
        if name == "_LlmSkillGapOutput":
            return response_schema.model_validate(
                {
                    "summary": "Thiếu hụt Docker và Kubernetes.",
                    "recommendations": ["Mở workshop Docker cuối tuần."],
                }
            )
        if name == "_LlmGithubOutput":
            return response_schema.model_validate(
                {
                    "summary": "Xác nhận Spring Boot trong repository demo-shop.",
                    "findings": [
                        {
                            "skillName": "Spring Boot",
                            "repoUrl": "https://github.com/student/demo-shop",
                            "verified": True,
                            "text": "Spring Boot: xác nhận trong repo public demo-shop.",
                        }
                    ],
                }
            )
        raise AssertionError(f"Unexpected schema {name}")


class _MockVectorStore:
    def search_knowledge(self, **_kwargs):
        return [
            KnowledgeHit(
                knowledge_document_id=12,
                document_title="Quy chế OJT Fall 2026",
                source_name="Phòng Đào tạo",
                chunk_text="Sinh viên cần tích lũy tối thiểu 90% tín chỉ.",
                score=0.85,
            )
        ]


def test_rag_chat_citations_and_risky_escalation() -> None:
    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    app.dependency_overrides[get_llm_client] = lambda: _MockShouldLlm()
    app.dependency_overrides[get_vector_store] = lambda: _MockVectorStore()
    try:
        client = TestClient(app)

        # Normal question
        ok_resp = client.post(
            "/internal/chat",
            headers=headers,
            json={"question": "Em cần bao nhiêu % tín chỉ để đi OJT?"},
        )
        assert ok_resp.status_code == 200
        body = ok_resp.json()
        assert body["isRisky"] is False
        assert len(body["citations"]) == 1
        assert body["citations"][0]["knowledgeDocumentId"] == 12

        # Risky question -> forced escalation (BR-AI-RAG-002)
        risky_resp = client.post(
            "/internal/chat",
            headers=headers,
            json={"question": "Em muốn xin đặc cách tín chỉ để đi OJT sớm có được không?"},
        )
        assert risky_resp.status_code == 200
        assert risky_resp.json()["isRisky"] is True
    finally:
        app.dependency_overrides.clear()


def test_rubric_email_jd_review_and_skill_gap() -> None:
    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    app.dependency_overrides[get_llm_client] = lambda: _MockShouldLlm()
    try:
        client = TestClient(app)

        rubric_resp = client.post(
            "/internal/rubric-email",
            headers=headers,
            json={
                "posting": {"title": "Backend Intern"},
                "replyIntent": "NEXT_STEP",
            },
        )
        assert rubric_resp.status_code == 200
        assert len(rubric_resp.json()["rubricCriteria"]) == 1

        jd_resp = client.post(
            "/internal/jd-review",
            headers=headers,
            json={
                "posting": {"title": "Backend Intern"},
                "poolStats": {"totalStudents": 400, "gpaQualifiedCount": 300, "skills": []},
            },
        )
        assert jd_resp.status_code == 200
        assert jd_resp.json()["scarceSkills"] == [{"skillName": "Kubernetes"}]

        gap_resp = client.post(
            "/internal/skill-gap",
            headers=headers,
            json={
                "termCode": "FA26",
                "skills": [
                    {
                        "skillName": "Docker",
                        "demandPostingsCount": 100,
                        "supplyStudentsCount": 20,
                    }
                ],
            },
        )
        assert gap_resp.status_code == 200
        assert gap_resp.json()["topGaps"][0]["gapRatio"] == 0.8
    finally:
        app.dependency_overrides.clear()


def test_github_verify_endpoint(monkeypatch) -> None:
    from app.pipelines.pdf_parser import PageText, ParsedPdf

    async def _fake_fetch_pdf(_url, **_kwargs):
        return ParsedPdf(
            pages=[PageText(page_number=1, text="GitHub: https://github.com/student/demo-shop")]
        )

    async def _fake_fetch_repos(_targets, **_kwargs):
        return [
            {
                "name": "demo-shop",
                "url": "https://github.com/student/demo-shop",
                "description": "Spring Boot REST API",
                "language": "Java",
                "topics": ["spring-boot"],
                "stars": 5,
            }
        ]

    monkeypatch.setattr("app.modules.github_verify.service.fetch_and_parse_pdf", _fake_fetch_pdf)
    monkeypatch.setattr("app.modules.github_verify.service.fetch_public_repos", _fake_fetch_repos)

    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    app.dependency_overrides[get_llm_client] = lambda: _MockShouldLlm()
    try:
        client = TestClient(app)
        resp = client.post(
            "/internal/github-verify",
            headers=headers,
            json={
                "cvSignedUrl": "https://example.com/cv.pdf",
                "claimedSkills": ["Spring Boot"],
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["scannedRepos"] == ["https://github.com/student/demo-shop"]
        assert body["findings"][0]["verified"] is True
    finally:
        app.dependency_overrides.clear()
