import { getCurrentLang } from './i18n'

export const fmtDate = (s?: string | null) => (s ? new Date(s).toLocaleDateString(getCurrentLang() === 'en' ? 'en-US' : 'vi-VN') : '—')
export const fmtDateTime = (s?: string | null) =>
  s ? new Date(s).toLocaleString(getCurrentLang() === 'en' ? 'en-US' : 'vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit', year: 'numeric' }) : '—'
export const fmtMoney = (n?: number | null) => (n == null ? '—' : n.toLocaleString(getCurrentLang() === 'en' ? 'en-US' : 'vi-VN') + (getCurrentLang() === 'en' ? ' VND' : ' đ'))

/** Màu theo nhóm trạng thái (design_0cb818.md §1.2). */
const OK = ['ACTIVE', 'APPROVED', 'PUBLISHED', 'CONFIRMED', 'ACCEPTED', 'PASSED', 'COMPLETED', 'INDEXED', 'PLACED', 'ELIGIBLE', 'INTERVIEWED_PASSED', 'APPROVED_PENDING_HARDCOPY']
const WARN = ['PENDING', 'PENDING_APPROVAL', 'RESCHEDULE_REQUESTED', 'DRAFT', 'PROPOSED', 'NEED_SUPPLEMENT']
const ERR = ['REJECTED', 'SUSPENDED', 'LOCKED', 'FAILED', 'EXPIRED', 'CANCELLED', 'DECLINED', 'WITHDRAWN', 'VOIDED', 'CLOSED', 'INTERVIEWED_FAILED', 'INELIGIBLE']
export type Tone = 'success' | 'warning' | 'error' | 'info' | 'neutral'
export const toneOf = (s: string): Tone => (OK.includes(s) ? 'success' : WARN.includes(s) ? 'warning' : ERR.includes(s) ? 'error' : s ? 'info' : 'neutral')

export const STATUS_VI: Record<string, string> = {
  SUBMITTED: 'Đã nộp', UNDER_REVIEW: 'Đang xét', SHORTLISTED: 'Vào vòng sau', REJECTED: 'Từ chối', INTERVIEW_SCHEDULED: 'Có lịch PV',
  INTERVIEWED_PASSED: 'Đạt PV', INTERVIEWED_FAILED: 'Không đạt PV', OFFERED: 'Đã nhận lời mời', ACCEPTED: 'Đã chốt', DECLINED: 'Đã từ chối',
  WITHDRAWN: 'Đã rút', VOIDED: 'Vô hiệu', EXPIRED: 'Hết hạn', DRAFT: 'Nháp', PENDING_APPROVAL: 'Chờ duyệt', PUBLISHED: 'Đang mở', CLOSED: 'Đã đóng',
  PENDING: 'Chờ duyệt', APPROVED: 'Đã duyệt', SUSPENDED: 'Tạm ngưng', ACTIVE: 'Hoạt động', LOCKED: 'Đã khóa',
  PROPOSED: 'Đề xuất', CONFIRMED: 'Đã xác nhận', RESCHEDULE_REQUESTED: 'Xin đổi ca', CANCELLED: 'Đã hủy', COMPLETED: 'Hoàn tất',
  PASSED: 'Đạt', FAILED: 'Không đạt', ONSITE: 'Tại văn phòng', REMOTE: 'Từ xa', HYBRID: 'Kết hợp', INDEXED: 'Đã phân tích', PLACED: 'Đã chốt vị trí', ELIGIBLE: 'Đủ điều kiện',
  NEED_SUPPLEMENT: 'Cần bổ sung', APPROVED_PENDING_HARDCOPY: 'Đã duyệt (Chờ bản cứng)',
  INELIGIBLE: 'Không đủ ĐK / Từ chối', AWAITING_ASSIGNMENT: 'Chờ phân bổ', ANSWERED: 'Đã trả lời',
}
export const STATUS_EN: Record<string, string> = {
  SUBMITTED: 'Submitted', UNDER_REVIEW: 'Under review', SHORTLISTED: 'Shortlisted', REJECTED: 'Rejected', INTERVIEW_SCHEDULED: 'Interview scheduled',
  INTERVIEWED_PASSED: 'Interview passed', INTERVIEWED_FAILED: 'Interview failed', OFFERED: 'Offered', ACCEPTED: 'Accepted', DECLINED: 'Declined',
  WITHDRAWN: 'Withdrawn', VOIDED: 'Voided', EXPIRED: 'Expired', DRAFT: 'Draft', PENDING_APPROVAL: 'Pending approval', PUBLISHED: 'Published', CLOSED: 'Closed',
  PENDING: 'Pending', APPROVED: 'Approved', SUSPENDED: 'Suspended', ACTIVE: 'Active', LOCKED: 'Locked',
  PROPOSED: 'Proposed', CONFIRMED: 'Confirmed', RESCHEDULE_REQUESTED: 'Reschedule requested', CANCELLED: 'Cancelled', COMPLETED: 'Completed',
  PASSED: 'Passed', FAILED: 'Failed', ONSITE: 'Onsite', REMOTE: 'Remote', HYBRID: 'Hybrid', INDEXED: 'AI Ready', PLACED: 'Placed', ELIGIBLE: 'Eligible',
  NEED_SUPPLEMENT: 'Supplement required', APPROVED_PENDING_HARDCOPY: 'Approved (Pending hardcopy)',
  INELIGIBLE: 'Ineligible / Rejected', AWAITING_ASSIGNMENT: 'Awaiting assignment', ANSWERED: 'Answered',
}
export const vi = (s?: string | null, lang: 'vi' | 'en' = 'vi') =>
  s ? (lang === 'en' ? STATUS_EN[s] ?? s : STATUS_VI[s] ?? s) : '—'
