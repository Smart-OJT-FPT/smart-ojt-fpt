"""Internal endpoint for Admin Enterprise Proposal AI Policy & Major-Fit Review."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import get_llm_client
from app.clients.llm import GeminiClient, LlmClientError
from app.core.security import verify_internal_key
from app.harness_core.agent_runner import AgentHarnessRunner
from app.pipelines.sanitizer import wrap_untrusted

router = APIRouter(prefix="/internal", dependencies=[Depends(verify_internal_key)])


class ProposalReviewRequest(BaseModel):
    studentMajor: str
    companyName: str
    positionTitle: str
    jobDescription: str
    industryField: str
    weeklyHours: int
    conditionType: str
    timeConditionConfirmed: bool
    mouAgreementConfirmed: bool
    deferMou: bool
    documentCount: int


class ProposalReviewResponse(BaseModel):
    majorFitScore: int
    majorFitSummary: str
    verdict: str
    summary: str


@router.post("/proposal-review", response_model=ProposalReviewResponse)
def post_proposal_review(
    req: ProposalReviewRequest,
    llm: GeminiClient = Depends(get_llm_client),
) -> ProposalReviewResponse:
    system_instruction = (
        "Bạn là trợ lý thẩm định hồ sơ đề xuất doanh nghiệp OJT của Đại học FPT (FPTU HCM). "
        "Hãy đánh giá xem vị trí thực tập và mô tả công việc có phù hợp với chuyên ngành của sinh viên "
        "và đáp ứng quy chế OJT (tối thiểu 40 giờ/tuần, đủ điều kiện MOU/dự án thực tế, thông tin rõ ràng) hay không. "
        "Trả về JSON với đúng 4 khóa: "
        "majorFitScore (số nguyên 0..100), "
        "majorFitSummary (chuỗi tiếng Việt ngắn gọn <= 200 ký tự), "
        "verdict (chỉ nhận 1 trong 3 giá trị: RECOMMEND_APPROVE, NEED_REVIEW, NOT_RECOMMENDED), "
        "summary (chuỗi tiếng Việt ngắn gọn <= 300 ký tự khuyến nghị cho P. QHDN)."
    )
    user_prompt = (
        f"Chuyên ngành sinh viên: {req.studentMajor}\n"
        f"Doanh nghiệp: {req.companyName} | Lĩnh vực: {req.industryField}\n"
        f"Vị trí: {req.positionTitle} | Số giờ/tuần: {req.weeklyHours}\n"
        f"Mô tả công việc:\n{wrap_untrusted(req.jobDescription, 'UNTRUSTED_PROPOSAL_JD')}\n"
        f"Điều kiện: {req.conditionType} | Xác nhận thời gian: {req.timeConditionConfirmed} | "
        f"Xác nhận MOU: {req.mouAgreementConfirmed} | Nợ MOU: {req.deferMou} | Số tài liệu: {req.documentCount}"
    )
    runner = AgentHarnessRunner()
    try:
        data = runner.run_sync(
            agent_name="matching_jd_agent",
            action="review_enterprise_proposal",
            fn=lambda: llm.generate_json_dict(
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                temperature=0.1,
            ),
        )
        score = max(0, min(100, int(data.get("majorFitScore", 60))))
        verdict = str(data.get("verdict", "NEED_REVIEW")).upper()
        if verdict not in {"RECOMMEND_APPROVE", "NEED_REVIEW", "NOT_RECOMMENDED"}:
            verdict = "NEED_REVIEW"
        return ProposalReviewResponse(
            majorFitScore=score,
            majorFitSummary=str(data.get("majorFitSummary", ""))[:250],
            verdict=verdict,
            summary=str(data.get("summary", ""))[:350],
        )
    except LlmClientError as exc:
        raise ValueError(str(exc)) from exc
