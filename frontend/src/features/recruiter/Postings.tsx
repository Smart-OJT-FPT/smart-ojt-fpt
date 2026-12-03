import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Button, Chip, Empty, Field, Icon, Input, Select, StatusBadge, Table, Td, Textarea } from '../../components/ui'
import { AiSummaryList, AiTipItem } from '../../components/AiText'
import { Async, useAct } from '../../lib/hooks'
import { get, itemsOf, Paged, post, put } from '../../lib/api'
import { fmtDate, vi } from '../../lib/format'
import { useI18n } from '../../lib/i18n'
import { BackLink, FilterPills, FormSection, Heading, Panel, SideCard, TwoLine } from './components'

interface Catalog { items: { itemId?: number; id?: number; code?: string; name: string }[] }

/* ================= SCR-16 Tin tuyển dụng ================= */
const STATUSES = ['PUBLISHED', 'PENDING_APPROVAL', 'DRAFT', 'CLOSED']

export function PostingsPage() {
  const { lang, tr } = useI18n()
  const [status, setStatus] = useState('')
  const q = useQuery({ queryKey: ['org-postings'], queryFn: () => get<Paged<any>>('/organizations/me/job-postings', { page: 1, pageSize: 100 }) })
  const inv = [['org-postings']]
  const publish = useAct((id: number) => post(`/job-postings/${id}/publish`), { ok: tr('Đã gửi duyệt / công bố tin', 'Submitted for approval / published'), invalidate: inv })
  const close = useAct((id: number) => post(`/job-postings/${id}/close`), { ok: tr('Đã đóng tin', 'Posting closed'), invalidate: inv })
  return <>
    <Heading title={tr('Tin tuyển dụng của đơn vị', 'Organization Job Postings')} subtitle={tr('Theo dõi chỉ tiêu và hồ sơ ứng viên.', 'Track quotas and candidate applications.')}
      action={<Link to="/recruiter/postings/new"><Button icon="add">{tr('Tạo tin tuyển dụng', 'Create posting')}</Button></Link>} />
    <Async q={q}>{(d) => {
      const all = d.items
      const count = (s: string) => (s ? all.filter((p: any) => p.postingStatus === s).length : all.length)
      const rows = status ? all.filter((p: any) => p.postingStatus === status) : all
      return <>
        <FilterPills label={tr('Lọc trạng thái tin tuyển dụng', 'Filter posting status')} value={status} onChange={setStatus}
          items={[{ id: '', label: `${tr('Tất cả', 'All')} (${count('')})` }, ...STATUSES.map((s) => ({ id: s, label: `${vi(s, lang)} (${count(s)})` }))]} />
        {rows.length === 0 ? <Empty text={tr('Chưa có tin tuyển dụng', 'No job postings yet')} /> : (
          <Table head={[tr('Tiêu đề vị trí', 'Position title'), tr('Trạng thái', 'Status'), tr('Chỉ tiêu còn / tổng', 'Remaining / Total'), tr('Ứng viên', 'Applicants'), tr('Hạn nộp', 'Deadline'), tr('Thao tác', 'Actions')]}>{rows.map((p: any) => (
            <tr key={p.postingId} className="hover:bg-surface-canvas">
              <Td><TwoLine title={p.postingTitle} sub={[vi(p.workMode, lang), p.workLocationText].filter(Boolean).join(' · ') || undefined} /></Td>
              <Td><StatusBadge status={p.postingStatus} /></Td>
              <Td className="font-label text-label-md tabular">{p.remainingQuota ?? '—'} / {p.quotaCount}</Td>
              <Td>{(p.applicationCount ?? 0) > 0
                ? <Link to={`/recruiter/postings/${p.postingId}/applicants`} className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm hover:bg-primary-peach whitespace-nowrap">{p.applicationCount} {tr('hồ sơ', 'applicants')}<Icon name="arrow_forward" className="!text-[14px]" /></Link>
                : <span className="text-on-surface-muted">0 {tr('hồ sơ', 'applicants')}</span>}</Td>
              <Td className="text-on-surface-secondary tabular">{p.deadlineAt ? fmtDate(p.deadlineAt) : '—'}</Td>
              <Td><div className="inline-flex items-center gap-gutter-xs justify-end w-full whitespace-nowrap">
                {p.postingStatus === 'DRAFT' && <Link to={`/recruiter/postings/${p.postingId}/edit`}><Button size="sm" variant="secondary" className="whitespace-nowrap">{tr('Sửa', 'Edit')}</Button></Link>}
                {p.postingStatus === 'DRAFT' && <Button size="sm" className="whitespace-nowrap" loading={publish.isPending && publish.variables === p.postingId} onClick={() => publish.mutate(p.postingId)}>{tr('Gửi duyệt', 'Submit')}</Button>}
                {p.postingStatus === 'PUBLISHED' && <Button size="sm" variant="secondary" className="whitespace-nowrap" onClick={() => confirm(tr('Đóng tin này?', 'Close this posting?')) && close.mutate(p.postingId)}>{tr('Đóng tin', 'Close')}</Button>}
              </div></Td>
            </tr>))}</Table>)}
      </>
    }}</Async>
  </>
}

/* ================= SCR-17 Soạn tin + đánh giá JD ================= */
export function PostingEditorPage() {
  const { postingId } = useParams(); const nav = useNavigate()
  const edit = !!postingId
  const existing = useQuery({ queryKey: ['job', postingId], queryFn: () => get<any>(`/job-postings/${postingId}`), enabled: edit })
  const majors = useQuery({ queryKey: ['majors'], queryFn: () => get<Catalog>('/catalogs/majors') })
  const skills = useQuery({ queryKey: ['skills'], queryFn: () => get<Catalog>('/catalogs/skills') })
  const terms = useQuery({ queryKey: ['terms-pub'], queryFn: () => get<any>('/ojt-terms').catch(() => null) })
  if (edit && existing.isLoading) return <Async q={existing}>{() => null}</Async>
  const termList = terms.data ? itemsOf<any>(terms.data) : []
  const currentTermId = termList.find((t: any) => t.isCurrent)?.termId ?? termList[0]?.termId
  return <PostingForm key={existing.data?.postingId ?? 'new'} ex={existing.data} majors={majors.data?.items ?? []} skills={skills.data?.items ?? []} terms={termList} termId={currentTermId} nav={nav} postingId={postingId} />
}

const multiCls = 'rounded border border-border-steel bg-surface p-2 h-36 text-body-md font-body focus:border-fpt-orange focus:ring-2 focus:ring-primary-peach focus:outline-none'

function PostingForm({ ex, majors, skills, terms, nav, postingId, termId }: any) {
  const { tr } = useI18n()
  const postSchema = z.object({
    ojtTermId: z.coerce.number().optional(),
    postingTitle: z.string().min(5, tr('Tối thiểu 5 ký tự', 'Minimum 5 characters')).max(255),
    jobDescriptionText: z.string().min(20, tr('Mô tả tối thiểu 20 ký tự', 'Description must be at least 20 characters')),
    requirementText: z.string().optional(),
    workMode: z.enum(['ONSITE', 'REMOTE', 'HYBRID']), workLocationText: z.string().optional(), weeklyHourCount: z.coerce.number().min(1).max(60),
    quotaCount: z.coerce.number().min(1, tr('Tối thiểu 1', 'Minimum 1')), deadlineAt: z.string().min(1, tr('Chọn hạn nộp', 'Select deadline')),
    minimumGpa: z.coerce.number().min(0, 'GPA 0–4').max(4, 'GPA 0–4').optional().or(z.literal('')),
    hasAllowance: z.boolean().optional(), allowanceAmount: z.coerce.number().min(0).optional(),
    contactName: z.string().optional(), contactEmail: z.string().email(tr('Email không hợp lệ', 'Invalid email')).or(z.literal('')).optional(), contactPhone: z.string().max(30).optional(),
    majorIds: z.array(z.coerce.number()).min(1, tr('Chọn ít nhất một ngành', 'Select at least one major')), skillIds: z.array(z.coerce.number()).min(1, tr('Chọn ít nhất một kỹ năng', 'Select at least one skill')),
  })
  const { register, handleSubmit, watch, formState: { errors } } = useForm<any>({
    resolver: zodResolver(postSchema) as any,
    defaultValues: ex ? { ...ex, ojtTermId: ex.ojtTermId ?? termId ?? '', minimumGpa: ex.minimumGpa ?? '', deadlineAt: ex.deadlineAt?.slice(0, 16), majorIds: ex.majors?.map((m: any) => String(m.majorId)) ?? [], skillIds: ex.skills?.map((s: any) => String(s.skillId)) ?? [] }
      : { ojtTermId: termId ?? '', workMode: 'ONSITE', weeklyHourCount: 40, quotaCount: 1, hasAllowance: false, minimumGpa: '', majorIds: [], skillIds: [] },
  })
  const [review, setReview] = useState<any>(null)
  const save = useAct((v: any) => {
    const body = {
      ...v,
      deadlineAt: new Date(v.deadlineAt).toISOString(),
      ojtTermId: Number(v.ojtTermId) || ex?.ojtTermId || termId || 1,
      minimumGpa: v.minimumGpa === '' || v.minimumGpa == null ? null : Number(v.minimumGpa),
      skills: v.skillIds.map((id: number) => ({ skillId: id, isRequired: true })),
      allowanceAmount: v.hasAllowance ? Number(v.allowanceAmount || 0) : null,
    }
    delete body.skillIds
    return postingId ? put<any>(`/job-postings/${postingId}`, body) : post<any>('/job-postings', body)
  }, { ok: tr('Đã lưu tin tuyển dụng', 'Job posting saved'), invalidate: [['org-postings'], ['job', postingId!]], onDone: () => nav('/recruiter/postings') })
  const jd = useAct(() => post<any>('/ai/jd-reviews', { postingId: Number(postingId) }), { onDone: setReview })
  const publish = useAct(() => post(`/job-postings/${postingId}/publish`), { ok: tr('Đã gửi duyệt / công bố tin', 'Submitted for approval / published'), invalidate: [['org-postings']], onDone: () => nav('/recruiter/postings') })
  const has = watch('hasAllowance')
  const canPublish = !!postingId && (!ex || ex.postingStatus === 'DRAFT')
  return <>
    <Heading back={<BackLink to="/recruiter/postings" label={tr('Quay lại tin tuyển dụng', 'Back to job postings')} />} title={postingId ? tr('Sửa tin tuyển dụng', 'Edit Job Posting') : tr('Soạn tin tuyển dụng', 'Create Job Posting')} />
    <div className="grid lg:grid-cols-12 gap-gutter-lg items-start">
      <Panel soft className="lg:col-span-8">
        <form id="posting-form" className="flex flex-col gap-gutter-lg" onSubmit={handleSubmit((v) => save.mutate(v))}>
          <FormSection title={tr('1. Thông tin vị trí', '1. Position Details')} first>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
              <div className="md:col-span-2"><Field label={tr('Tiêu đề vị trí', 'Position title')} required error={errors.postingTitle?.message as string}><Input {...register('postingTitle')} /></Field></div>
              {terms?.length > 0 && <Field label={tr('Kỳ OJT', 'OJT Term')} required><Select {...register('ojtTermId')}>{terms.map((t: any) => <option key={t.termId} value={t.termId}>{t.termName} ({t.termCode}){t.isCurrent ? tr(' · Hiện tại', ' · Current') : ''}</option>)}</Select></Field>}
              <Field label={tr('Hình thức làm việc', 'Work mode')} required><Select {...register('workMode')}><option value="ONSITE">{tr('Tại chỗ', 'Onsite')}</option><option value="REMOTE">{tr('Từ xa', 'Remote')}</option><option value="HYBRID">{tr('Kết hợp', 'Hybrid')}</option></Select></Field>
              <Field label={tr('Địa điểm làm việc', 'Work location')}><Input {...register('workLocationText')} /></Field>
              <Field label={tr('Số giờ / tuần', 'Hours / week')} required error={errors.weeklyHourCount?.message as string}><Input type="number" className="tabular" {...register('weeklyHourCount')} /></Field>
              <Field label={tr('Ngành', 'Majors')} required error={errors.majorIds?.message as string}><select multiple className={multiCls} {...register('majorIds')}>{majors.map((m: any) => <option key={m.itemId ?? m.id} value={m.itemId ?? m.id}>{m.code} — {m.name}</option>)}</select></Field>
              <Field label={tr('Kỹ năng yêu cầu', 'Required skills')} required error={errors.skillIds?.message as string}><select multiple className={multiCls} {...register('skillIds')}>{skills.map((s: any) => <option key={s.itemId ?? s.id} value={s.itemId ?? s.id}>{s.name}</option>)}</select></Field>
              <div className="md:col-span-2"><Field label={tr('Mô tả công việc', 'Job description')} required error={errors.jobDescriptionText?.message as string}><Textarea className="min-h-[120px]" {...register('jobDescriptionText')} /></Field></div>
              <div className="md:col-span-2"><Field label={tr('Yêu cầu ứng viên', 'Candidate requirements')}><Textarea {...register('requirementText')} /></Field></div>
            </div>
          </FormSection>
          <FormSection title={tr('2. Chỉ tiêu & điều kiện', '2. Quota & Requirements')}>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md items-end">
              <Field label={tr('Chỉ tiêu', 'Quota')} required error={errors.quotaCount?.message as string}><Input type="number" className="tabular" {...register('quotaCount')} /></Field>
              <Field label={tr('Hạn nộp', 'Deadline')} required error={errors.deadlineAt?.message as string}><Input type="datetime-local" className="tabular" {...register('deadlineAt')} /></Field>
              <Field label={tr('GPA tối thiểu (0–4)', 'Minimum GPA (0–4)')} error={errors.minimumGpa?.message as string}><Input type="number" step="0.01" min="0" max="4" placeholder={tr('Không bắt buộc', 'Optional')} className="tabular" {...register('minimumGpa')} /></Field>
              <label className="flex items-center gap-gutter-sm h-11 font-label text-label-md text-on-surface-body"><input type="checkbox" {...register('hasAllowance')} />{tr('Có trợ cấp', 'With allowance')}</label>
              {has && <Field label={tr('Trợ cấp (VNĐ/tháng)', 'Allowance (VND/month)')}><Input type="number" className="tabular" {...register('allowanceAmount')} /></Field>}
            </div>
          </FormSection>
          <FormSection title={tr('3. Thông tin liên hệ', '3. Contact Information')}>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
              <Field label={tr('Người liên hệ', 'Contact person')}><Input {...register('contactName')} /></Field>
              <Field label="Email" error={errors.contactEmail?.message as string}><Input {...register('contactEmail')} /></Field>
              <Field label={tr('Số điện thoại', 'Phone number')}><Input placeholder={tr('VD: 0909123456', 'e.g. 0909123456')} {...register('contactPhone')} /></Field>
            </div>
          </FormSection>
        </form>
      </Panel>
      <aside className="lg:col-span-4 lg:sticky lg:top-24 flex flex-col gap-gutter-lg">
        <SideCard className="shadow-card">
          <Button type="submit" form="posting-form" full loading={save.isPending}>{tr('Lưu bản nháp', 'Save draft')}</Button>
          {canPublish && <Button variant="secondary" full loading={publish.isPending} onClick={() => publish.mutate()}>{tr('Gửi duyệt / Công bố', 'Submit / Publish')}</Button>}
          <Link to="/recruiter/postings"><Button type="button" variant="ghost" full>{tr('Hủy', 'Cancel')}</Button></Link>
        </SideCard>
        <SideCard>
          <div className="flex items-center justify-between gap-2">
            <h2 className="flex items-center gap-gutter-sm font-headline text-headline-sm text-on-surface"><Icon name="auto_awesome" className="text-primary" />{tr('Phân tích JD', 'JD Analysis')}</h2>
            {postingId && review && <Button size="sm" variant="ghost" loading={jd.isPending} onClick={() => jd.mutate()}>{tr('Chấm lại', 'Re-evaluate')}</Button>}
          </div>
          {!postingId && <p className="text-body-md text-on-surface-muted">{tr('Lưu bản nháp để AI đánh giá JD so với mặt bằng sinh viên kỳ OJT.', 'Save as draft for AI to evaluate your JD against the OJT student pool.')}</p>}
          {postingId && !review && <Button variant="secondary" full icon="auto_awesome" loading={jd.isPending} onClick={() => jd.mutate()}>{tr('Đánh giá JD bằng AI', 'Evaluate JD with AI')}</Button>}
          {review && <JdReview r={review} />}
        </SideCard>
      </aside>
    </div>
  </>
}

function JdReview({ r }: { r: any }) {
  const { tr } = useI18n()
  const total = r.poolStats?.totalStudents
  return (
    <div className="flex flex-col gap-gutter-md">
      <div className="flex items-end justify-between">
        <div><p className="text-label-sm text-on-surface-muted">{tr('Điểm JD', 'JD Score')}</p><p className="font-headline text-headline-lg text-primary tabular">{Math.round(r.score ?? 0)}<span className="text-body-md text-on-surface-muted"> / 100</span></p></div>
        {total != null && <div className="text-right"><p className="text-label-sm text-on-surface-muted">{tr('Sinh viên trong kỳ', 'Students in term')}</p><p className="font-label text-label-lg tabular">{total} {tr('SV', 'students')}</p></div>}
      </div>
      {r.summary && <div className="bg-surface-canvas border border-border-hairline rounded-md p-gutter-sm"><AiSummaryList text={r.summary} /></div>}
      {r.scarceSkills?.length > 0 && <div><p className="text-label-sm text-on-surface-muted mb-gutter-xs">{tr('Kỹ năng hiếm tại trường', 'Scarce skills on campus')}</p><div className="flex flex-wrap gap-gutter-xs">{r.scarceSkills.map((s: any, i: number) => <Chip key={i}>{s.skillName}</Chip>)}</div></div>}
      {r.rewriteTips?.length > 0 && <div><p className="text-label-sm text-on-surface-muted mb-gutter-xs">{tr('Gợi ý cải thiện JD', 'JD improvement tips')}</p><ul className="flex flex-col gap-gutter-xs list-disc pl-5 text-body-md">{r.rewriteTips.map((t: any, i: number) => <AiTipItem key={i} text={t.text} />)}</ul></div>}
      <p className="text-label-sm text-on-surface-muted">{tr('AI chỉ gợi ý; đơn vị quyết định nội dung tin.', 'AI suggestions only; the organization decides final content.')}</p>
    </div>
  )
}
