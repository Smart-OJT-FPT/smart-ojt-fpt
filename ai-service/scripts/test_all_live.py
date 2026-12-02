"""Live end-to-end test runner for all 13 AI-Service endpoints.

Prerequisites:
    1. Qdrant running on http://localhost:6333
    2. uvicorn app.main:app --port 8000 running with valid GEMINI_API_KEY in .env

Usage:
    python -m scripts.test_all_live
"""

from __future__ import annotations

import functools
import http.server
import socketserver
import threading
import time
from pathlib import Path

import httpx

from app.core.config import get_settings

BASE_URL = "http://127.0.0.1:8000"
SCRIPTS_DIR = Path(__file__).resolve().parent


def _start_pdf_server() -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(SCRIPTS_DIR),
    )
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def main() -> None:
    settings = get_settings()
    headers = {"X-Internal-Key": settings.internal_api_key}
    server, pdf_port = _start_pdf_server()
    cv_url = f"http://127.0.0.1:{pdf_port}/sample_cv.pdf"

    posting = {
        "title": "Backend Java Intern",
        "description": "Phat trien REST API bang Spring Boot va trien khai Docker.",
        "requirements": "Java, Spring Boot, SQL Server, Docker",
        "minimumGpa": 2.8,
        "quotaCount": 5,
        "skills": [
            {"skillName": "Java", "isRequired": True},
            {"skillName": "Spring Boot", "isRequired": True},
            {"skillName": "Docker", "isRequired": True},
        ],
    }

    tests: list[tuple[str, str, dict | None, bool]] = [
        ("GET", "/health", None, False),
        ("POST", "/internal/cv-index", {"cvId": 999, "cvSignedUrl": cv_url}, True),
        (
            "POST",
            "/internal/cv-coach",
            {"cvSignedUrl": cv_url, "posting": posting, "locale": "vi"},
            True,
        ),
        (
            "POST",
            "/internal/matching",
            {"cvSignedUrl": cv_url, "posting": posting, "locale": "vi"},
            True,
        ),
        (
            "POST",
            "/internal/nl-reschedule",
            {
                "availabilityText": "Chieu thu Tu ban thi, sang thu Nam ranh.",
                "candidateSlots": [
                    {"startsAt": "2026-12-09T14:00:00+07:00", "endsAt": "2026-12-09T15:00:00+07:00"},
                    {"startsAt": "2026-12-10T09:00:00+07:00", "endsAt": "2026-12-10T10:00:00+07:00"},
                ],
                "topK": 3,
            },
            True,
        ),
        (
            "POST",
            "/internal/knowledge/ingest",
            {
                "knowledgeDocumentId": 999,
                "documentTitle": "Test Quy che OJT",
                "sourceName": "Phong Dao tao",
                "contentText": "Sinh vien can dat toi thieu 90% tin chi de di OJT.",
                "isActive": True,
            },
            True,
        ),
        (
            "POST",
            "/internal/chat",
            {
                "question": "Em can bao nhieu % tin chi de di OJT?",
                "history": [],
                "contextTermCode": "FA26",
                "structuredFacts": {"MIN_CREDIT_PERCENTAGE": 90},
                "minSimilarity": 0.4,
            },
            True,
        ),
        (
            "POST",
            "/internal/knowledge/remove",
            {"knowledgeDocumentId": 999},
            True,
        ),
        (
            "POST",
            "/internal/interview-questions",
            {"cvSignedUrl": cv_url, "posting": posting, "locale": "vi"},
            True,
        ),
        (
            "POST",
            "/internal/rubric-email",
            {
                "posting": posting,
                "round": 1,
                "interviewFormat": "ONLINE",
                "replyIntent": "NEXT_STEP",
                "locale": "vi",
            },
            True,
        ),
        (
            "POST",
            "/internal/jd-review",
            {
                "posting": posting,
                "poolStats": {
                    "totalStudents": 420,
                    "gpaQualifiedCount": 310,
                    "skills": [
                        {"skillName": "Java", "studentCount": 190},
                        {"skillName": "Docker", "studentCount": 35},
                    ],
                },
                "locale": "vi",
            },
            True,
        ),
        (
            "POST",
            "/internal/skill-gap",
            {
                "termCode": "FA26",
                "totalStudents": 420,
                "skills": [{"skillName": "Docker", "demandCount": 120, "supplyCount": 35}],
                "locale": "vi",
            },
            True,
        ),
        (
            "POST",
            "/internal/github-verify",
            {"cvSignedUrl": cv_url, "claimedSkills": ["Java", "Git"]},
            True,
        ),
    ]

    passed = 0
    try:
        with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
            for method, path, payload, needs_key in tests:
                t0 = time.time()
                req_headers = headers if needs_key else {}
                resp = client.request(method, path, json=payload, headers=req_headers)
                elapsed = time.time() - t0
                ok = resp.status_code == 200
                if ok:
                    passed += 1
                preview = resp.text[:140].replace("\n", " ")
                status_tag = "PASS" if ok else "FAIL"
                print(f"[{status_tag}] {method:4s} {path:30s} -> {resp.status_code} ({elapsed:.2f}s) | {preview}")
    finally:
        server.shutdown()

    print(f"\nResult: {passed}/{len(tests)} endpoints passed.")
    if passed != len(tests):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
