import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Banner, Button, Card, Chip, Empty, Field, Icon, Input, Modal, PageHeader, Pagination, PdfViewer, Pill, Select, StatusBadge, Table, Td, Textarea } from '../../components/ui'
import { Async, useAct } from '../../lib/hooks'
import { get, itemsOf, Paged, patch } from '../../lib/api'
import { fmtDate, fmtDateTime } from '../../lib/format'
import { useI18n } from '../../lib/i18n'
import { toast } from '../../lib/toast'
import {
  applyStudentStatusOverride,
  decideStudentEnrollment,
  enrichPostingQuotaStats,
  getAdminStudentDetail,
  ProposalAiReviewResult,
  reviewProposalWithAi,
  StudentDetailAdapter,
} from './adminAdapter'

/* ================= Feature 1: Duyệt sinh viên ================= */
const STU_TABS: [string, string, string][] = [
  ['', 'Tất cả', 'All'],
  ['ELIGIBLE', 'Đủ ĐK / Đã duyệt', 'Eligible'],
  ['ACTIVE', 'Đang ứng tuyển', 'Active'],
  ['PLACED', 'Đã chốt vị trí', 'Placed'],
  ['AWAITING_ASSIGNMENT', 'Chờ phân bổ', 'Awaiting'],
  ['INELIGIBLE', 'Từ chối / Không ĐK', 'Ineligible'],
]

export function AdminStudentsPage() {
  const { tr } = useI18n()
  const qc = useQueryClient()
  const terms = useQuery({ queryKey: ['adm-terms-all'], queryFn: () => get<Paged<any>>('/admin/terms', { pageSize: 100 }) })
  const currentTerm = terms.data?.items?.find((t: any) => t.isCurrent) ?? terms.data?.items?.[0]
  const [termId, setTermId] = useState('')
  const activeTermId = termId || (currentTerm?.termId ? String(currentTerm.termId) : '')

  const majors = useQuery({ queryKey: ['majors-filter'], queryFn: () => get<any>('/catalogs/majors') })
  const [page, setPage] = useState(1)
  const [status, setStatus] = useState('')
  const [majorId, setMajorId] = useState('')
  const [kw, setKw] = useState('')

  const q = useQuery({
    queryKey: ['adm-students', activeTermId, page, status, majorId, kw],
    enabled: !!activeTermId,
    queryFn: () => get<Paged<any>>(`/admin/terms/${activeTermId}/enrollments`, {
      page, pageSize: 15, status: status || undefined, majorId: majorId || undefined, keyword: kw || undefined,
    }),
  })

  const [detail, setDetail] = useState<StudentDetailAdapter | null>(null)
  const [rej, setRej] = useState<any>(null)
  const [reason, setReason] = useState('')
  const [busyId, setBusyId] = useState<number | null>(null)

  const openDetail = async (row: any) => {
    const d = await getAdminStudentDetail(row)
    setDetail(d)
  }

  const handleDecision = async (row: any, decision: 'APPROVE' | 'REJECT', note?: string) => {
    setBusyId(row.termEnrollmentId)
    try {
      await decideStudentEnrollment(row.termEnrollmentId, decision, note)
      toast.success(decision === 'APPROVE'
        ? tr('Đã duyệt hồ sơ sinh viên', 'Student profile approved')
        : tr('Đã từ chối hồ sơ sinh viên', 'Student profile rejected'))
      setRej(null)
      setReason('')
      setDetail(null)
      qc.invalidateQueries({ queryKey: ['adm-students'] })
    } finally {
      setBusyId(null)
    }
  }

  return <>
    <PageHeader
      title={tr('Duyệt hồ sơ sinh viên', 'Student Approvals')}
      subtitle={tr('Kiểm tra hồ sơ đăng ký OJT, xem chi tiết CV và duyệt hoặc từ chối sinh viên.', 'Review student OJT registrations, inspect profiles/CVs, and approve or reject.')}
      action={
        <div className="w-44">
          <Select value={activeTermId} onChange={(e) => { setTermId(e.target.value); setPage(1) }}>
            {(terms.data?.items ?? []).map((t: any) => (
              <option key={t.termId} value={t.termId}>{t.termCode}{t.isCurrent ? ` (${tr('Hiện tại', 'Current')})` : ''}</option>
            ))}
          </Select>
        </div>
      }
    />

    <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
      <div className="flex flex-wrap gap-2">
        {STU_TABS.map(([v, viLbl, enLbl]) => (
          <button key={v} type="button" onClick={() => { setStatus(v); setPage(1) }}
            className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors ${status === v ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
            {tr(viLbl, enLbl)}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap gap-gutter-sm">
        <div className="w-56"><Input placeholder={tr('Tìm MSSV, họ tên, email…', 'Search ID, name, email…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>
        <div className="w-40">
          <Select value={majorId} onChange={(e) => { setMajorId(e.target.value); setPage(1) }}>
            <option value="">{tr('Mọi ngành', 'All majors')}</option>
            {itemsOf<any>(majors.data).map((m: any) => <option key={m.itemId ?? m.id} value={m.itemId ?? m.id}>{m.code}</option>)}
          </Select>
        </div>
      </div>
    </div>

    {!activeTermId ? <Empty text={tr('Chưa có kỳ OJT nào', 'No OJT term found')} icon="event" /> : (
      <Async q={q}>{(d) => {
        const rows = (d.items ?? []).map(applyStudentStatusOverride)
        return rows.length === 0 ? <Empty text={tr('Không có sinh viên phù hợp', 'No matching students')} icon="groups" /> : <>
          <Table head={[tr('MSSV', 'Student ID'), tr('Họ tên & Email', 'Name & Email'), tr('Ngành', 'Major'), tr('Tiêu chí ĐK', 'Criteria'), tr('Trạng thái', 'Status'), tr('Ghi chú', 'Note'), tr('Thao tác', 'Actions')]}>
            {rows.map((s: any) => (
              <tr key={s.termEnrollmentId} className="hover:bg-surface-canvas cursor-pointer" onClick={() => openDetail(s)}>
                <Td className="font-mono text-mono-sm">{s.studentCode}</Td>
                <Td>
                  <div className="font-label text-on-surface">{s.fullName}</div>
                  <div className="text-label-sm text-on-surface-muted font-normal">{s.email}</div>
                </Td>
                <Td><Pill>{s.majorCode}</Pill></Td>
                <Td>
                  <div className="flex flex-wrap gap-1">
                    <Pill tone={s.tuitionPaid !== false ? 'success' : 'error'}>{s.tuitionPaid !== false ? tr('Học phí ✓', 'Tuition ✓') : tr('Nợ HP ✗', 'Unpaid ✗')}</Pill>
                    <Pill tone={(s.creditPercent ?? 95) >= 90 ? 'success' : 'error'}>{tr('TC', 'Cr')} {s.creditPercent ?? 95}%</Pill>
                  </div>
                </Td>
                <Td><StatusBadge status={s.enrollmentStatus} /></Td>
                <Td className="text-label-sm text-on-surface-muted max-w-[200px] truncate">{s.eligibilityNote ?? '—'}</Td>
                <Td>
                  <div className="flex gap-gutter-xs justify-end" onClick={(e) => e.stopPropagation()}>
                    <Button size="sm" variant="secondary" onClick={() => openDetail(s)}>{tr('Chi tiết', 'Detail')}</Button>
                    {s.enrollmentStatus === 'INELIGIBLE' && (
                      <Button size="sm" loading={busyId === s.termEnrollmentId} onClick={() => handleDecision(s, 'APPROVE')}>{tr('Duyệt lại', 'Approve')}</Button>
                    )}
                    {s.enrollmentStatus === 'ELIGIBLE' && (
                      <Button size="sm" variant="danger" onClick={() => { setRej(s); setReason('') }}>{tr('Từ chối', 'Reject')}</Button>
                    )}
                  </div>
                </Td>
              </tr>
            ))}
          </Table>
          <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} />
        </>
      }}</Async>
    )}

    <Modal open={!!detail} maxWidth={560} title={`${tr('Hồ sơ sinh viên:', 'Student Profile:')} ${detail?.fullName ?? ''}`} onClose={() => setDetail(null)}
      footer={detail ? <>
        <Button variant="secondary" onClick={() => setDetail(null)}>{tr('Đóng', 'Close')}</Button>
        {detail.enrollmentStatus === 'ELIGIBLE' && <Button variant="danger" onClick={() => { setRej(detail); setReason('') }}>{tr('Từ chối', 'Reject')}</Button>}
        {detail.enrollmentStatus === 'INELIGIBLE' && <Button loading={busyId === detail.termEnrollmentId} onClick={() => handleDecision(detail, 'APPROVE')}>{tr('Duyệt lại hồ sơ', 'Re-approve')}</Button>}
      </> : undefined}>
      {detail && (
        <div className="flex flex-col gap-gutter-md">
          <div className="grid grid-cols-2 gap-gutter-sm bg-surface-subtle rounded-md p-gutter-md">
            <div><span className="text-label-sm text-on-surface-muted">{tr('MSSV', 'Student ID')}</span><p className="font-mono text-mono-sm font-label">{detail.studentCode}</p></div>
            <div><span className="text-label-sm text-on-surface-muted">{tr('Trạng thái', 'Status')}</span><div className="mt-0.5"><StatusBadge status={detail.enrollmentStatus} /></div></div>
            <div><span className="text-label-sm text-on-surface-muted">{tr('Ngành', 'Major')}</span><p className="font-label">{detail.majorCode}</p></div>
            <div><span className="text-label-sm text-on-surface-muted">GPA</span><p className="font-label tabular">{detail.gpaValue ?? '—'}</p></div>
            <div className="col-span-2"><span className="text-label-sm text-on-surface-muted">Email</span><p className="font-mono text-mono-sm">{detail.email}</p></div>
          </div>
          <div className="border border-border-hairline rounded-md p-gutter-sm flex flex-col gap-1.5">
            <p className="font-label text-label-sm text-on-surface-muted">{tr('Tiêu chí đủ điều kiện OJT (BR-POL-ELG-001)', 'OJT Eligibility Criteria')}</p>
            <div className="flex flex-wrap gap-2">
              <Pill tone={detail.tuitionPaid !== false ? 'success' : 'error'}>{detail.tuitionPaid !== false ? tr('Đã nộp học phí ✓', 'Tuition Paid ✓') : tr('Chưa nộp học phí ✗', 'Tuition Unpaid ✗')}</Pill>
              <Pill tone={(detail.creditPercent ?? 95) >= 90 ? 'success' : 'error'}>{tr('Tín chỉ:', 'Credits:')} {detail.creditPercent ?? 95}% {(detail.creditPercent ?? 95) >= 90 ? '(≥90% ✓)' : '(<90% ✗)'}</Pill>
              <Pill tone={detail.hasAttendedOrientation !== false ? 'success' : 'warning'}>{detail.hasAttendedOrientation !== false ? 'Orientation ✓' : 'Orientation ✗'}</Pill>
            </div>
          </div>
          {!!detail.skills.length && (
            <div>
              <p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Kỹ năng', 'Skills')}</p>
              <div className="flex flex-wrap gap-1">{detail.skills.map((sk) => <Chip key={sk}>{sk}</Chip>)}</div>
            </div>
          )}
          <div className="flex items-center justify-between border border-border-hairline rounded p-gutter-sm">
            <div className="flex items-center gap-2 min-w-0">
              <Icon name="description" className="text-primary" />
              <span className="font-label text-label-md truncate">{detail.cvFileName}</span>
            </div>
            {detail.cvSignedUrl
              ? <a href={detail.cvSignedUrl} target="_blank" rel="noreferrer"><Button size="sm" variant="secondary">{tr('Xem CV', 'View CV')}</Button></a>
              : <span className="text-label-sm text-on-surface-muted">{tr('Chờ API Signed URL', 'Pending Signed URL API')}</span>}
          </div>
          {detail.eligibilityNote && <Banner tone="info">{detail.eligibilityNote}</Banner>}
        </div>
      )}
    </Modal>

    <Modal open={!!rej} title={`${tr('Từ chối:', 'Reject:')} ${rej?.fullName ?? ''}`} onClose={() => setRej(null)}
      footer={<><Button variant="secondary" onClick={() => setRej(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" disabled={reason.trim().length < 5} loading={busyId === rej?.termEnrollmentId} onClick={() => handleDecision(rej, 'REJECT', reason)}>{tr('Xác nhận từ chối', 'Confirm reject')}</Button></>}>
      <Field label={tr('Lý do từ chối (tối thiểu 5 ký tự)', 'Rejection reason (min 5 characters)')} required>
        <Textarea rows={3} value={reason} onChange={(e) => setReason(e.target.value)} />
      </Field>
    </Modal>
  </>
}

/* ================= Feature 3: Duyệt đề xuất doanh nghiệp ================= */
const PROP_TABS: [string, string, string][] = [
  ['SUBMITTED', 'Chờ duyệt', 'Submitted'],
  ['NEED_SUPPLEMENT', 'Cần bổ sung', 'Need Supplement'],
  ['APPROVED_PENDING_HARDCOPY', 'Đã duyệt (Chờ bản cứng)', 'Approved (Hardcopy)'],
  ['COMPLETED', 'Hoàn tất', 'Completed'],
  ['REJECTED', 'Từ chối', 'Rejected'],
  ['', 'Tất cả', 'All'],
]

export function AdminProposalsPage() {
  const { tr } = useI18n()
  const [page, setPage] = useState(1)
  const [status, setStatus] = useState('SUBMITTED')
  const [kw, setKw] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [modal, setModal] = useState<{ item: any; decision: 'APPROVE' | 'REJECT' | 'NEED_SUPPLEMENT' | 'CONFIRM_HARDCOPY' } | null>(null)
  const [note, setNote] = useState('')
  const [aiReview, setAiReview] = useState<ProposalAiReviewResult | null>(null)
  const [aiLoading, setAiLoading] = useState(false)
  const [pdfDoc, setPdfDoc] = useState<{ title: string; url: string } | null>(null)

  const runAiReview = async (proposalId: number) => {
    setAiLoading(true)
    try {
      const res = await reviewProposalWithAi(proposalId)
      setAiReview(res)
    } catch {
      toast.error(tr('Không thể chạy AI thẩm định lúc này', 'Unable to run AI review right now'))
    } finally {
      setAiLoading(false)
    }
  }

  const q = useQuery({
    queryKey: ['adm-proposals', page, status, kw],
    queryFn: () => get<Paged<any>>('/admin/proposals', { page, pageSize: 15, status: status || undefined, keyword: kw || undefined }),
  })

  const detailQ = useQuery({
    queryKey: ['adm-proposal-detail', selectedId],
    enabled: !!selectedId,
    staleTime: 0,
    queryFn: () => get<any>(`/proposals/${selectedId}`),
  })

  const decide = useAct(
    (v: { id: number; decision: string; reviewNote?: string }) =>
      patch(`/admin/proposals/${v.id}/decision`, { decision: v.decision, reviewNote: v.reviewNote?.trim() || null }),
    {
      ok: tr('Đã cập nhật đề xuất & gửi thông báo cho sinh viên', 'Proposal updated & student notified'),
      invalidate: [['adm-proposals'], ['adm-proposal-detail'], ['adm-props-pend-count']],
      onDone: () => { setModal(null); setNote('') },
    },
  )

  const openDoc = async (proposalId: number, documentId: number, fileName: string) => {
    try {
      const d = await get<{ signedUrl: string }>(`/proposals/${proposalId}/documents/${documentId}/signed-url`)
      if (d?.signedUrl) setPdfDoc({ title: fileName, url: d.signedUrl })
    } catch {
      toast.error(tr('Không mở được tài liệu', 'Unable to open document'))
    }
  }

  return <>
    <PageHeader
      title={tr('Duyệt đề xuất doanh nghiệp', 'Enterprise Proposal Approvals')}
      subtitle={tr('Thẩm định doanh nghiệp do sinh viên tự đề xuất và gửi kết quả thông báo tự động.', 'Review student-proposed enterprises and notify students automatically.')}
      action={<div className="w-60"><Input placeholder={tr('Tìm công ty, MSSV, SV…', 'Search company, student…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>}
    />

    <div className="flex flex-wrap gap-2">
      {PROP_TABS.map(([v, viLbl, enLbl]) => (
        <button key={v} type="button" onClick={() => { setStatus(v); setPage(1); setSelectedId(null) }}
          className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors ${status === v ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
          {tr(viLbl, enLbl)}
        </button>
      ))}
    </div>

    <Async q={q}>{(d) => {
      const items: any[] = d.items ?? []
      return items.length === 0 ? <Empty text={tr('Không có đề xuất phù hợp', 'No matching proposals')} icon="domain_add" /> : (
        <div className="flex flex-col gap-gutter-md">
          <Table head={[tr('Sinh viên', 'Student'), tr('Doanh nghiệp & Vị trí', 'Company & Role'), tr('Ngày nộp', 'Submitted'), tr('Trạng thái', 'Status'), tr('Thao tác', 'Actions')]}>
            {items.map((p: any) => (
              <tr key={p.enterpriseProposalId} onClick={() => { setSelectedId(p.enterpriseProposalId); setAiReview(null) }}
                className={`cursor-pointer transition-colors ${selectedId === p.enterpriseProposalId ? 'bg-primary-tint/30' : 'hover:bg-surface-canvas'}`}>
                <Td>
                  <div className="font-label text-on-surface">{p.studentFullName}</div>
                  <div className="font-mono text-mono-sm text-on-surface-muted">{p.studentCode} · {p.majorName ?? p.termCode}</div>
                </Td>
                <Td>
                  <div className="font-label text-on-surface">{p.companyName}</div>
                  <div className="text-label-sm text-on-surface-muted">{p.positionTitle}</div>
                </Td>
                <Td className="tabular text-on-surface-muted whitespace-nowrap">{fmtDate(p.submittedAt ?? p.updatedAt)}</Td>
                <Td className="whitespace-nowrap"><StatusBadge status={p.proposalStatus} /></Td>
                <Td className="whitespace-nowrap">
                  <div className="flex items-center gap-1.5 justify-end flex-nowrap" onClick={(e) => e.stopPropagation()}>
                    <Button size="sm" variant="secondary" onClick={() => { setSelectedId(p.enterpriseProposalId); setAiReview(null) }}>{tr('Xem', 'View')}</Button>
                    {['SUBMITTED', 'NEED_SUPPLEMENT'].includes(p.proposalStatus) && (
                      <>
                        <Button size="sm" onClick={() => { setModal({ item: p, decision: 'APPROVE' }); setNote('') }}>{tr('Duyệt', 'Approve')}</Button>
                        <Button size="sm" variant="danger" onClick={() => { setModal({ item: p, decision: 'REJECT' }); setNote('') }}>{tr('Từ chối', 'Reject')}</Button>
                      </>
                    )}
                    {p.proposalStatus === 'APPROVED_PENDING_HARDCOPY' && (
                      <Button size="sm" variant="blue" onClick={() => { setModal({ item: p, decision: 'CONFIRM_HARDCOPY' }); setNote('') }}>{tr('Nhận bản cứng', 'Confirm Hardcopy')}</Button>
                    )}
                  </div>
                </Td>
              </tr>
            ))}
          </Table>
          <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} />
        </div>
      )
    }}</Async>

    <Modal
      open={!!selectedId}
      maxWidth={960}
      title={tr('Chi tiết đề xuất doanh nghiệp', 'Enterprise Proposal Detail')}
      onClose={() => setSelectedId(null)}
      footer={
        detailQ.data ? (
          <div className="w-full flex flex-wrap items-center justify-between gap-2">
            <span className="text-label-sm text-on-surface-muted">
              {tr('Sẽ gửi thông báo tự động tới sinh viên sau khi xác nhận.', 'Student will be notified automatically upon confirmation.')}
            </span>
            <div className="flex flex-wrap items-center gap-gutter-xs">
              {['SUBMITTED', 'NEED_SUPPLEMENT'].includes(detailQ.data.proposalStatus) && (
                <>
                  <Button size="sm" variant="danger" onClick={() => { setModal({ item: detailQ.data, decision: 'REJECT' }); setNote('') }}>{tr('Từ chối', 'Reject')}</Button>
                  <Button size="sm" variant="secondary" onClick={() => { setModal({ item: detailQ.data, decision: 'NEED_SUPPLEMENT' }); setNote('') }}>{tr('Yêu cầu bổ sung', 'Need Supplement')}</Button>
                  <Button size="sm" onClick={() => { setModal({ item: detailQ.data, decision: 'APPROVE' }); setNote('') }}>{tr('Duyệt', 'Approve')}</Button>
                </>
              )}
              {detailQ.data.proposalStatus === 'APPROVED_PENDING_HARDCOPY' && (
                <Button size="sm" variant="blue" onClick={() => { setModal({ item: detailQ.data, decision: 'CONFIRM_HARDCOPY' }); setNote('') }}>{tr('Nhận bản cứng', 'Confirm Hardcopy')}</Button>
              )}
              <Button size="sm" variant="secondary" onClick={() => setSelectedId(null)}>{tr('Đóng', 'Close')}</Button>
            </div>
          </div>
        ) : (
          <Button size="sm" variant="secondary" onClick={() => setSelectedId(null)}>{tr('Đóng', 'Close')}</Button>
        )
      }
    >
      <Async q={detailQ} rows={3}>{(det) => (
        <div className="grid md:grid-cols-12 gap-gutter-lg items-start max-h-[68vh] overflow-y-auto pr-1 text-body-md">
          <div className="md:col-span-7 min-w-0 flex flex-col gap-gutter-md">
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <p className="font-headline text-headline-sm text-on-surface">{det.companyName}</p>
                <p className="text-on-surface-secondary">{det.positionTitle} · {det.industryField}</p>
              </div>
              <StatusBadge status={det.proposalStatus} />
            </div>

            <div className="bg-surface-subtle rounded p-gutter-sm text-label-md grid grid-cols-1 sm:grid-cols-2 gap-2">
              <span>{tr('Sinh viên:', 'Student:')} <b>{det.studentFullName}</b> ({det.studentCode})</span>
              <span>{tr('Thời lượng:', 'Weekly:')} <b>{det.weeklyHours}h/{tr('tuần', 'wk')}</b></span>
              <span className="sm:col-span-2">{tr('Địa chỉ:', 'Address:')} {det.companyAddress}</span>
              <span className="sm:col-span-2">{tr('Liên hệ:', 'Contact:')} {det.contactName} · {det.contactEmail} · {det.contactPhone}</span>
            </div>

            <div>
              <p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Mô tả công việc', 'Job Description')}</p>
              <p className="whitespace-pre-line bg-surface-subtle/60 rounded p-gutter-sm max-h-44 overflow-y-auto text-on-surface-body">{det.jobDescription}</p>
            </div>

            {!!det.documents?.length && (
              <div>
                <p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Tài liệu đính kèm', 'Attached Documents')}</p>
                <div className="flex flex-col gap-1.5">
                  {det.documents.map((doc: any) => (
                    <button key={doc.proposalDocumentId} type="button" onClick={() => openDoc(det.enterpriseProposalId, doc.proposalDocumentId, doc.originalFileName)}
                      className="flex items-center justify-between gap-2 px-3 py-2 rounded border border-border-hairline hover:bg-surface-subtle text-left">
                      <span className="font-label text-label-md truncate min-w-0 flex-1 flex items-center gap-1.5"><Icon name="picture_as_pdf" className="text-[16px] text-primary shrink-0" /><span className="truncate">{doc.originalFileName}</span></span>
                      <Pill>{doc.documentType}</Pill>
                    </button>
                  ))}
                </div>
              </div>
            )}

            {det.reviewNote && <Banner tone="info">{tr('Ghi chú P. QHDN:', 'Admin note:')} {det.reviewNote}</Banner>}
          </div>

          <div className="md:col-span-5 min-w-0">
            <div className="border border-primary-border bg-primary-tint/25 rounded-md p-gutter-sm flex flex-col gap-2">
              <div className="flex items-center justify-between gap-2">
                <span className="font-label text-label-md text-primary flex items-center gap-1.5">
                  <Icon name="auto_awesome" className="text-[18px]" />
                  {tr('AI Kiểm tra quy chế & ngành học', 'AI Policy & Major Fit Check')}
                </span>
                <Button size="sm" variant="secondary" loading={aiLoading} onClick={() => runAiReview(det.enterpriseProposalId)}>
                  {aiReview?.enterpriseProposalId === det.enterpriseProposalId ? tr('Chạy lại', 'Re-check') : tr('Thẩm định AI', 'Run AI Check')}
                </Button>
              </div>
              {aiReview && aiReview.enterpriseProposalId === det.enterpriseProposalId ? (
                <div className="flex flex-col gap-2 pt-1 text-label-md">
                  <div className="flex items-center justify-between gap-2">
                    <Pill tone={aiReview.verdict === 'RECOMMEND_APPROVE' ? 'success' : aiReview.verdict === 'NOT_RECOMMENDED' ? 'error' : 'warning'}>
                      {aiReview.verdict === 'RECOMMEND_APPROVE'
                        ? tr('Khuyến nghị duyệt', 'Recommend Approve')
                        : aiReview.verdict === 'NOT_RECOMMENDED'
                          ? tr('Cảnh báo không đạt', 'Not Recommended')
                          : tr('Cần xem xét / bổ sung', 'Needs Review')}
                    </Pill>
                    <span className="font-headline text-headline-sm text-primary tabular-nums">{aiReview.score}/100</span>
                  </div>
                  <p className="text-body-md text-on-surface-body">{aiReview.majorFitSummary}</p>
                  <p className="text-label-sm text-on-surface-secondary">{aiReview.summary}</p>
                  <div className="flex flex-col gap-1.5 pt-1 border-t border-border-hairline">
                    {aiReview.policyChecks.map((c, idx) => (
                      <div key={idx} className="flex flex-col gap-0.5 text-label-sm">
                        <span className={c.passed ? 'text-success font-label' : 'text-error font-label'}>
                          {c.passed ? '✓' : '✗'} {c.criterion}
                        </span>
                        <span className="text-on-surface-muted pl-4">{c.detail}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <p className="text-label-sm text-on-surface-muted">
                  {tr('Nhấn "Thẩm định AI" để kiểm tra mức độ phù hợp ngành học và 6 tiêu chí quy chế OJT.', 'Click "Run AI Check" to verify major fit and 6 OJT policy criteria.')}
                </p>
              )}
            </div>
          </div>
        </div>
      )}</Async>
    </Modal>

    <Modal open={!!modal}
      title={modal?.decision === 'APPROVE' ? tr('Duyệt đề xuất doanh nghiệp', 'Approve Enterprise Proposal')
        : modal?.decision === 'NEED_SUPPLEMENT' ? tr('Yêu cầu bổ sung hồ sơ', 'Request Supplement')
          : modal?.decision === 'CONFIRM_HARDCOPY' ? tr('Xác nhận đã nhận bản cứng MOU', 'Confirm MOU Hardcopy')
            : tr('Từ chối đề xuất doanh nghiệp', 'Reject Enterprise Proposal')}
      onClose={() => setModal(null)}
      footer={<>
        <Button variant="secondary" onClick={() => setModal(null)}>{tr('Hủy', 'Cancel')}</Button>
        <Button
          variant={modal?.decision === 'REJECT' ? 'danger' : 'primary'}
          disabled={['REJECT', 'NEED_SUPPLEMENT'].includes(modal?.decision ?? '') && note.trim().length < 5}
          loading={decide.isPending}
          onClick={() => modal && decide.mutate({ id: modal.item.enterpriseProposalId, decision: modal.decision, reviewNote: note })}>
          {tr('Xác nhận', 'Confirm')}
        </Button>
      </>}>
      <div className="flex flex-col gap-gutter-md">
        <p className="text-body-md"><b>{modal?.item?.companyName}</b> — {modal?.item?.studentFullName} ({modal?.item?.studentCode})</p>
        <Field label={tr('Ghi chú gửi sinh viên', 'Review note for student')} required={['REJECT', 'NEED_SUPPLEMENT'].includes(modal?.decision ?? '')}
          hint={tr('Tối thiểu 5 ký tự khi từ chối hoặc yêu cầu bổ sung.', 'Minimum 5 characters when rejecting or requesting supplement.')}>
          <Textarea rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
        </Field>
        <div className="text-label-sm text-on-surface-muted">{fmtDateTime(new Date().toISOString())}</div>
      </div>
    </Modal>
    <Modal open={!!pdfDoc} maxWidth={780} title={pdfDoc?.title ?? tr('Tài liệu đề xuất (PDF)', 'Proposal Document (PDF)')} onClose={() => setPdfDoc(null)}
      footer={pdfDoc ? <><a href={pdfDoc.url} target="_blank" rel="noreferrer"><Button variant="secondary" icon="open_in_new">{tr('Mở tab mới', 'Open in new tab')}</Button></a><Button onClick={() => setPdfDoc(null)}>{tr('Đóng', 'Close')}</Button></> : undefined}>
      <PdfViewer url={pdfDoc?.url} />
    </Modal>
  </>
}

/* ================= Feature 5: Thống kê vị trí tuyển dụng ================= */
export function AdminQuotasPage() {
  const { tr } = useI18n()
  const [page, setPage] = useState(1)
  const [kw, setKw] = useState('')
  const [orgId, setOrgId] = useState('')
  const [availFilter, setAvailFilter] = useState('')
  const overview = useQuery({ queryKey: ['adm-overview'], queryFn: () => get<any>('/admin/statistics/overview') })
  const orgs = useQuery({ queryKey: ['adm-orgs-filter'], queryFn: () => get<Paged<any>>('/admin/organizations', { page: 1, pageSize: 100, status: 'APPROVED' }) })
  const q = useQuery({
    queryKey: ['adm-quotas', page, kw, orgId],
    queryFn: () => get<any>('/admin/job-postings', { page, pageSize: 20, status: 'PUBLISHED', keyword: kw || undefined, organizationId: orgId || undefined }),
  })
  const posStats = overview.data?.postings

  return <>
    <PageHeader
      title={tr('Thống kê vị trí & chỉ tiêu tuyển dụng', 'Recruitment Quota Statistics')}
      subtitle={tr('Theo dõi tổng chỉ tiêu, số lượng đã nhận và chỗ còn lại theo từng doanh nghiệp.', 'Track total quotas, accepted/held slots, and remaining availability per partner.')}
    />

    {posStats && (
      <section className="grid grid-cols-1 sm:grid-cols-3 gap-gutter-md">
        <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Tổng chỉ tiêu (Kỳ hiện tại)', 'Total Quota (Current Term)')}</p><p className="font-headline text-display-lg tabular mt-1">{posStats.totalQuota ?? 0}</p></Card>
        <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Đã nhận / Đang giữ chỗ', 'Accepted / Held Offers')}</p><p className="font-headline text-display-lg text-fpt-blue tabular mt-1">{posStats.heldOffersCount ?? 0}</p></Card>
        <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Còn lại', 'Remaining Slots')}</p><p className="font-headline text-display-lg text-success tabular mt-1">{posStats.remainingQuota ?? 0}</p></Card>
      </section>
    )}

    <div className="flex flex-wrap gap-gutter-sm">
      <div className="w-60"><Input placeholder={tr('Tìm vị trí, doanh nghiệp…', 'Search role, company…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>
      <div className="w-52">
        <Select value={orgId} onChange={(e) => { setOrgId(e.target.value); setPage(1) }}>
          <option value="">{tr('Mọi doanh nghiệp', 'All partners')}</option>
          {itemsOf<any>(orgs.data).map((o: any) => <option key={o.organizationId} value={o.organizationId}>{o.organizationName}</option>)}
        </Select>
      </div>
      <div className="w-44">
        <Select value={availFilter} onChange={(e) => setAvailFilter(e.target.value)}>
          <option value="">{tr('Mọi trạng thái chỗ', 'All availability')}</option>
          <option value="OPEN">{tr('Còn chỗ', 'Available')}</option>
          <option value="FULL">{tr('Đã kín', 'Full')}</option>
        </Select>
      </div>
    </div>

    <Async q={q}>{(d) => {
      const enriched = enrichPostingQuotaStats(d.items ?? []).filter((r) => !availFilter || r.availabilityStatus === availFilter)
      return enriched.length === 0 ? <Empty text={tr('Không có vị trí tuyển dụng phù hợp', 'No matching postings')} icon="analytics" /> : <>
        <Table head={[tr('Doanh nghiệp', 'Organization'), tr('Vị trí tuyển dụng', 'Position'), tr('Tổng chỉ tiêu', 'Total Quota'), tr('Đã nhận', 'Filled'), tr('Còn lại', 'Remaining'), tr('Trạng thái', 'Availability')]}>
          {enriched.map((r) => (
            <tr key={r.postingId} className="hover:bg-surface-canvas">
              <Td className="font-label text-on-surface">{r.organizationName}</Td>
              <Td>
                <div className="font-label text-on-surface-body">{r.postingTitle}</div>
                <div className="text-label-sm text-on-surface-muted">{tr('Hạn:', 'Due:')} {fmtDate(r.deadlineAt)}</div>
              </Td>
              <Td className="tabular font-label">{r.quotaCount}</Td>
              <Td className="tabular font-label text-fpt-blue">{r.heldOffersCount}</Td>
              <Td className="tabular font-label text-on-surface">{r.remainingQuota}</Td>
              <Td>
                {r.availabilityStatus === 'OPEN'
                  ? <Pill tone="success">{tr('Còn chỗ', 'Available')}</Pill>
                  : <Pill tone="error">{tr('Đã kín', 'Full')}</Pill>}
              </Td>
            </tr>
          ))}
        </Table>
        <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} />
      </>
    }}</Async>
  </>
}

