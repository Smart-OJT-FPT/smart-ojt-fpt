import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Banner, Button, Chip, Empty, Field, Icon, Input, Modal, Pagination, PdfViewer, Select, StatusBadge, Table, Td, Textarea } from '../../components/ui'
import { AiSummaryList } from '../../components/AiText'
import { Async, useAct } from '../../lib/hooks'
import { apiError, get, itemsOf, Paged, patch, post } from '../../lib/api'
import { fmtDate, vi } from '../../lib/format'
import { toast } from '../../lib/toast'
import { useI18n } from '../../lib/i18n'
import { Advisory, BackLink, Heading, ScorePill, SideCard, TwoLine } from './components'

const APP_STATUSES = ['SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED', 'REJECTED', 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', 'INTERVIEWED_FAILED', 'OFFERED', 'ACCEPTED', 'DECLINED', 'EXPIRED', 'CANCELLED', 'VOIDED', 'WITHDRAWN']
const skillName = (s: any) => (typeof s === 'string' ? s : s?.skillName ?? s?.name ?? '')

/* ================= SCR-18 Ứng viên theo tin + Matching ================= */
export function ApplicantsPage() {
  const { lang, tr } = useI18n()
  const { postingId } = useParams()
  const [page, setPage] = useState(1); const [status, setStatus] = useState('')
  const [sort, setSort] = useState('score_desc')
  const q = useQuery({ queryKey: ['applicants', postingId, page, status, sort], queryFn: () => get<Paged<any>>(`/job-postings/${postingId}/applications`, { page, pageSize: 20, status: status || undefined, sort }) })
  const posting = useQuery({ queryKey: ['job', postingId], queryFn: () => get<any>(`/job-postings/${postingId}`) })
  const [cvModal, setCvModal] = useState<{ name: string; url: string } | null>(null)
  const viewCv = useAct(async (a: any) => ({ name: a.fullName, ...(await get<{ url: string }>(`/cvs/${a.cvId}/signed-url`)) }), { onDone: setCvModal })
  const match = useAct((id: number) => post<any>('/ai/matching', { applicationId: id }), { invalidate: [['applicants']] })
  return <>
    <Heading back={<BackLink to="/recruiter/postings" label={tr('Tin tuyển dụng', 'Job Postings')} />}
      title={`${tr('Ứng viên:', 'Applicants:')} ${posting.data?.postingTitle ?? `${tr('Tin', 'Posting')} #${postingId}`}`}
      action={<div className="flex flex-wrap items-center gap-gutter-sm"><label htmlFor="status-filter" className="font-label text-label-md text-on-surface-secondary">{tr('Trạng thái', 'Status')}</label>
        <div className="w-44"><Select id="status-filter" value={status} onChange={(e) => { setStatus(e.target.value); setPage(1) }}><option value="">{tr('Tất cả', 'All')}</option>{APP_STATUSES.map((s) => <option key={s} value={s}>{vi(s, lang)}</option>)}</Select></div>
        <label htmlFor="applicant-sort" className="font-label text-label-md text-on-surface-secondary">{tr('Sắp xếp', 'Sort')}</label>
        <div className="w-48"><Select id="applicant-sort" value={sort} onChange={(e) => { setSort(e.target.value); setPage(1) }}><option value="score_desc">{tr('Điểm AI cao nhất', 'Highest AI score')}</option><option value="submitted_desc">{tr('Ngày nộp mới nhất', 'Most recent')}</option></Select></div></div>} />
    <Advisory>{tr('AI chỉ gợi ý điểm khớp tham khảo — hệ thống không tự động loại ứng viên.', 'AI match scores are advisory only — the system never auto-rejects candidates.')}</Advisory>
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Chưa có ứng viên', 'No applicants yet')} /> : <>
      <Table head={[tr('Ứng viên', 'Candidate'), 'GPA', tr('Trạng thái', 'Status'), tr('Điểm Matching AI', 'AI Match Score'), tr('Kỹ năng thiếu', 'Missing skills'), tr('Ngày nộp', 'Submitted'), tr('Thao tác', 'Actions')]}>{d.items.map((a: any) => {
        const score = a.matchingScore
        const miss: string[] | undefined = a.missingSkills?.map(skillName)
        return (
          <tr key={a.applicationId} className="hover:bg-surface-canvas">
            <Td><TwoLine title={a.fullName} sub={a.studentCode} mono /></Td>
            <Td className="tabular">{a.gpaValue ?? '—'}</Td>
            <Td><StatusBadge status={a.applicationStatus} /></Td>
            <Td>{score != null ? <ScorePill score={score} /> : <Button size="sm" variant="ghost" icon="auto_awesome" loading={match.isPending && match.variables === a.applicationId} onClick={() => match.mutate(a.applicationId)}>{tr('Chấm', 'Score')}</Button>}</Td>
            <Td>{miss === undefined ? <span className="text-on-surface-muted">—</span> : miss.length === 0 ? <span className="text-on-surface-muted">{tr('Không có', 'None')}</span>
              : <div className="flex flex-wrap gap-gutter-xs">{miss.slice(0, 1).map((m) => <Chip key={m}>{m}</Chip>)}{miss.length > 1 && <Chip>+{miss.length - 1}</Chip>}</div>}</Td>
            <Td className="text-on-surface-secondary tabular">{a.submittedAt ? fmtDate(a.submittedAt) : '—'}</Td>
            <Td><div className="inline-flex items-center gap-1.5">
              {a.cvId && <Button size="sm" variant="ghost" icon="description" loading={viewCv.isPending && viewCv.variables?.applicationId === a.applicationId} onClick={() => viewCv.mutate(a)}>CV</Button>}
              <Link to={`/recruiter/applications/${a.applicationId}`} className="inline-flex items-center gap-1 h-8 px-3 rounded bg-surface border border-border-steel hover:bg-surface-subtle font-label text-label-sm text-on-surface-body whitespace-nowrap">{tr('Xem hồ sơ', 'View profile')}<Icon name="arrow_forward" className="!text-[14px]" /></Link>
            </div></Td>
          </tr>)
      })}</Table>
      <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} /></>}</Async>
    <Modal open={!!cvModal} title={`CV — ${cvModal?.name ?? ''}`} maxWidth={860} onClose={() => setCvModal(null)} footer={<Button onClick={() => setCvModal(null)}>{tr('Đóng', 'Close')}</Button>}>
      {cvModal && <PdfViewer url={cvModal.url} />}
    </Modal>
  </>
}

/* ================= SCR-19 Chi tiết ứng viên ================= */
export function ApplicantDetailPage() {
  const { lang, tr } = useI18n()
  const { applicationId } = useParams()
  const q = useQuery({ queryKey: ['applicant', applicationId], queryFn: () => get<any>(`/applications/${applicationId}`) })
  const interviewsQuery = useQuery({ queryKey: ['org-interviews'], queryFn: () => get<any>('/interviews') })
  const [mode, setMode] = useState<null | 'reject' | 'interview' | 'offer'>(null)
  const [reason, setReason] = useState('')
  const [tab, setTab] = useState<'evidence' | 'questions' | 'rubric'>('evidence')
  const [intent, setIntent] = useState<'NEXT_STEP' | 'NOT_SELECTED' | 'REQUEST_MORE_INFO'>('NEXT_STEP')
  const [pickedInterviewId, setPickedInterviewId] = useState<number>(0)
  const inv = [['applicant', applicationId!], ['applicants']]
  const setStatus = useAct((p: { status: string; reason?: string }) => patch(`/applications/${applicationId}/status`, p), { ok: tr('Đã cập nhật trạng thái', 'Status updated'), invalidate: inv, onDone: () => { setMode(null); setReason('') } })
  const [match, setMatch] = useState<any>(null)
  const ai = useAct(() => post<any>('/ai/matching', { applicationId: Number(applicationId) }), { onDone: setMatch })
  const [qs, setQs] = useState<any[] | null>(null)
  const questions = useAct(() => post<any>('/ai/interview-questions', { applicationId: Number(applicationId) }), { onDone: (r) => setQs(r.questions ?? []) })
  const [rubricDraft, setRubricDraft] = useState<any>(null)
  const [recipientEmail, setRecipientEmail] = useState('')
  const genRubric = useAct((interviewId: number) => post<any>('/ai/rubric-email-drafts', { interviewId, replyIntent: intent, locale: lang }), {
    onDone: (r) => setRubricDraft({ ...r, emailSubject: r.emailSubject ?? '', emailBody: r.emailBody ?? '' }),
  })
  return <Async q={q}>{(a) => {
    const currentMatch = match?.applicationId === Number(applicationId) ? match : a.latestMatching
    const score = currentMatch?.score
    const miss: string[] = (currentMatch?.missingSkills ?? []).map(skillName)
    const interviews = itemsOf<any>(interviewsQuery.data ?? []).filter((interview) => interview.applicationId === Number(applicationId))
    const activeIvId = pickedInterviewId || interviews[0]?.interviewId || 0
    return (
      <>
        <Heading back={<BackLink to={a.posting?.postingId ? `/recruiter/postings/${a.posting.postingId}/applicants` : '/recruiter/postings'} label={tr('Danh sách ứng viên', 'Applicants')} />}
          title={a.student.fullName} subtitle={`${a.student.studentCode} · GPA ${a.student.gpaValue} · ${a.posting.postingTitle}`}
          badge={<StatusBadge status={a.applicationStatus} />}
          action={<div className="flex gap-gutter-sm flex-wrap items-center">
            {['SUBMITTED', 'UNDER_REVIEW'].includes(a.applicationStatus) && <><Button onClick={() => setStatus.mutate({ status: 'SHORTLISTED', reason: tr('Phù hợp yêu cầu', 'Matches requirements') })}>{tr('Đưa vào Shortlist', 'Shortlist')}</Button><Button variant="danger" onClick={() => setMode('reject')}>{tr('Từ chối', 'Reject')}</Button></>}
            {a.applicationStatus === 'SHORTLISTED' && <Button onClick={() => setMode('interview')}>{tr('Đề xuất lịch PV', 'Propose interview')}</Button>}
            {a.applicationStatus === 'INTERVIEWED_PASSED' && <Button onClick={() => setMode('offer')}>{tr('Gửi Offer', 'Send Offer')}</Button>}
            {interviews.length > 0 && <Link to="/recruiter/interviews"><Button variant="secondary" size="sm" icon="event">{tr('Lịch phỏng vấn', 'Interviews')} ({interviews.length})</Button></Link>}</div>} />
        <div className="grid lg:grid-cols-12 gap-gutter-lg items-start">
          <section className="lg:col-span-7 bg-surface border border-border-hairline rounded-xl shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col">
            <div className="flex items-center gap-gutter-sm px-gutter-lg py-gutter-md border-b border-border-hairline">
              <Icon name="picture_as_pdf" className="text-primary" /><h2 className="font-label text-label-md text-on-surface truncate">{tr('CV ứng viên', 'Candidate CV')}</h2>
            </div>
            <div className="p-gutter-lg"><PdfViewer url={a.cv?.signedUrl} highlights={currentMatch?.evidences} /></div>
          </section>
          <aside className="lg:col-span-5 flex flex-col gap-gutter-lg">
            <SideCard className="shadow-card">
              <h2 className="font-headline text-headline-sm">{tr('Hồ sơ', 'Profile')}</h2>
              <p className="text-body-md">{a.student.summaryText ?? '—'}</p>
              {a.student.languageProficiencyText && <p className="text-body-md text-on-surface-muted">{a.student.languageProficiencyText}</p>}
              <div className="flex flex-wrap gap-gutter-xs">{a.skills?.map((s: string) => <Chip key={s}>{s}</Chip>)}</div>
            </SideCard>
            <SideCard>
              <div className="flex items-center justify-between gap-gutter-sm">
                <div><h2 className="font-headline text-headline-sm">{tr('Điểm Matching AI', 'AI Match Score')}</h2><p className="text-label-sm text-on-surface-muted">{tr('AI chỉ mang tính gợi ý', 'AI is advisory only')}</p></div>
                <Button size="sm" variant="secondary" icon="auto_awesome" loading={ai.isPending} onClick={() => ai.mutate()}>{tr('Chấm', 'Score')}</Button>
              </div>
              {score != null && <>
                <div className="flex items-end gap-gutter-sm"><span className="font-headline text-display-lg tabular text-primary">{Math.round(score)}</span><span className="text-body-md text-on-surface-muted pb-1">/ 100</span></div>
                <AiSummaryList text={currentMatch?.summary} />
              </>}
              {miss.length > 0 && <div><p className="text-label-sm text-on-surface-muted mb-gutter-xs">{tr('Kỹ năng còn thiếu', 'Missing skills')}</p><div className="flex flex-wrap gap-gutter-xs">{miss.map((m) => <Chip key={m}>{m}</Chip>)}</div></div>}
            </SideCard>
            <SideCard>
              <div className="flex flex-wrap gap-1.5 border-b border-border-hairline pb-3">
                {[['evidence', tr('Dẫn chứng AI', 'AI Evidence')], ['questions', tr('Câu hỏi PV', 'Interview Qs')], ['rubric', tr('Rubric & Email', 'Rubric & Email')]].map(([k, lbl]) => (
                  <button key={k} type="button" onClick={() => setTab(k as any)}
                    className={`px-3 py-1.5 rounded-full font-label text-label-sm border transition-colors ${tab === k ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
                    {lbl}
                  </button>
                ))}
              </div>
              {tab === 'evidence' && (
                <div className="flex flex-col gap-gutter-sm">
                  {currentMatch?.evidences?.length ? currentMatch.evidences.map((ev: any, i: number) => (
                    <div key={i} className="p-3 rounded-r-md bg-primary-peach/60 border-l-2 border-primary text-body-md">
                      {ev.page && <span className="font-mono text-mono-sm text-primary mr-2">{tr('Trang', 'Page')} {ev.page}</span>}
                      <span className="italic text-on-surface-body">“{ev.quote ?? ev.snippet ?? ev.text}”</span>
                    </div>
                  )) : <p className="text-body-md text-on-surface-muted">{tr('Nhấn “Chấm” ở thẻ Điểm Matching để AI trích dẫn chứng từ CV.', 'Click “Score” on the AI Match card to extract CV evidence.')}</p>}
                </div>
              )}
              {tab === 'questions' && (
                <div className="flex flex-col gap-gutter-sm">
                  <div className="flex justify-end"><Button size="sm" variant="secondary" icon="auto_awesome" loading={questions.isPending} onClick={() => questions.mutate()}>{qs ? tr('Tạo lại', 'Regenerate') : tr('Tạo câu hỏi gợi ý', 'Generate questions')}</Button></div>
                  {qs ? (qs.length === 0 ? <p className="text-body-md text-on-surface-muted">{tr('Chưa có gợi ý.', 'No suggestions yet.')}</p> : <ol className="divide-y divide-border-hairline">{qs.map((x: any, i: number) => <li key={i} className="flex items-start gap-3 py-4 first:pt-2 last:pb-0"><span aria-hidden="true" className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-primary-tint text-label-sm font-label text-on-primary-tint tabular">{i + 1}</span><p className="min-w-0 whitespace-pre-line break-words text-body-md leading-relaxed text-on-surface">{x.question}</p></li>)}</ol>)
                    : <p className="text-body-md text-on-surface-muted">{tr('AI đề xuất câu hỏi phỏng vấn dựa trên CV và JD.', 'AI suggests interview questions based on CV and JD.')}</p>}
                </div>
              )}
              {tab === 'rubric' && (
                <div className="flex flex-col gap-gutter-md">
                  {interviewsQuery.isLoading ? (
                    <p className="text-body-md text-on-surface-muted">{tr('Đang tải lịch phỏng vấn...', 'Loading interviews...')}</p>
                  ) : interviewsQuery.isError ? (
                    <div className="flex items-center gap-gutter-sm"><span className="text-body-md text-error">{tr('Không tải được lịch phỏng vấn.', 'Unable to load interviews.')}</span><Button size="sm" variant="secondary" onClick={() => interviewsQuery.refetch()}>{tr('Thử lại', 'Retry')}</Button></div>
                  ) : interviews.length === 0 ? (
                    <p className="text-body-md text-on-surface-muted">{tr('Ứng viên chưa có ca phỏng vấn nào để tạo Rubric & Email đánh giá.', 'No interviews yet to generate a Rubric & Email draft.')}</p>
                  ) : <>
                    <Field label={tr('Chọn ca phỏng vấn', 'Select interview')}>
                      <Select value={activeIvId} onChange={(e) => { setPickedInterviewId(Number(e.target.value)); setRubricDraft(null) }}>
                        {interviews.map((iv) => <option key={iv.interviewId} value={iv.interviewId}>{fmtDate(iv.startsAt)} · {vi(iv.interviewStatus, lang)}</option>)}
                      </Select>
                    </Field>
                    <Field label={tr('Mục đích phản hồi', 'Reply intent')}>
                      <Select value={intent} onChange={(e) => { setIntent(e.target.value as any); setRubricDraft(null) }}>
                        <option value="NEXT_STEP">{tr('Đạt / Bước tiếp theo', 'Passed / Next step')}</option>
                        <option value="REQUEST_MORE_INFO">{tr('Cần bổ sung thông tin', 'Request more info')}</option>
                        <option value="NOT_SELECTED">{tr('Chưa phù hợp (Cảm ơn)', 'Not selected (Thank you)')}</option>
                      </Select>
                    </Field>
                    <Button size="sm" variant="secondary" icon="auto_awesome" loading={genRubric.isPending} onClick={() => genRubric.mutate(activeIvId)}>{tr('Soạn Rubric & Email (AI)', 'Draft Rubric & Email (AI)')}</Button>
                    {rubricDraft && (
                      <div className="flex flex-col gap-gutter-sm pt-2 border-t border-border-hairline">
                        {Array.isArray(rubricDraft.rubric) && rubricDraft.rubric.length > 0 && (
                          <div>
                            <p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Tiêu chí Rubric gợi ý', 'Suggested Rubric Criteria')}</p>
                            <ul className="flex flex-col gap-1 text-body-md">
                              {rubricDraft.rubric.map((c: any, idx: number) => (
                                <li key={idx} className="p-2 rounded bg-surface-subtle border border-border-hairline">
                                  <span className="font-label text-label-md">{c.criterion}</span>{c.maxScore != null ? ` (${tr('tối đa', 'maximum')} ${c.maxScore})` : ''}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                        <Field label={tr('Tiêu đề Email (có thể sửa)', 'Email Subject (editable)')}><Input value={rubricDraft.emailSubject} onChange={(e) => setRubricDraft({ ...rubricDraft, emailSubject: e.target.value })} /></Field>
                        <Field label={tr('Nội dung Email (có thể sửa)', 'Email Body (editable)')}><Textarea rows={5} value={rubricDraft.emailBody} onChange={(e) => setRubricDraft({ ...rubricDraft, emailBody: e.target.value })} /></Field>
                        <Field label={tr('Email người nhận', 'Recipient email')} required><Input type="email" value={recipientEmail} onChange={(e) => setRecipientEmail(e.target.value)} placeholder={tr('Nhập email ứng viên', 'Enter candidate email')} /></Field>
                        <Button size="sm" variant="secondary" icon="mail" disabled={!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(recipientEmail.trim()) || !rubricDraft.emailSubject.trim() || !rubricDraft.emailBody.trim()} onClick={() => { window.location.href = `mailto:${encodeURIComponent(recipientEmail.trim())}?subject=${encodeURIComponent(rubricDraft.emailSubject)}&body=${encodeURIComponent(rubricDraft.emailBody)}` }}>{tr('Mở ứng dụng email', 'Open email app')}</Button>
                        <Button size="sm" variant="secondary" icon="content_copy" onClick={() => { navigator.clipboard.writeText(`${rubricDraft.emailSubject}\n\n${rubricDraft.emailBody}`); toast.success(tr('Đã sao chép nội dung email', 'Email content copied')) }}>{tr('Sao chép Email', 'Copy Email')}</Button>
                        <p className="text-label-sm text-on-surface-muted">{tr('Nháp AI chỉ dùng tham khảo — đơn vị tự kiểm duyệt trước khi gửi.', 'AI draft is for reference only — review before sending.')}</p>
                      </div>
                    )}
                  </>}
                </div>
              )}
            </SideCard>
            <SideCard>
              <h2 className="font-headline text-headline-sm">{tr('Lịch sử trạng thái', 'Status History')}</h2>
              <div className="flex flex-col gap-gutter-sm">{a.history?.map((h: any, i: number) => <div key={i} className="flex items-center justify-between"><StatusBadge status={h.toStatus} /><span className="text-body-md text-on-surface-muted tabular">{fmtDate(h.changedAt)}</span></div>)}</div>
            </SideCard>
          </aside>
        </div>
        <Modal open={mode === 'reject'} title={tr('Từ chối đơn', 'Reject Application')} onClose={() => setMode(null)} footer={<><Button variant="secondary" onClick={() => setMode(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" disabled={reason.length < 5} loading={setStatus.isPending} onClick={() => setStatus.mutate({ status: 'REJECTED', reason })}>{tr('Từ chối', 'Reject')}</Button></>}>
          <Field label={tr('Lý do', 'Reason')} required><Textarea value={reason} onChange={(e) => setReason(e.target.value)} /></Field></Modal>
        {mode === 'interview' && <InterviewModal applicationId={Number(applicationId)} onClose={() => setMode(null)} onDone={() => { setMode(null); q.refetch() }} />}
        {mode === 'offer' && <OfferModal applicationId={Number(applicationId)} onClose={() => setMode(null)} onDone={() => { setMode(null); q.refetch() }} />}
      </>)
  }}</Async>
}

/* ---------- Modal đề xuất lịch phỏng vấn (dùng ở SCR-19 và SCR-20) ---------- */
export function InterviewModal({ applicationId, onClose, onDone }: { applicationId: number; onClose: () => void; onDone: () => void }) {
  const { tr } = useI18n()
  const members = useQuery({ queryKey: ['org-members'], queryFn: () => get<any>('/organizations/me/members') })
  const [f, setF] = useState({ startsAt: '', endsAt: '', interviewFormat: 'ONLINE', meetingUrl: '', locationText: '', ids: [] as number[] })
  const [conflict, setConflict] = useState<{ signature: string; result: any } | null>(null)
  const signature = JSON.stringify([f.startsAt, f.endsAt, f.ids])
  const body = () => ({ applicationId, startsAt: new Date(f.startsAt).toISOString(), endsAt: new Date(f.endsAt).toISOString(), interviewerMemberIds: f.ids })
  const check = useAct(async () => ({ signature, result: await post<any>('/interviews/conflict-checks', body()) }), { onDone: setConflict })
  const create = useAct(() => post(`/applications/${applicationId}/interviews`, { ...body(), interviewFormat: f.interviewFormat, meetingUrl: f.interviewFormat === 'ONLINE' ? f.meetingUrl.trim() : undefined, locationText: f.interviewFormat === 'ONSITE' ? f.locationText.trim() : undefined }), { ok: tr('Đã đề xuất lịch phỏng vấn', 'Interview proposed'), invalidate: [['org-interviews'], ['org-applicants']], onDone })
  const ok = f.startsAt && f.endsAt && new Date(f.startsAt).getTime() > Date.now() && new Date(f.endsAt).getTime() > new Date(f.startsAt).getTime() && f.ids.length > 0
  const canSubmit = ok && (f.interviewFormat === 'ONSITE' ? f.locationText.trim() : f.meetingUrl.trim())
  return (
    <Modal open title={tr('Đề xuất ca phỏng vấn', 'Propose Interview Slot')} onClose={onClose} footer={<><Button variant="secondary" onClick={onClose}>{tr('Hủy', 'Cancel')}</Button><Button variant="secondary" disabled={!ok} loading={check.isPending} onClick={() => check.mutate()}>{tr('Kiểm tra trùng', 'Check conflicts')}</Button><Button disabled={!canSubmit} loading={create.isPending} onClick={() => create.mutate()}>{tr('Đề xuất', 'Propose')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <div className="grid grid-cols-2 gap-gutter-md"><Field label={tr('Bắt đầu', 'Starts at')} required><Input type="datetime-local" value={f.startsAt} onChange={(e) => setF({ ...f, startsAt: e.target.value })} /></Field><Field label={tr('Kết thúc', 'Ends at')} required><Input type="datetime-local" value={f.endsAt} onChange={(e) => setF({ ...f, endsAt: e.target.value })} /></Field></div>
        <Field label={tr('Hình thức', 'Format')}><Select value={f.interviewFormat} onChange={(e) => setF({ ...f, interviewFormat: e.target.value })}><option value="ONLINE">Online</option><option value="ONSITE">{tr('Trực tiếp', 'In-person')}</option></Select></Field>
        {f.interviewFormat === 'ONLINE'
          ? <Field label={tr('Link họp', 'Meeting link')} required><Input value={f.meetingUrl} onChange={(e) => setF({ ...f, meetingUrl: e.target.value })} /></Field>
          : <Field label={tr('Địa điểm phỏng vấn', 'Interview location')} required><Input value={f.locationText} onChange={(e) => setF({ ...f, locationText: e.target.value })} /></Field>}
        <Field label={tr('Người phỏng vấn', 'Interviewers')} required>
          <div className="flex flex-col gap-1">{itemsOf<any>(members.data).map((m) => <label key={m.memberId} className="flex items-center gap-gutter-sm text-body-md"><input type="checkbox" checked={f.ids.includes(m.memberId)} onChange={(e) => setF({ ...f, ids: e.target.checked ? [...f.ids, m.memberId] : f.ids.filter((x) => x !== m.memberId) })} />{m.fullName}</label>)}</div>
        </Field>
        {conflict?.signature === signature && (conflict.result.hasConflict
          ? <Banner tone="error">{tr(`Trùng lịch với ${conflict.result.studentConflicts?.length ?? 0} ca của sinh viên và ${conflict.result.interviewerConflicts?.length ?? 0} ca của người phỏng vấn.`, `Conflicts with ${conflict.result.studentConflicts?.length ?? 0} student slot(s) and ${conflict.result.interviewerConflicts?.length ?? 0} interviewer slot(s).`)}</Banner>
          : <Banner tone="success">{tr('Không trùng lịch.', 'No schedule conflicts.')}</Banner>)}
      </div>
    </Modal>
  )
}

/* ---------- Modal gửi Offer (dùng ở SCR-19 và SCR-21) ---------- */
export function OfferModal({ applicationId, onClose, onDone }: { applicationId: number; onClose: () => void; onDone: () => void }) {
  const { tr } = useI18n()
  const [h, setH] = useState('72'); const [txt, setTxt] = useState('')
  const [errors, setErrors] = useState<{ hours?: string; terms?: string }>({})
  const send = useAct(() => post(`/applications/${applicationId}/offers`, { expiresInHours: Number(h), offerConditionText: txt.trim() }), { ok: tr('Đã gửi Offer', 'Offer sent'), invalidate: [['org-applicants'], ['applicants'], ['confirmed'], ['org-offers'], ['org-postings']], onDone, onError: (e) => { const error = apiError(e); if (error.errorCode === 'ERR_OFR_TTL_TOO_SHORT') setErrors((prev) => ({ ...prev, hours: error.message })) } })
  return (
    <Modal open title={tr('Gửi Offer', 'Send Offer')} onClose={onClose} footer={<><Button variant="secondary" onClick={onClose}>{tr('Hủy', 'Cancel')}</Button><Button loading={send.isPending} onClick={() => { const hours = Number(h); const terms = txt.trim(); const next = { hours: !h.trim() || !Number.isSafeInteger(hours) || hours < 1 ? tr('Nhập số giờ nguyên lớn hơn 0.', 'Enter a positive whole number of hours.') : undefined, terms: terms.length < 10 || terms.length > 2000 ? tr('Điều kiện thực tập phải có từ 10 đến 2.000 ký tự.', 'Internship terms must contain 10 to 2,000 characters.') : undefined }; setErrors(next); if (!next.hours && !next.terms) send.mutate() }}>{tr('Gửi Offer', 'Send Offer')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <Field label={tr('Hiệu lực (giờ)', 'Valid for (hours)')} required error={errors.hours} hint={tr('Thời hạn tối thiểu phụ thuộc cấu hình của kỳ OJT.', 'The minimum depends on the OJT term configuration.')}><Input type="number" min={1} step={1} value={h} onChange={(e) => { setH(e.target.value); setErrors((prev) => ({ ...prev, hours: undefined })) }} /></Field>
        <Field label={tr('Điều kiện thực tập', 'Internship terms')} required error={errors.terms} hint={tr('Từ 10 đến 2.000 ký tự.', 'Between 10 and 2,000 characters.')}><Textarea value={txt} maxLength={2000} onChange={(e) => { setTxt(e.target.value); setErrors((prev) => ({ ...prev, terms: undefined })) }} /></Field>
      </div>
    </Modal>
  )
}
