/**
 * Tầng gọi API cho các màn hình Admin mở rộng — nối trực tiếp tới Backend SmartOjt.API (/api/v1/admin/*).
 * Toàn bộ dữ liệu được đọc/ghi thật từ SQL Server và đồng bộ sang Sinh viên / Doanh nghiệp.
 */
import { get, Paged, patch, post } from '../../lib/api'

export type StudentDecision = 'APPROVE' | 'REJECT'

export interface StudentDetailAdapter {
  studentProfileId: number
  termEnrollmentId: number
  studentCode: string
  fullName: string
  email: string
  majorCode: string
  gpaValue?: number | null
  phoneNumber?: string | null
  skills: string[]
  cvFileName?: string | null
  cvSignedUrl?: string | null
  enrollmentStatus: string
  eligibilityNote?: string | null
  tuitionPaid?: boolean
  creditPercent?: number
  hasAttendedOrientation?: boolean
}

export async function getAdminStudentDetail(row: any): Promise<StudentDetailAdapter> {
  return get<StudentDetailAdapter>(`/admin/students/${row.studentProfileId}`)
}

export function applyStudentStatusOverride(row: any) {
  return row
}

export async function decideStudentEnrollment(termEnrollmentId: number, decision: StudentDecision, reason?: string) {
  return patch<{ termEnrollmentId: number; enrollmentStatus: string; eligibilityNote?: string }>(
    `/admin/enrollments/${termEnrollmentId}/status`,
    { decision, reason: reason?.trim() || null },
  )
}

/* ================= Feature 5: Thống kê vị trí tuyển dụng ================= */
export interface PostingQuotaStat {
  postingId: number
  postingTitle: string
  organizationId: number
  organizationName: string
  quotaCount: number
  heldOffersCount: number
  acceptedCount: number
  remainingQuota: number
  availabilityStatus: 'OPEN' | 'FULL'
  postingStatus: string
  deadlineAt: string
}

export function enrichPostingQuotaStats(items: any[]): PostingQuotaStat[] {
  return items.map((p) => {
    const quota = Number(p.quotaCount ?? 0)
    const accepted = Number(p.acceptedCount ?? 0)
    const held = Number(p.heldOffersCount ?? 0)
    const remaining = p.remainingQuota != null ? Number(p.remainingQuota) : Math.max(0, quota - held)
    return {
      postingId: p.postingId,
      postingTitle: p.postingTitle,
      organizationId: p.organizationId,
      organizationName: p.organizationName,
      quotaCount: quota,
      heldOffersCount: held,
      acceptedCount: accepted,
      remainingQuota: remaining,
      availabilityStatus: remaining > 0 ? 'OPEN' : 'FULL',
      postingStatus: p.postingStatus,
      deadlineAt: p.deadlineAt,
    }
  })
}

/* ================= Feature 7: AI duyệt hồ sơ sơ bộ ================= */
export interface AiStudentRecommendation {
  analysisId: number
  studentProfileId: number
  studentCode: string
  studentName: string
  majorCode: string
  gpa: number
  wishOrder: number
  postingId: number
  postingTitle: string
  organizationName: string
  matchScore: number
  criteriaBreakdown: {
    skillsScore: number
    majorMatch: boolean
    gpaScore: number
    wishPriority: number
  }
  reasonVi: string
  reasonEn: string
  adminDecision: 'PENDING' | 'APPROVED' | 'REJECTED'
}

export async function getAiStudentRecommendations(termId?: number): Promise<AiStudentRecommendation[]> {
  return post<AiStudentRecommendation[]>(termId ? `/admin/ai/student-recommendations?termId=${termId}` : '/admin/ai/student-recommendations')
}

export async function decideAiRecommendation(analysisId: number, decision: 'APPROVED' | 'REJECTED') {
  return patch<AiStudentRecommendation>(`/admin/ai/student-recommendations/${analysisId}/decision`, { decision })
}

/* ================= Feature 8: Tài liệu bắt buộc đọc (trên KnowledgeDocument) ================= */
export function isDocMandatory(doc: any): boolean {
  return Boolean(doc?.isMandatory)
}

/* ================= Feature 10: Quy tắc 3 nguyện vọng & Đẩy vào FPT Software ================= */
export interface StudentWishSummary {
  studentProfileId: number
  studentCode: string
  fullName: string
  majorCode: string
  totalWishes: number
  rejectedCount: number
  status: 'IN_PROGRESS' | 'ELIGIBLE_FOR_FPT_SOFTWARE' | 'ASSIGNED_FPT_SOFTWARE'
  assignedInterviewAt?: string | null
}

export async function getCurrentTermId(): Promise<number | null> {
  const res = await get<Paged<any>>('/admin/terms', { page: 1, pageSize: 20 })
  const t = res.items?.find((x: any) => x.isCurrent) ?? res.items?.[0]
  return t?.termId ?? null
}

export async function getStudentWishSummaries(termId: number): Promise<StudentWishSummary[]> {
  return get<StudentWishSummary[]>(`/admin/terms/${termId}/fpt-software-assignments`)
}

export async function pushStudentsToFptSoftware(termId: number, studentProfileIds: number[], interviewStartsAt: string) {
  return post<{ assignedCount: number; targetOrganization: string; interviewStartsAt: string }>(
    `/admin/terms/${termId}/fpt-software-assignments`,
    { studentProfileIds, interviewStartsAt },
  )
}

/* ================= Feature 9 & 11: Thiết lập cuộc họp Google Meet & Kiểm tra trùng lịch học FAP ================= */
export interface AdminInterviewItem {
  interviewId: number
  applicationId: number
  studentCode: string
  studentName: string
  organizationName: string
  postingTitle: string
  startsAt: string
  endsAt: string
  meetUrl?: string | null
  meetingUrl?: string | null
  fapConflictChecked: boolean
  status: string
}

export interface FapConflictCheckResult {
  hasConflict: boolean
  conflicts: { courseCode: string; slotLabel: string; startsAt: string; endsAt: string }[]
  suggestedSlots: { startsAt: string; endsAt: string; label: string }[]
}

export async function listAdminInterviews(): Promise<AdminInterviewItem[]> {
  return get<AdminInterviewItem[]>('/admin/interviews')
}

export async function checkFapScheduleConflict(studentCode: string, startsAt: string, endsAt: string): Promise<FapConflictCheckResult> {
  return post<FapConflictCheckResult>('/admin/interviews/fap-conflict-check', { studentCode, startsAt, endsAt })
}

export async function createAdminInterview(payload: {
  studentCode: string
  organizationId?: number
  startsAt: string
  endsAt: string
  meetingUrl: string
}) {
  return post<AdminInterviewItem>('/admin/interviews', payload)
}

export interface ProposalAiReviewResult {
  enterpriseProposalId: number
  score: number
  verdict: 'RECOMMEND_APPROVE' | 'NEED_REVIEW' | 'NOT_RECOMMENDED' | string
  majorFitSummary: string
  summary: string
  usedAiService: boolean
  policyChecks: { criterion: string; passed: boolean; detail: string }[]
}

export async function reviewProposalWithAi(proposalId: number): Promise<ProposalAiReviewResult> {
  return post<ProposalAiReviewResult>(`/admin/proposals/${proposalId}/ai-review`)
}
