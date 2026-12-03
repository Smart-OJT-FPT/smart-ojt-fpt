import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQueries, useQuery } from '@tanstack/react-query'
import { Banner, Button, CountdownTimer, Empty, Field, Icon, Input, Modal, Select, Skeleton, StatusBadge, Table, Td, Textarea } from '../../components/ui'
import { Async, useAct } from '../../lib/hooks'
import { get, itemsOf, post } from '../../lib/api'
import { fmtDate, fmtDateTime, vi } from '../../lib/format'
import { useI18n } from '../../lib/i18n'
import { FilterPills, Heading, Panel, TwoLine } from './components'
import { InterviewModal, OfferModal } from './Applicants'

/** Gom ứng viên theo trạng thái từ mọi tin của đơn vị (dùng cho bộ chọn ở SCR-20/21). */
function useOrgApplicants(statuses: string[], enabled = true) {
  const postings = useQuery({ queryKey: ['org-postings-all'], queryFn: () => get<any>('/organizations/me/job-postings', { page: 1, pageSize: 100 }), enabled })
  const ps = itemsOf<any>(postings.data)
  const lists = useQueries({
    queries: ps.flatMap((p: any) => statuses.map((s) => ({
      queryKey: ['org-applicants', p.postingId, s], enabled: enabled && (p.applicationCount ?? 0) > 0,
      queryFn: () => get<any>(`/job-postings/${p.postingId}/applications`, { status: s, page: 1, pageSize: 50 }),
    }))),
  })
  const rows = ps.flatMap((p: any, pi: number) => statuses.flatMap((_s, si) => itemsOf<any>(lists[pi * statuses.length + si]?.data).map((a: any) => ({ ...a, postingTitle: p.postingTitle, postingId: p.postingId }))))
  return { rows, loading: postings.isLoading || lists.some((l) => l.isLoading) }
}

/** Hộp chọn ứng viên rồi mở bước tiếp theo (đề xuất lịch / gửi offer). */
function CandidatePicker({ title, status, emptyText, onPick, onClose }: { title: string; status: string; emptyText: string; onPick: (applicationId: number) => void; onClose: () => void }) {
  const { tr } = useI18n()
  const { rows, loading } = useOrgApplicants([status])
  const [sel, setSel] = useState('')
  return (
    <Modal open title={title} onClose={onClose} footer={<><Button variant="secondary" onClick={onClose}>{tr('Hủy', 'Cancel')}</Button><Button disabled={!sel} onClick={() => onPick(Number(sel))}>{tr('Tiếp tục', 'Continue')}</Button></>}>
      {loading ? <p className="text-body-md text-on-surface-muted">{tr('Đang tải…', 'Loading…')}</p> : rows.length === 0 ? <Banner tone="info">{emptyText}</Banner> : (
        <Field label={tr('Ứng viên', 'Candidate')} required>
          <Select value={sel} onChange={(e) => setSel(e.target.value)}><option value="">{tr('— Chọn ứng viên —', '— Select candidate —')}</option>
            {rows.map((a: any) => <option key={a.applicationId} value={a.applicationId}>{a.fullName} ({a.studentCode}) · {a.postingTitle}</option>)}</Select>
        </Field>)}
    </Modal>
  )
}

/* ================= SCR-20 Lịch phỏng vấn của đơn vị ================= */
const IV_TABS = ['', 'PROPOSED', 'CONFIRMED', 'RESCHEDULE_REQUESTED', 'COMPLETED', 'CANCELLED']
export function InterviewSchedulePage() {
  const { lang, tr } = useI18n()
  const q = useQuery({ queryKey: ['org-interviews'], queryFn: () => get<any>('/interviews') })
  const [statusFilter, setStatusFilter] = useState('')
  const [res, setRes] = useState<any>(null)
  const [step, setStep] = useState<null | 'pick' | number>(null)
  const [form, setForm] = useState({ result: 'PASSED', scoreValue: '', resultNote: '' })
  const record = useAct(() => post(`/interviews/${res.interviewId}/result`, { result: form.result, scoreValue: form.scoreValue ? Number(form.scoreValue) : undefined, resultNote: form.resultNote }), { ok: tr('Đã ghi kết quả', 'Result recorded'), invalidate: [['org-interviews']], onDone: () => setRes(null) })
  const cancel = useAct((id: number) => post(`/interviews/${id}/cancel`, { reason: tr('Đơn vị hủy ca', 'Cancelled by organization') }), { ok: tr('Đã hủy ca', 'Interview cancelled'), invalidate: [['org-interviews']] })
  return <>
    <Heading title={tr('Lịch phỏng vấn của đơn vị', 'Organization Interview Schedule')} subtitle={tr('Đề xuất ca, kiểm tra trùng lịch 2 chiều và ghi kết quả.', 'Propose slots, check 2-way conflicts, and record results.')} action={<Button icon="add" onClick={() => setStep('pick')}>{tr('Đề xuất ca phỏng vấn', 'Propose interview')}</Button>} />
    <Async q={q}>{(d) => {
      const all = itemsOf<any>(d)
      const count = (s: string) => (s ? all.filter((i: any) => i.interviewStatus === s).length : all.length)
      const items = statusFilter ? all.filter((i: any) => i.interviewStatus === statusFilter) : all
      return <>
        <FilterPills label={tr('Lọc trạng thái phỏng vấn', 'Filter interview status')} value={statusFilter} onChange={setStatusFilter}
          items={IV_TABS.map((s) => ({ id: s, label: `${s ? vi(s, lang) : tr('Tất cả', 'All')} (${count(s)})` }))} />
        {items.length === 0 ? <Empty text={tr('Chưa có ca phỏng vấn', 'No interviews scheduled')} icon="event" /> : (
          <Table head={[tr('Ứng viên & Vị trí', 'Candidate & Position'), tr('Vòng', 'Round'), tr('Thời gian', 'Time'), tr('Hình thức & Hội đồng', 'Format & Panel'), tr('Trạng thái', 'Status'), tr('Kết quả', 'Result'), tr('Thao tác', 'Actions')]}>{items.map((i: any) => (
            <tr key={i.interviewId} className="hover:bg-surface-canvas">
              <Td className="max-w-[280px]"><TwoLine to={`/recruiter/applications/${i.applicationId}`} title={i.studentName ?? i.postingTitle} sub={i.studentName ? i.postingTitle : undefined} /></Td>
              <Td className="text-on-surface-secondary whitespace-nowrap">{tr('Vòng', 'Round')} {i.roundNumber ?? 1}</Td>
              <Td className="tabular text-on-surface-secondary whitespace-nowrap">{fmtDateTime(i.startsAt)}</Td>
              <Td className="min-w-[160px]"><TwoLine title={i.interviewFormat === 'ONLINE' ? 'Online' : tr('Trực tiếp', 'In-person')} sub={i.interviewerNames?.length ? i.interviewerNames.join(', ') : undefined} /></Td>
              <Td className="whitespace-nowrap"><StatusBadge status={i.interviewStatus} /></Td>
              <Td className="text-on-surface-secondary whitespace-nowrap">{i.interviewResult ? <span className="inline-flex items-center gap-1.5"><StatusBadge status={i.interviewResult} />{i.scoreValue != null && <span className="font-mono text-mono-sm tabular">{i.scoreValue}/10</span>}</span> : tr('Chưa ghi', 'Not recorded')}</Td>
              <Td className="whitespace-nowrap"><div className="flex items-center gap-gutter-xs justify-end flex-nowrap">
                {i.interviewStatus === 'CONFIRMED' && <Button size="sm" variant="secondary" className="whitespace-nowrap shrink-0" onClick={() => setRes(i)}>{tr('Ghi kết quả', 'Record result')}</Button>}
                {['PROPOSED', 'CONFIRMED', 'RESCHEDULE_REQUESTED'].includes(i.interviewStatus) && <Button size="sm" variant="secondary" className="whitespace-nowrap shrink-0" onClick={() => confirm(tr('Hủy ca này?', 'Cancel this interview?')) && cancel.mutate(i.interviewId)}>{tr('Hủy ca', 'Cancel')}</Button>}</div></Td>
            </tr>))}</Table>)}
        <Panel soft className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-gutter-md">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 rounded-lg bg-primary-tint border border-primary-border flex items-center justify-center text-primary shrink-0"><Icon name="event_available" /></div>
            <div><p className="font-label text-label-lg text-on-surface">{tr('Kiểm tra trùng lịch 2 chiều tự động', 'Automatic 2-way conflict check')}</p><p className="text-body-md text-on-surface-muted">{tr('Hệ thống đối chiếu lịch rảnh của cả sinh viên và thành viên hội đồng trước khi gửi lời mời.', 'The system checks both student and panel availability before sending invitations.')}</p></div>
          </div>
          <Button variant="secondary" icon="add" onClick={() => setStep('pick')}>{tr('Đề xuất ca mới', 'Propose new slot')}</Button>
        </Panel>
      </>
    }}</Async>
    {step === 'pick' && <CandidatePicker title={tr('Đề xuất ca phỏng vấn', 'Propose Interview')} status="SHORTLISTED" emptyText={tr('Chưa có ứng viên Shortlist để đề xuất lịch.', 'No shortlisted candidates available to schedule.')} onClose={() => setStep(null)} onPick={setStep} />}
    {typeof step === 'number' && <InterviewModal applicationId={step} onClose={() => setStep(null)} onDone={() => setStep(null)} />}
    <Modal open={!!res} title={tr('Kết quả phỏng vấn', 'Interview Result')} onClose={() => setRes(null)} footer={<><Button variant="secondary" onClick={() => setRes(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={record.isPending} onClick={() => record.mutate()}>{tr('Lưu', 'Save')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <Field label={tr('Kết quả', 'Result')}><Select value={form.result} onChange={(e) => setForm({ ...form, result: e.target.value })}><option value="PASSED">{tr('Đạt', 'Passed')}</option><option value="FAILED">{tr('Không đạt', 'Failed')}</option></Select></Field>
        <Field label={tr('Điểm (0–10)', 'Score (0–10)')}><Input type="number" step="0.1" value={form.scoreValue} onChange={(e) => setForm({ ...form, scoreValue: e.target.value })} /></Field>
        <Field label={tr('Nhận xét', 'Notes')}><Textarea value={form.resultNote} onChange={(e) => setForm({ ...form, resultNote: e.target.value })} /></Field>
      </div>
    </Modal>
  </>
}

/* ================= SCR-21 Offer & sinh viên đã chốt ================= */
export function RecruiterOffersPage() {
  const { tr } = useI18n()
  const [tab, setTab] = useState<'offers' | 'confirmed'>('offers')
  const qOffers = useQuery({ queryKey: ['org-offers'], queryFn: () => get<any>('/organizations/me/offers') })
  const qConfirmed = useQuery({ queryKey: ['confirmed'], queryFn: () => get<any>('/organizations/me/confirmed-students') })
  const withdraw = useAct((offerId: number) => post(`/offers/${offerId}/withdraw`, {}), { ok: tr('Đã thu hồi Offer và giải phóng chỉ tiêu', 'Offer withdrawn and slot released'), invalidate: [['org-offers'], ['confirmed'], ['org-postings']] })
  const [step, setStep] = useState<null | 'pick' | number>(null)
  const offersList = itemsOf<any>(qOffers.data)
  const confirmedList = itemsOf<any>(qConfirmed.data)
  return <>
    <Heading title={tr('Offer & sinh viên xác nhận', 'Offers & Confirmed Students')} subtitle={tr('Theo dõi TTL đếm ngược giữ chỗ chỉ tiêu (BR-01) và danh sách sinh viên đã chốt.', 'Track Offer TTL countdowns (BR-01) and confirmed OJT students.')} action={<Button icon="add" onClick={() => setStep('pick')}>{tr('Gửi Offer mới', 'Send New Offer')}</Button>} />
    <div className="flex flex-wrap gap-2 border-b border-border-hairline pb-3">
      <button type="button" onClick={() => setTab('offers')} className={`px-4 py-2 rounded-full font-label text-label-md border ${tab === 'offers' ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
        {tr('Offer đã gửi', 'Sent Offers')} ({offersList.length})
      </button>
      <button type="button" onClick={() => setTab('confirmed')} className={`px-4 py-2 rounded-full font-label text-label-md border ${tab === 'confirmed' ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
        {tr('Sinh viên đã chốt OJT', 'Confirmed OJT Students')} ({confirmedList.length})
      </button>
    </div>
    {tab === 'offers' ? (
      <Async q={qOffers}>{() => offersList.length === 0 ? <Empty text={tr('Chưa có Offer nào được gửi', 'No Offers sent yet')} icon="mail" /> : (
        <Table head={[tr('Ứng viên', 'Candidate'), tr('Vị trí OJT', 'OJT Position'), tr('Trạng thái', 'Status'), tr('Hạn phản hồi (TTL)', 'Response Deadline (TTL)'), tr('Điều kiện thực tập', 'Internship Terms'), tr('Thao tác', 'Actions')]}>{offersList.map((o: any) => (
          <tr key={o.offerId} className="hover:bg-surface-canvas">
            <Td><TwoLine to={`/recruiter/applications/${o.applicationId}`} title={o.studentName} sub={o.studentCode} mono /></Td>
            <Td className="text-on-surface-secondary">{o.postingTitle}</Td>
            <Td><StatusBadge status={o.offerStatus} /></Td>
            <Td className="tabular">{o.offerStatus === 'SENT' ? <CountdownTimer expiresAt={o.expiresAt} /> : <span className="text-on-surface-muted">{o.expiresAt ? fmtDateTime(o.expiresAt) : '—'}</span>}</Td>
            <Td className="max-w-[240px] truncate text-on-surface-secondary"><span title={o.offerConditionText}>{o.offerConditionText || '—'}</span></Td>
            <Td><div className="inline-flex gap-1.5 justify-end whitespace-nowrap">
              {o.offerStatus === 'SENT' && <Button size="sm" variant="danger" className="whitespace-nowrap" loading={withdraw.isPending && withdraw.variables === o.offerId} onClick={() => confirm(tr('Thu hồi Offer này? Chỉ tiêu giữ chỗ sẽ được mở lại.', 'Withdraw this Offer? The reserved slot will be released.')) && withdraw.mutate(o.offerId)}>{tr('Thu hồi', 'Withdraw')}</Button>}
              <Link to={`/recruiter/applications/${o.applicationId}`}><Button size="sm" variant="secondary" className="whitespace-nowrap">{tr('Hồ sơ', 'Profile')}</Button></Link>
            </div></Td>
          </tr>))}</Table>)}</Async>
    ) : (
      <Async q={qConfirmed}>{() => confirmedList.length === 0 ? <Empty text={tr('Chưa có sinh viên chốt', 'No confirmed students yet')} icon="how_to_reg" /> : (
        <Table head={[tr('MSSV', 'Student ID'), tr('Họ và tên', 'Full Name'), tr('Vị trí OJT', 'OJT Position'), tr('Thời điểm xác nhận', 'Confirmed At')]}>{confirmedList.map((s: any) => <tr key={s.offerId} className="hover:bg-surface-canvas"><Td className="font-mono text-mono-sm">{s.studentCode}</Td><Td className="font-label text-label-md text-on-surface">{s.fullName}</Td><Td className="text-on-surface-secondary">{s.postingTitle}</Td><Td className="tabular text-on-surface-secondary">{fmtDateTime(s.placedAt)}</Td></tr>)}</Table>)}</Async>
    )}
    {step === 'pick' && <CandidatePicker title={tr('Gửi Offer mới', 'Send New Offer')} status="INTERVIEWED_PASSED" emptyText={tr('Chưa có ứng viên phỏng vấn đạt để gửi Offer.', 'No candidates who passed interviews available for an Offer.')} onClose={() => setStep(null)} onPick={setStep} />}
    {typeof step === 'number' && <OfferModal applicationId={step} onClose={() => setStep(null)} onDone={() => setStep(null)} />}
  </>
}
