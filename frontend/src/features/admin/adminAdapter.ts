/**
 * Adapter tách biệt cho các API Admin đang chờ Backend bổ sung / mở rộng DTO.
 * Khi Backend hoàn tất endpoint tương ứng, chỉ cần thay thế phần gọi trong file này.
 */

export type StudentDecision = 'APPROVE' | 'REJECT'

export interface StudentDetailAdapter {
  studentProfileId: number
  termEnrollmentId: number
  studentCode: string
  fullName: string
  email: string
  majorCode: string
  gpa?: number | null
  phone?: string | null
  skills: string[]
  cvFileName?: string | null
  cvSignedUrl?: string | null
  enrollmentStatus: string
  eligibilityNote?: string | null
}

const studentStatusOverrides = new Map<number, { status: string; note?: string }>()

// TODO: waiting for backend GET /api/v1/admin/students/{studentProfileId}
export async function getAdminStudentDetail(row: any): Promise<StudentDetailAdapter> {
  const ov = studentStatusOverrides.get(row.termEnrollmentId)
  return {
    studentProfileId: row.studentProfileId,
    termEnrollmentId: row.termEnrollmentId,
    studentCode: row.studentCode,
    fullName: row.fullName,
    email: row.email,
    majorCode: row.majorCode,
    gpa: row.gpa ?? 3.25,
    phone: row.phone ?? '0901 234 567',
    skills: row.skills ?? ['React', 'TypeScript', 'SQL'],
    cvFileName: row.cvFileName ?? `${row.studentCode}_CV.pdf`,
    cvSignedUrl: row.cvSignedUrl ?? null,
    enrollmentStatus: ov?.status ?? row.enrollmentStatus,
    eligibilityNote: ov?.note ?? row.eligibilityNote ?? null,
  }
}

export function applyStudentStatusOverride(row: any) {
  const ov = studentStatusOverrides.get(row.termEnrollmentId)
  return ov ? { ...row, enrollmentStatus: ov.status, eligibilityNote: ov.note ?? row.eligibilityNote } : row
}

// TODO: waiting for backend PATCH /api/v1/admin/enrollments/{termEnrollmentId}/status
export async function decideStudentEnrollment(termEnrollmentId: number, decision: StudentDecision, reason?: string) {
  studentStatusOverrides.set(termEnrollmentId, {
    status: decision === 'APPROVE' ? 'ELIGIBLE' : 'INELIGIBLE',
    note: reason?.trim() || undefined,
  })
  return { termEnrollmentId, enrollmentStatus: decision === 'APPROVE' ? 'ELIGIBLE' : 'INELIGIBLE', reason }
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

// TODO: waiting for backend GET /api/v1/admin/statistics/quotas (hoặc bổ sung heldOffersCount, remainingQuota vào AdminPostingItemDto)
export function enrichPostingQuotaStats(items: any[]): PostingQuotaStat[] {
  return items.map((p) => {
    const quota = Number(p.quotaCount ?? 0)
    const accepted = Number(p.acceptedCount ?? 0)
    const held = Number(p.heldOffersCount ?? accepted)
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
  recommendationId: string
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

const aiMockRows: AiStudentRecommendation[] = [
  {
    recommendationId: 'rec-1',
    studentProfileId: 101,
    studentCode: 'SE180101',
    studentName: 'Nguyễn Minh Anh',
    majorCode: 'SE',
    gpa: 3.45,
    wishOrder: 1,
    postingId: 11,
    postingTitle: 'Frontend React Intern',
    organizationName: 'FPT Software HCM',
    matchScore: 92,
    criteriaBreakdown: { skillsScore: 94, majorMatch: true, gpaScore: 86, wishPriority: 1 },
    reasonVi: 'Khớp 4/5 kỹ năng (React, TypeScript, Tailwind, Git), đúng ngành SE, GPA 3.45 và là nguyện vọng 1.',
    reasonEn: 'Matches 4/5 skills (React, TypeScript, Tailwind, Git), SE major, GPA 3.45, 1st wish.',
    adminDecision: 'PENDING',
  },
  {
    recommendationId: 'rec-2',
    studentProfileId: 102,
    studentCode: 'SE180215',
    studentName: 'Trần Quốc Bảo',
    majorCode: 'SE',
    gpa: 3.1,
    wishOrder: 2,
    postingId: 12,
    postingTitle: '.NET Backend Intern',
    organizationName: 'TechLab Vietnam',
    matchScore: 84,
    criteriaBreakdown: { skillsScore: 85, majorMatch: true, gpaScore: 78, wishPriority: 2 },
    reasonVi: 'Có nền tảng C#/.NET và SQL Server tốt, đúng chuyên ngành SE, GPA 3.10, nguyện vọng 2.',
    reasonEn: 'Strong C#/.NET and SQL Server background, SE major, GPA 3.10, 2nd wish.',
    adminDecision: 'PENDING',
  },
  {
    recommendationId: 'rec-3',
    studentProfileId: 103,
    studentCode: 'AI180044',
    studentName: 'Lê Thảo Vy',
    majorCode: 'AI',
    gpa: 3.68,
    wishOrder: 1,
    postingId: 15,
    postingTitle: 'AI / Data Engineering Intern',
    organizationName: 'AiTA Lab',
    matchScore: 95,
    criteriaBreakdown: { skillsScore: 96, majorMatch: true, gpaScore: 92, wishPriority: 1 },
    reasonVi: 'Đúng ngành AI, có Python/PyTorch/RAG trong CV, GPA 3.68 và ưu tiên nguyện vọng 1.',
    reasonEn: 'AI major with Python/PyTorch/RAG in CV, GPA 3.68, 1st wish.',
    adminDecision: 'PENDING',
  },
]

// TODO: waiting for backend POST /api/v1/admin/ai/student-recommendations
export async function getAiStudentRecommendations(): Promise<AiStudentRecommendation[]> {
  return aiMockRows.map((x) => ({ ...x }))
}

// TODO: waiting for backend PATCH /api/v1/admin/ai/student-recommendations/{id}/decision
export async function decideAiRecommendation(recommendationId: string, decision: 'APPROVED' | 'REJECTED') {
  const item = aiMockRows.find((x) => x.recommendationId === recommendationId)
  if (item) item.adminDecision = decision
  return item
}

/* ================= Feature 8: Tài liệu bắt buộc đọc (trên KnowledgeDocument) ================= */
const mandatoryDocIds = new Set<number>()
const mandatoryDocTitles = new Set<string>()

// TODO: waiting for backend thêm field isMandatory trên KnowledgeDocument (POST/GET /api/v1/admin/knowledge-documents)
export function markDocMandatory(documentId: number | undefined, documentTitle: string | undefined, isMandatory: boolean) {
  if (documentId != null) {
    if (isMandatory) mandatoryDocIds.add(documentId)
    else mandatoryDocIds.delete(documentId)
  }
  if (documentTitle) {
    if (isMandatory) mandatoryDocTitles.add(documentTitle.trim().toLowerCase())
    else mandatoryDocTitles.delete(documentTitle.trim().toLowerCase())
  }
}

export function isDocMandatory(doc: any): boolean {
  if (typeof doc.isMandatory === 'boolean') return doc.isMandatory
  return mandatoryDocIds.has(doc.documentId) || mandatoryDocTitles.has(String(doc.documentTitle ?? '').trim().toLowerCase())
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

const wishRows: StudentWishSummary[] = [
  {
    studentProfileId: 201,
    studentCode: 'SE180312',
    fullName: 'Phạm Hoàng Nam',
    majorCode: 'SE',
    totalWishes: 3,
    rejectedCount: 3,
    status: 'ELIGIBLE_FOR_FPT_SOFTWARE',
    assignedInterviewAt: null,
  },
  {
    studentProfileId: 202,
    studentCode: 'SE180409',
    fullName: 'Võ Minh Tú',
    majorCode: 'SE',
    totalWishes: 3,
    rejectedCount: 3,
    status: 'ELIGIBLE_FOR_FPT_SOFTWARE',
    assignedInterviewAt: null,
  },
  {
    studentProfileId: 203,
    studentCode: 'SE180511',
    fullName: 'Đặng Gia Huy',
    majorCode: 'SE',
    totalWishes: 2,
    rejectedCount: 1,
    status: 'IN_PROGRESS',
    assignedInterviewAt: null,
  },
]

// TODO: waiting for backend GET /api/v1/admin/terms/{termId}/fpt-software-assignments
export async function getStudentWishSummaries(): Promise<StudentWishSummary[]> {
  return wishRows.map((x) => ({ ...x }))
}

// TODO: waiting for backend POST /api/v1/admin/terms/{termId}/fpt-software-assignments
export async function pushStudentsToFptSoftware(studentProfileIds: number[], interviewStartsAt: string) {
  wishRows.forEach((r) => {
    if (studentProfileIds.includes(r.studentProfileId)) {
      r.status = 'ASSIGNED_FPT_SOFTWARE'
      r.assignedInterviewAt = interviewStartsAt
    }
  })
  return { assignedCount: studentProfileIds.length, targetOrganization: 'FPT Software', interviewStartsAt }
}

/* ================= Feature 9 & 11: Thiết lập cuộc họp Google Meet & Kiểm tra trùng lịch học FAP ================= */
export interface AdminInterviewItem {
  interviewId: number
  studentCode: string
  studentName: string
  organizationName: string
  startsAt: string
  endsAt: string
  meetUrl: string
  fapConflictChecked: boolean
  status: 'PROPOSED' | 'CONFIRMED'
}

export interface FapConflictCheckResult {
  hasConflict: boolean
  conflicts: { courseCode: string; slotLabel: string; startsAt: string; endsAt: string }[]
  suggestedSlots: { startsAt: string; endsAt: string; label: string }[]
}

const adminInterviews: AdminInterviewItem[] = [
  {
    interviewId: 9001,
    studentCode: 'SE180312',
    studentName: 'Phạm Hoàng Nam',
    organizationName: 'FPT Software HCM',
    startsAt: new Date(Date.now() + 86400000).toISOString(),
    endsAt: new Date(Date.now() + 86400000 + 3600000).toISOString(),
    meetUrl: 'https://meet.google.com/fpt-ojt-demo',
    fapConflictChecked: true,
    status: 'PROPOSED',
  },
]

// TODO: waiting for backend GET /api/v1/admin/interviews
export async function listAdminInterviews(): Promise<AdminInterviewItem[]> {
  return [...adminInterviews]
}

// TODO: waiting for backend POST /api/v1/admin/interviews/fap-conflict-check
export async function checkFapScheduleConflict(studentCode: string, startsAt: string, endsAt: string): Promise<FapConflictCheckResult> {
  const start = new Date(startsAt)
  const hour = start.getHours()
  // Giả lập trùng lịch học FAP nếu rơi vào ca sáng 7h-11h
  const hasConflict = hour >= 7 && hour < 11
  const base = new Date(start)
  const s1 = new Date(base); s1.setHours(14, 0, 0, 0)
  const e1 = new Date(base); e1.setHours(15, 0, 0, 0)
  const s2 = new Date(base); s2.setHours(15, 30, 0, 0)
  const e2 = new Date(base); e2.setHours(16, 30, 0, 0)
  return {
    hasConflict,
    conflicts: hasConflict ? [{ courseCode: `SWP391 (${studentCode})`, slotLabel: 'Slot 1–2 FAP', startsAt, endsAt }] : [],
    suggestedSlots: hasConflict
      ? [
          { startsAt: s1.toISOString(), endsAt: e1.toISOString(), label: '14:00 – 15:00' },
          { startsAt: s2.toISOString(), endsAt: e2.toISOString(), label: '15:30 – 16:30' },
        ]
      : [],
  }
}

// TODO: waiting for backend POST /api/v1/admin/interviews
export async function createAdminInterview(payload: {
  studentCode: string
  studentName: string
  organizationName: string
  startsAt: string
  endsAt: string
  meetUrl: string
}) {
  const item: AdminInterviewItem = {
    interviewId: 9000 + adminInterviews.length + 1,
    studentCode: payload.studentCode,
    studentName: payload.studentName,
    organizationName: payload.organizationName,
    startsAt: payload.startsAt,
    endsAt: payload.endsAt,
    meetUrl: payload.meetUrl,
    fapConflictChecked: true,
    status: 'PROPOSED',
  }
  adminInterviews.unshift(item)
  return item
}
