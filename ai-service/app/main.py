"""FastAPI entry point for SmartOJT AI-Service."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import uuid
from fastapi import Depends, FastAPI, Request, status
from fastapi.responses import JSONResponse, RedirectResponse

from app.api import (
    chat,
    cv_coach,
    github_verify,
    interview,
    jd_review,
    matching,
    mock_interview,
    proposal_review,
    reschedule,
)
from app.api.deps import get_llm_client, get_vector_store
from app.clients.llm import LlmClientError
from app.core.config import get_settings
from app.core.logging import configure_logging, correlation_id_var
from app.harness_core.stt_client import SttClientError
from app.modules.knowledge_base.bootstrap import bootstrap_knowledge_if_empty
from app.pipelines.pdf_parser import PdfParseError

settings = get_settings()
configure_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    task = asyncio.create_task(bootstrap_knowledge_if_empty(settings))
    try:
        yield
    finally:
        if not task.done():
            task.cancel()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url=None,
    lifespan=lifespan,
)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    cid = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    token = correlation_id_var.set(cid)
    try:
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = cid
        return response
    finally:
        correlation_id_var.reset(token)


@app.exception_handler(LlmClientError)
async def llm_error_handler(_request: Request, exc: LlmClientError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "code": "ERR_AI_SERVICE_FALLBACK_ACTIVE",
            "message": str(exc),
        },
    )


@app.exception_handler(SttClientError)
async def stt_error_handler(_request: Request, exc: SttClientError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "code": "ERR_STT_SERVICE_UNAVAILABLE",
            "message": str(exc),
        },
    )


@app.exception_handler(PdfParseError)
async def pdf_error_handler(_request: Request, exc: PdfParseError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "code": "ERR_CV_INVALID_FILE_OR_NAME",
            "message": str(exc),
        },
    )


@app.exception_handler(ValueError)
async def value_error_handler(_request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "code": "ERR_VALIDATION",
            "message": str(exc),
        },
    )


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    """Redirect root URL to Swagger UI."""
    return RedirectResponse(url="/docs")


@app.get("/health")
def health(
    llm=Depends(get_llm_client),
    vs=Depends(get_vector_store),
) -> dict[str, str]:
    """Liveness and dependency status probe."""
    return {
        "status": "ok",
        "gemini": llm.health_status(),
        "qdrant": vs.health_status(),
    }


app.include_router(cv_coach.router)
app.include_router(matching.router)
app.include_router(reschedule.router)
app.include_router(chat.router)
app.include_router(interview.router)
app.include_router(jd_review.router)
app.include_router(github_verify.router)
app.include_router(proposal_review.router)
app.include_router(mock_interview.router)
