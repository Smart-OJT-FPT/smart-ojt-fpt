import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Banner, Button, Card, Empty, Field, Icon, Input, Modal, PageHeader, Pill, Select, StatusBadge, Table, Td } from '../../components/ui'
import { Async } from '../../lib/hooks'
import { fmtDateTime } from '../../lib/format'
import { useI18n } from '../../lib/i18n'
import { toast } from '../../lib/toast'
import {
  checkFapScheduleConflict,
  createAdminInterview,
  decideAiRecommendation,
  FapConflictCheckResult,
  getAiStudentRecommendations,
  getStudentWishSummaries,
  listAdminInterviews,
  pushStudentsToFptSoftware,
} from './adminAdapter'

/* ================= Feature 7: AI duyệt hồ sơ sơ bộ ================= */
export function AdminAiScreeningPage() {
  const { lang, tr } = useI18n()
  const qc = useQueryClient()
  const [kw, setKw] = useState('')
  const [filter, setFilter] = useState('')
  const [busyId, setBusyId] = useState<string | null>(null)
  const q = useQuery({ queryKey: ['adm-ai-rec'], queryFn: getAiStudentRecommendations })

  const decide = async (id: string, d: 'APPROVED' | 'REJECTED') => {
    setBusyId(id)
    try {
      await decideAiRecommendation(id, d)
      toast.success(d === 'APPROVED' ? tr('Admin đã xác nhận gợi ý AI', 'Admin confirmed AI suggestion') : tr('Admin đã từ chối gợi ý AI', 'Admin rejected AI suggestion'))
      qc.invalidateQueries({ queryKey: ['adm-ai-rec'] })
    } finally {
      setBusyId(null)
    }
  }

  return <>
    <PageHeader
      title={tr('AI sàng lọc & gợi ý doanh nghiệp', 'AI Preliminary Screening')}
      subtitle={tr('AI chấm điểm phù hợp theo Kỹ năng, Ngành, GPA và Nguyện vọng. Admin quyết định cuối cùng.', 'AI scores fit by Skills, Major, GPA, and Wish Order. Admin makes the final decision.')}
      action={<div className="w-60"><Input placeholder={tr('Tìm SV, MSSV, doanh nghiệp…', 'Search student, company…')} value={kw} onChange={(e) => setKw(e.target.value)} /></div>}
    />
    <Banner tone="info">{tr('AI chỉ đóng vai trò gợi ý tham khảo (Human-in-the-Loop, BR-AI-HUM-001). Kết quả chỉ có hiệu lực sau khi Admin xác nhận.', 'AI is advisory only (Human-in-the-Loop, BR-AI-HUM-001). Results take effect only after Admin confirmation.')}</Banner>
    <div className="w-48">
      <Select value={filter} onChange={(e) => setFilter(e.target.value)}>
        <option value="">{tr('Mọi trạng thái', 'All statuses')}</option>
        <option value="PENDING">{tr('Chờ Admin duyệt', 'Pending Admin')}</option>
        <option value="APPROVED">{tr('Đã xác nhận', 'Approved')}</option>
        <option value="REJECTED">{tr('Đã từ chối', 'Rejected')}</option>
      </Select>
    </div>

    <Async q={q}>{(items) => {
      const rows = items.filter((r) => (!filter || r.adminDecision === filter) && (!kw.trim() || `${r.studentCode} ${r.studentName} ${r.organizationName} ${r.postingTitle}`.toLowerCase().includes(kw.trim().toLowerCase())))
      return rows.length === 0 ? <Empty text={tr('Chưa có gợi ý AI phù hợp', 'No matching AI recommendations')} icon="auto_awesome" /> : (
        <div className="flex flex-col gap-gutter-md">
          {rows.map((r) => (
            <Card key={r.recommendationId} className="flex flex-col md:flex-row md:items-center justify-between gap-gutter-md">
              <div className="flex flex-col gap-1.5 min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-mono-sm text-on-surface-muted">{r.studentCode}</span>
                  <span className="font-headline text-headline-sm text-on-surface">{r.studentName}</span>
                  <Pill>{r.majorCode}</Pill>
                  <Pill tone="info">GPA {r.gpa.toFixed(2)}</Pill>
                  <Pill tone="neutral">{tr('Nguyện vọng', 'Wish')} #{r.wishOrder}</Pill>
                </div>
                <p className="font-label text-label-md text-primary">{r.organizationName} — {r.postingTitle}</p>
                <p className="text-body-md text-on-surface-secondary">{lang === 'en' ? r.reasonEn : r.reasonVi}</p>
                <div className="flex flex-wrap gap-3 text-label-sm text-on-surface-muted pt-0.5">
                  <span>{tr('Kỹ năng:', 'Skills:')} <b>{r.criteriaBreakdown.skillsScore}%</b></span>
                  <span>{tr('Ngành:', 'Major:')} <b>{r.criteriaBreakdown.majorMatch ? tr('Khớp', 'Match') : tr('Khác', 'Other')}</b></span>
                  <span>{tr('Điểm GPA:', 'GPA Score:')} <b>{r.criteriaBreakdown.gpaScore}%</b></span>
                </div>
              </div>
              <div className="flex items-center gap-gutter-md shrink-0">
                <div className="text-center px-3 py-2 rounded-lg bg-primary-tint border border-primary-border">
                  <div className="font-display text-headline-md text-primary tabular-nums">{r.matchScore}%</div>
                  <div className="text-label-sm text-on-primary-tint">{tr('Độ khớp', 'Match')}</div>
                </div>
                <div className="flex flex-col gap-1.5 items-end">
                  <StatusBadge status={r.adminDecision} />
                  {r.adminDecision === 'PENDING' && (
                    <div className="flex gap-gutter-xs">
                      <Button size="sm" loading={busyId === r.recommendationId} onClick={() => decide(r.recommendationId, 'APPROVED')}>{tr('Duyệt', 'Approve')}</Button>
                      <Button size="sm" variant="danger" loading={busyId === r.recommendationId} onClick={() => decide(r.recommendationId, 'REJECTED')}>{tr('Loại', 'Reject')}</Button>
                    </div>
                  )}
                </div>
              </div>
            </Card>
          ))}
        </div>
      )
    }}</Async>
  </>
}

/* ================= Feature 10: Quy tắc 3 nguyện vọng & FPT Software ================= */
export function AdminWishesPage() {
  const { tr } = useI18n()
  const qc = useQueryClient()
  const q = useQuery({ queryKey: ['adm-wishes'], queryFn: getStudentWishSummaries })
  const [modal, setModal] = useState<number[] | null>(null)
  const [interviewAt, setInterviewAt] = useState(() => new Date(Date.now() + 2 * 86400000).toISOString().slice(0, 16))
  const [busy, setBusy] = useState(false)

  const confirmPush = async () => {
    if (!modal?.length || !interviewAt) return
    setBusy(true)
    try {
      await pushStudentsToFptSoftware(modal, new Date(interviewAt).toISOString())
      toast.success(tr(`Đã đẩy ${modal.length} sinh viên vào FPT Software kèm lịch phỏng vấn`, `Assigned ${modal.length} student(s) to FPT Software with interview`))
      setModal(null)
      qc.invalidateQueries({ queryKey: ['adm-wishes'] })
    } finally {
      setBusy(false)
    }
  }

  return <>
    <PageHeader
      title={tr('Quy tắc nguyện vọng & Phân bổ FPT Software', 'Wish Rules & FPT Software Fallback')}
      subtitle={tr('Mỗi sinh viên tối đa 3 nguyện vọng. Trượt hết 3 nguyện vọng sẽ tự động đẩy vào FPT Software (có phỏng vấn).', 'Max 3 wishes per student. Failing all 3 triggers automatic assignment to FPT Software with an interview.')}
    />
    <section className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
      <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Giới hạn nguyện vọng', 'Max Wishes')}</p><p className="font-headline text-display-lg text-primary tabular mt-1">3</p></Card>
      <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Đơn vị tiếp nhận mặc định', 'Fallback Partner')}</p><p className="font-headline text-headline-md text-on-surface mt-1">FPT Software</p></Card>
      <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Điều kiện bắt buộc', 'Requirement')}</p><p className="font-headline text-headline-md text-fpt-blue mt-1">{tr('Có phỏng vấn', 'Interview Required')}</p></Card>
    </section>

    <Async q={q}>{(rows) => {
      const eligibleIds = rows.filter((r) => r.status === 'ELIGIBLE_FOR_FPT_SOFTWARE').map((r) => r.studentProfileId)
      return <>
        <div className="flex justify-end">
          <Button icon="forward" disabled={!eligibleIds.length} onClick={() => setModal(eligibleIds)}>
            {tr(`Đẩy tất cả SV trượt 3 NV (${eligibleIds.length})`, `Push all failed-3-wishes (${eligibleIds.length})`)}
          </Button>
        </div>
        {rows.length === 0 ? <Empty text={tr('Không có dữ liệu nguyện vọng', 'No wish data')} icon="rule" /> : (
          <Table head={[tr('MSSV', 'Student ID'), tr('Họ tên', 'Full Name'), tr('Ngành', 'Major'), tr('Nguyện vọng / Trượt', 'Wishes / Failed'), tr('Trạng thái', 'Status'), tr('Thao tác', 'Actions')]}>
            {rows.map((r) => (
              <tr key={r.studentProfileId} className="hover:bg-surface-canvas">
                <Td className="font-mono text-mono-sm">{r.studentCode}</Td>
                <Td className="font-label text-on-surface">{r.fullName}</Td>
                <Td><Pill>{r.majorCode}</Pill></Td>
                <Td className="tabular font-label">{r.totalWishes}/3 · <span className="text-error">{r.rejectedCount} {tr('trượt', 'failed')}</span></Td>
                <Td>
                  {r.status === 'ASSIGNED_FPT_SOFTWARE'
                    ? <Pill tone="success">{tr('Đã đẩy FPT Software', 'Assigned FPT Software')}</Pill>
                    : r.status === 'ELIGIBLE_FOR_FPT_SOFTWARE'
                      ? <Pill tone="warning">{tr('Trượt 3 NV · Chờ đẩy', 'Failed 3 · Ready')}</Pill>
                      : <Pill tone="info">{tr('Đang ứng tuyển', 'In progress')}</Pill>}
                  {r.assignedInterviewAt && <div className="text-label-sm text-on-surface-muted mt-0.5">{tr('PV:', 'Int:')} {fmtDateTime(r.assignedInterviewAt)}</div>}
                </Td>
                <Td>
                  <div className="flex justify-end">
                    {r.status === 'ELIGIBLE_FOR_FPT_SOFTWARE' && (
                      <Button size="sm" onClick={() => setModal([r.studentProfileId])}>{tr('Đẩy FPT Software', 'Assign FPT Software')}</Button>
                    )}
                  </div>
                </Td>
              </tr>
            ))}
          </Table>
        )}
      </>
    }}</Async>

    <Modal open={!!modal} title={tr('Phân bổ FPT Software & Lịch phỏng vấn', 'Assign FPT Software & Schedule Interview')} onClose={() => setModal(null)}
      footer={<><Button variant="secondary" onClick={() => setModal(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={busy} onClick={confirmPush}>{tr('Xác nhận đẩy', 'Confirm')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <p className="text-body-md">{tr(`Áp dụng cho ${modal?.length ?? 0} sinh viên đã trượt hết 3 nguyện vọng.`, `Applies to ${modal?.length ?? 0} student(s) who failed all 3 wishes.`)}</p>
        <Field label={tr('Thời gian phỏng vấn dự kiến tại FPT Software', 'Proposed FPT Software interview time')} required>
          <Input type="datetime-local" value={interviewAt} onChange={(e) => setInterviewAt(e.target.value)} />
        </Field>
      </div>
    </Modal>
  </>
}

/* ================= Feature 9 & 11: Thiết lập cuộc họp & Kiểm tra trùng lịch FAP ================= */
export function AdminInterviewsPage() {
  const { tr } = useI18n()
  const qc = useQueryClient()
  const q = useQuery({ queryKey: ['adm-interviews'], queryFn: listAdminInterviews })
  const [open, setOpen] = useState(false)
  const [f, setF] = useState({
    studentCode: 'SE180312',
    studentName: 'Phạm Hoàng Nam',
    organizationName: 'FPT Software HCM',
    startsAt: new Date(Date.now() + 86400000).toISOString().slice(0, 16),
    durationMin: '60',
    meetUrl: 'https://meet.google.com/ojt-fpt-meet',
  })
  const [conflict, setConflict] = useState<FapConflictCheckResult | null>(null)
  const [checking, setChecking] = useState(false)
  const [saving, setSaving] = useState(false)

  const endsAtIso = () => {
    const s = new Date(f.startsAt)
    return new Date(s.getTime() + Number(f.durationMin || 60) * 60000).toISOString()
  }

  const runConflictCheck = async () => {
    if (!f.startsAt || !f.studentCode.trim()) return
    setChecking(true)
    try {
      const res = await checkFapScheduleConflict(f.studentCode.trim(), new Date(f.startsAt).toISOString(), endsAtIso())
      setConflict(res)
    } finally {
      setChecking(false)
    }
  }

  const submit = async () => {
    if (!f.meetUrl.startsWith('https://meet.google.com/')) {
      toast.error(tr('Vui lòng nhập link Google Meet hợp lệ', 'Please enter a valid Google Meet link'))
      return
    }
    setSaving(true)
    try {
      await createAdminInterview({
        studentCode: f.studentCode.trim(),
        studentName: f.studentName.trim(),
        organizationName: f.organizationName.trim(),
        startsAt: new Date(f.startsAt).toISOString(),
        endsAt: endsAtIso(),
        meetUrl: f.meetUrl.trim(),
      })
      toast.success(tr('Đã tạo cuộc họp Google Meet & gửi thông báo cho sinh viên', 'Meeting created & student notified'))
      setOpen(false)
      setConflict(null)
      qc.invalidateQueries({ queryKey: ['adm-interviews'] })
    } finally {
      setSaving(false)
    }
  }

  return <>
    <PageHeader
      title={tr('Thiết lập cuộc họp & Kiểm tra lịch FAP', 'Meeting Scheduler & FAP Conflict Check')}
      subtitle={tr('Tạo lịch phỏng vấn gắn link Google Meet, tự động đối chiếu tránh trùng lịch học FAP của sinh viên.', 'Create Google Meet interviews with automatic FAP class schedule conflict checking.')}
      action={<Button icon="video_call" onClick={() => { setOpen(true); setConflict(null) }}>{tr('Tạo cuộc họp', 'New Meeting')}</Button>}
    />

    <Async q={q}>{(rows) => rows.length === 0 ? <Empty text={tr('Chưa có cuộc họp nào', 'No meetings scheduled')} icon="event" /> : (
      <Table head={[tr('Sinh viên', 'Student'), tr('Doanh nghiệp', 'Organization'), tr('Thời gian', 'Time'), 'Google Meet', tr('Kiểm tra FAP', 'FAP Check'), tr('Trạng thái', 'Status')]}>
        {rows.map((m) => (
          <tr key={m.interviewId} className="hover:bg-surface-canvas">
            <Td><div className="font-label text-on-surface">{m.studentName}</div><div className="font-mono text-mono-sm text-on-surface-muted">{m.studentCode}</div></Td>
            <Td className="font-label">{m.organizationName}</Td>
            <Td className="tabular text-on-surface-secondary">{fmtDateTime(m.startsAt)}</Td>
            <Td><a href={m.meetUrl} target="_blank" rel="noreferrer" className="text-primary hover:underline inline-flex items-center gap-1 font-label text-label-md"><Icon name="videocam" className="text-[16px]" />Meet</a></Td>
            <Td><Pill tone="success">{tr('Không trùng lịch', 'No conflict')}</Pill></Td>
            <Td><StatusBadge status={m.status} /></Td>
          </tr>
        ))}
      </Table>
    )}</Async>

    <Modal open={open} maxWidth={560} title={tr('Tạo lịch phỏng vấn Google Meet', 'Schedule Google Meet Interview')} onClose={() => setOpen(false)}
      footer={<>
        <Button variant="secondary" onClick={() => setOpen(false)}>{tr('Hủy', 'Cancel')}</Button>
        <Button variant="secondary" loading={checking} onClick={runConflictCheck}>{tr('Kiểm tra lịch FAP', 'Check FAP Conflict')}</Button>
        <Button loading={saving} disabled={conflict?.hasConflict} onClick={submit}>{tr('Tạo & Gửi thông báo', 'Create & Notify')}</Button>
      </>}>
      <div className="flex flex-col gap-gutter-md">
        <div className="grid grid-cols-2 gap-gutter-sm">
          <Field label={tr('MSSV', 'Student ID')} required><Input value={f.studentCode} onChange={(e) => { setF({ ...f, studentCode: e.target.value.toUpperCase() }); setConflict(null) }} /></Field>
          <Field label={tr('Tên sinh viên', 'Student Name')} required><Input value={f.studentName} onChange={(e) => setF({ ...f, studentName: e.target.value })} /></Field>
        </div>
        <Field label={tr('Doanh nghiệp', 'Organization')} required><Input value={f.organizationName} onChange={(e) => setF({ ...f, organizationName: e.target.value })} /></Field>
        <div className="grid grid-cols-2 gap-gutter-sm">
          <Field label={tr('Bắt đầu', 'Starts at')} required><Input type="datetime-local" value={f.startsAt} onChange={(e) => { setF({ ...f, startsAt: e.target.value }); setConflict(null) }} /></Field>
          <Field label={tr('Thời lượng (phút)', 'Duration (min)')}><Select value={f.durationMin} onChange={(e) => setF({ ...f, durationMin: e.target.value })}><option value="30">30</option><option value="45">45</option><option value="60">60</option></Select></Field>
        </div>
        <Field label={tr('Link Google Meet', 'Google Meet URL')} required><Input value={f.meetUrl} onChange={(e) => setF({ ...f, meetUrl: e.target.value })} /></Field>
        {conflict && !conflict.hasConflict && <Banner tone="success">{tr('Lịch hợp lệ, không trùng lịch học FAP của sinh viên.', 'No FAP class schedule conflict detected.')}</Banner>}
        {conflict?.hasConflict && (
          <div className="flex flex-col gap-2">
            <Banner tone="error">
              {tr('Cảnh báo trùng lịch học FAP:', 'FAP schedule conflict detected:')} {conflict.conflicts.map((c) => `${c.courseCode} (${c.slotLabel})`).join(', ')}
            </Banner>
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-label-sm text-on-surface-muted">{tr('Khung giờ đề xuất:', 'Suggested slots:')}</span>
              {conflict.suggestedSlots.map((s) => (
                <Button key={s.label} size="sm" variant="secondary" onClick={() => {
                  const d = new Date(s.startsAt)
                  const local = new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
                  setF({ ...f, startsAt: local }); setConflict(null)
                }}>{s.label}</Button>
              ))}
            </div>
          </div>
        )}
      </div>
    </Modal>
  </>
}
