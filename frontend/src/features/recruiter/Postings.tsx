import { useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Controller, useForm } from 'react-hook-form'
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
  const navigate = useNavigate()
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)
  const q = useQuery({ queryKey: ['org-postings', status, String(page)], queryFn: () => get<Paged<any>>('/organizations/me/job-postings', { page, pageSize: 20, ...(status ? { status } : {}) }) })
  const inv = [['org-postings']]
  const publish = useAct((id: number) => post(`/job-postings/${id}/publish`), { ok: tr('Đã gửi duyệt / công bố tin', 'Submitted for approval / published'), invalidate: inv })
  const close = useAct((id: number) => post(`/job-postings/${id}/close`), { ok: tr('Đã đóng tin', 'Posting closed'), invalidate: inv })
  return <>
    <Heading title={tr('Tin tuyển dụng của đơn vị', 'Organization Job Postings')} subtitle={tr('Theo dõi chỉ tiêu và hồ sơ ứng viên.', 'Track quotas and candidate applications.')}
      action={<Link to="/recruiter/postings/new"><Button icon="add">{tr('Tạo tin tuyển dụng', 'Create posting')}</Button></Link>} />
    <Async q={q}>{(d) => {
      const rows = d.items
      return <>
        <FilterPills label={tr('Lọc trạng thái tin tuyển dụng', 'Filter posting status')} value={status} onChange={(value) => { setStatus(value); setPage(1) }}
          items={[{ id: '', label: tr('Tất cả', 'All') }, ...STATUSES.map((s) => ({ id: s, label: vi(s, lang) }))]} />
        {rows.length === 0 ? <Empty text={tr('Chưa có tin tuyển dụng', 'No job postings yet')} /> : (
          <Table head={[tr('Tiêu đề vị trí', 'Position title'), tr('Trạng thái', 'Status'), tr('Chỉ tiêu còn / tổng', 'Remaining / Total'), tr('Ứng viên', 'Applicants'), tr('Hạn nộp', 'Deadline'), tr('Thao tác', 'Actions')]}>{rows.map((p: any) => (
            <tr key={p.postingId} className="cursor-pointer hover:bg-surface-canvas" onClick={(event) => {
              if (!(event.target as HTMLElement).closest('a, button')) navigate(`/recruiter/postings/${p.postingId}`)
            }}>
              <Td><TwoLine to={`/recruiter/postings/${p.postingId}`} title={p.postingTitle} sub={[vi(p.workMode, lang), p.workLocationText].filter(Boolean).join(' · ') || undefined} /></Td>
              <Td><StatusBadge status={p.postingStatus} /></Td>
              <Td className="font-label text-label-md tabular">{p.remainingQuota ?? '—'} / {p.quotaCount}</Td>
              <Td>{(p.applicationCount ?? 0) > 0
                ? <Link to={`/recruiter/postings/${p.postingId}/applicants`} className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm hover:bg-primary-peach whitespace-nowrap">{p.applicationCount} {tr('hồ sơ', 'applicants')}<Icon name="arrow_forward" className="!text-[14px]" /></Link>
                : <span className="text-on-surface-muted">0 {tr('hồ sơ', 'applicants')}</span>}</Td>
              <Td className="text-on-surface-secondary tabular">{p.deadlineAt ? fmtDate(p.deadlineAt) : '—'}</Td>
              <Td><div className="inline-flex items-center gap-gutter-xs justify-end w-full whitespace-nowrap">
                <Link to={`/recruiter/postings/${p.postingId}#jd-analysis`}><Button size="sm" variant="secondary">{tr('Phân tích AI', 'AI analysis')}</Button></Link>
                {['DRAFT', 'PUBLISHED'].includes(p.postingStatus) && <Link to={`/recruiter/postings/${p.postingId}/edit`}><Button size="sm" variant="secondary" className="whitespace-nowrap">{tr('Sửa', 'Edit')}</Button></Link>}
                {p.postingStatus === 'DRAFT' && <Button size="sm" className="whitespace-nowrap" loading={publish.isPending && publish.variables === p.postingId} onClick={() => publish.mutate(p.postingId)}>{tr('Gửi duyệt', 'Submit')}</Button>}
                {p.postingStatus === 'PUBLISHED' && <Button size="sm" variant="secondary" className="whitespace-nowrap" onClick={() => confirm(tr('Đóng tin này?', 'Close this posting?')) && close.mutate(p.postingId)}>{tr('Đóng tin', 'Close')}</Button>}
              </div></Td>
            </tr>))}</Table>)}
        {d.totalPages > 1 && <div className="flex items-center justify-end gap-gutter-sm"><Button variant="secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>{tr('Trang trước', 'Previous')}</Button><span>{page} / {d.totalPages}</span><Button variant="secondary" disabled={page >= d.totalPages} onClick={() => setPage(page + 1)}>{tr('Trang sau', 'Next')}</Button></div>}
      </>
    }}</Async>
  </>
}

/* ================= SCR-17 Soạn tin + đánh giá JD ================= */
export function PostingEditorPage() {
  const { postingId } = useParams(); const nav = useNavigate()
  const location = useLocation()
  const readOnly = !!postingId && !location.pathname.endsWith('/edit')
  const edit = !!postingId
  const existing = useQuery({ queryKey: ['job', postingId], queryFn: () => get<any>(`/job-postings/${postingId}`), enabled: edit })
  const majors = useQuery({ queryKey: ['majors'], queryFn: () => get<Catalog>('/catalogs/majors') })
  const skills = useQuery({ queryKey: ['skills'], queryFn: () => get<Catalog>('/catalogs/skills') })
  const terms = useQuery({ queryKey: ['terms-pub'], queryFn: () => get<any>('/ojt-terms').catch(() => null) })
  if (edit && (existing.isLoading || existing.isError)) return <Async q={existing}>{() => null}</Async>
  const termList = terms.data ? itemsOf<any>(terms.data) : []
  const currentTermId = termList.find((t: any) => t.isCurrent)?.termId ?? termList[0]?.termId
  return <PostingForm key={existing.data?.postingId ?? 'new'} ex={existing.data} majors={majors.data?.items ?? []} skills={skills.data?.items ?? []} terms={termList} termId={currentTermId} nav={nav} postingId={postingId} readOnly={readOnly} />
}

function CatalogPicker({ label, searchLabel, options, value, onChange, error }: {
  label: string
  searchLabel: string
  options: Catalog['items']
  value: (string | number)[]
  onChange: (value: string[]) => void
  error?: string
}) {
  const { tr } = useI18n()
  const [search, setSearch] = useState('')
  const selected = value.map(String)
  const filtered = options.filter((option) => `${option.code ?? ''} ${option.name}`.toLocaleLowerCase().includes(search.trim().toLocaleLowerCase()))
  return <fieldset className="min-w-0 flex flex-col gap-gutter-xs">
    <legend className="font-label text-label-md text-on-surface-body">{label} <span className="text-error">*</span></legend>
    <div className="rounded border border-border-steel bg-surface overflow-hidden">
      <div className="p-3 border-b border-border-hairline">
        <Input type="search" aria-label={searchLabel} placeholder={searchLabel} value={search} onChange={(event) => setSearch(event.target.value)} />
      </div>
      <div className="max-h-48 overflow-y-auto p-2" aria-label={label}>
        {filtered.length === 0 ? <p className="px-2 py-3 text-body-md text-on-surface-muted">{tr('Không tìm thấy kết quả', 'No results found')}</p> : filtered.map((option) => {
          const id = String(option.itemId ?? option.id)
          return <label key={id} className="flex items-start gap-3 rounded px-2 py-2 cursor-pointer hover:bg-surface-subtle text-body-md text-on-surface-body">
            <input type="checkbox" className="mt-1 accent-fpt-orange" checked={selected.includes(id)} onChange={(event) => onChange(event.target.checked ? [...selected, id] : selected.filter((item) => item !== id))} />
            <span>{option.code ? `${option.code} — ` : ''}{option.name}</span>
          </label>
        })}
      </div>
      <div className="border-t border-border-hairline px-3 py-2 text-body-md text-on-surface-muted" aria-live="polite">
        {selected.length ? tr(`Đã chọn ${selected.length}`, `${selected.length} selected`) : tr('Chưa chọn mục nào', 'Nothing selected')}
      </div>
    </div>
    {error && <span role="alert" className="text-body-md text-error">{error}</span>}
  </fieldset>
}

function PostingForm({ ex, majors, skills, terms, nav, postingId, termId, readOnly }: any) {
  const { tr } = useI18n()
  const postSchema = z.object({
    ojtTermId: z.coerce.number().optional(),
    postingTitle: z.string().trim().min(5, tr('Tối thiểu 5 ký tự', 'Minimum 5 characters')).max(200, tr('Tối đa 200 ký tự', 'Maximum 200 characters')),
    jobDescriptionText: z.string().trim().min(20, tr('Mô tả tối thiểu 20 ký tự', 'Description must be at least 20 characters')).max(5000, tr('Tối đa 5000 ký tự', 'Maximum 5000 characters')),
    requirementText: z.string().trim().min(10, tr('Yêu cầu ứng viên tối thiểu 10 ký tự', 'Requirements must be at least 10 characters')).max(3000, tr('Tối đa 3000 ký tự', 'Maximum 3000 characters')),
    workMode: z.enum(['ONSITE', 'ONLINE', 'HYBRID']),
    workLocationText: z.string().trim().min(5, tr('Địa điểm làm việc tối thiểu 5 ký tự', 'Work location must be at least 5 characters')).max(300, tr('Tối đa 300 ký tự', 'Maximum 300 characters')),
    weeklyHourCount: z.coerce.number().int(tr('Nhập số giờ nguyên', 'Enter a whole number of hours')).min(20, tr('Số giờ mỗi tuần phải từ 20 đến 48', 'Hours per week must be between 20 and 48')).max(48, tr('Số giờ mỗi tuần phải từ 20 đến 48', 'Hours per week must be between 20 and 48')),
    quotaCount: z.coerce.number().int(tr('Chỉ tiêu phải là số nguyên', 'Quota must be a whole number')).min(1, tr('Chỉ tiêu tối thiểu là 1', 'Quota must be at least 1')),
    deadlineAt: z.string().min(1, tr('Chọn hạn nộp', 'Select deadline')).refine(
      (value) => !value || (Number.isFinite(Date.parse(value)) && new Date(value).getTime() > Date.now()),
      tr('Hạn nộp phải sau thời điểm hiện tại', 'The deadline must be in the future'),
    ),
    minimumGpa: z.union([
      z.literal(''),
      z.coerce.number().min(0, tr('GPA phải từ 0 đến 4', 'GPA must be between 0 and 4')).max(4, tr('GPA phải từ 0 đến 4', 'GPA must be between 0 and 4')),
    ]).optional(),
    hasAllowance: z.boolean().optional(), allowanceAmount: z.coerce.number().min(0, tr('Trợ cấp không được âm', 'Allowance cannot be negative')).max(9999999999.99, tr('Trợ cấp vượt giới hạn', 'Allowance exceeds the limit')).optional(),
    contactName: z.string().max(150, tr('Tối đa 150 ký tự', 'Maximum 150 characters')).optional(),
    contactEmail: z.string().email(tr('Email không hợp lệ', 'Invalid email')).max(254, tr('Tối đa 254 ký tự', 'Maximum 254 characters')).or(z.literal('')).optional(),
    contactPhone: z.string().max(20, tr('Tối đa 20 ký tự', 'Maximum 20 characters')).optional(),
    majorIds: z.array(z.coerce.number()).min(1, tr('Chọn ít nhất một ngành', 'Select at least one major')), skillIds: z.array(z.coerce.number()).min(1, tr('Chọn ít nhất một kỹ năng', 'Select at least one skill')),
  })
  const { register, control, handleSubmit, watch, formState: { errors } } = useForm<any>({
    resolver: zodResolver(postSchema) as any,
    mode: 'onChange',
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
  const now = new Date()
  const minimumDeadline = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
  const canPublish = !!postingId && (!ex || ex.postingStatus === 'DRAFT')
  return <>
    <Heading back={<BackLink to="/recruiter/postings" label={tr('Quay lại tin tuyển dụng', 'Back to job postings')} />} title={readOnly ? tr('Chi tiết tin tuyển dụng', 'Job posting details') : postingId ? tr('Sửa tin tuyển dụng', 'Edit Job Posting') : tr('Soạn tin tuyển dụng', 'Create Job Posting')} />
    <div className="grid lg:grid-cols-12 gap-gutter-lg items-start">
      <Panel soft className="lg:col-span-8">
        <form id="posting-form" noValidate className="flex flex-col gap-gutter-lg" onSubmit={handleSubmit((v) => {
          if (ex?.postingStatus === 'PUBLISHED' && !confirm(tr('Tin có thể chuyển sang chờ duyệt sau khi cập nhật. Bạn muốn tiếp tục?', 'This posting may require approval again after updating. Continue?'))) return
          save.mutate(v)
        })}>
          <fieldset disabled={readOnly} className="flex flex-col gap-gutter-lg min-w-0">
          <FormSection title={tr('1. Thông tin vị trí', '1. Position Details')} first>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
              <div className="md:col-span-2"><Field label={tr('Tiêu đề vị trí', 'Position title')} required error={errors.postingTitle?.message as string}><Input {...register('postingTitle')} /></Field></div>
              {terms?.length > 0 && <Field label={tr('Kỳ OJT', 'OJT Term')} required><Select {...register('ojtTermId')}>{terms.map((t: any) => <option key={t.termId} value={t.termId}>{t.termName} ({t.termCode}){t.isCurrent ? tr(' · Hiện tại', ' · Current') : ''}</option>)}</Select></Field>}
              <Field label={tr('Hình thức làm việc', 'Work mode')} required error={errors.workMode?.message as string}><Select {...register('workMode')}><option value="ONSITE">{tr('Tại chỗ', 'Onsite')}</option><option value="ONLINE">{tr('Từ xa', 'Remote')}</option><option value="HYBRID">{tr('Kết hợp', 'Hybrid')}</option></Select></Field>
              <Field label={tr('Địa điểm làm việc', 'Work location')} required error={errors.workLocationText?.message as string}><Input {...register('workLocationText')} /></Field>
              <Field label={tr('Số giờ / tuần', 'Hours / week')} required error={errors.weeklyHourCount?.message as string}><Input type="number" className="tabular" {...register('weeklyHourCount')} /></Field>
              <div className="md:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-gutter-md items-start">
                <Controller name="majorIds" control={control} render={({ field }) => <CatalogPicker label={tr('Ngành', 'Majors')} searchLabel={tr('Tìm ngành', 'Search majors')} options={majors} value={field.value ?? []} onChange={field.onChange} error={errors.majorIds?.message as string} />} />
                <Controller name="skillIds" control={control} render={({ field }) => <CatalogPicker label={tr('Kỹ năng yêu cầu', 'Required skills')} searchLabel={tr('Tìm kỹ năng', 'Search skills')} options={skills} value={field.value ?? []} onChange={field.onChange} error={errors.skillIds?.message as string} />} />
              </div>
              <div className="md:col-span-2"><Field label={tr('Mô tả công việc', 'Job description')} required error={errors.jobDescriptionText?.message as string}><Textarea className="min-h-[120px]" {...register('jobDescriptionText')} /></Field></div>
              <div className="md:col-span-2"><Field label={tr('Yêu cầu ứng viên', 'Candidate requirements')} required error={errors.requirementText?.message as string}><Textarea {...register('requirementText')} /></Field></div>
            </div>
          </FormSection>
          <FormSection title={tr('2. Chỉ tiêu & điều kiện', '2. Quota & Requirements')}>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md items-end">
              <Field label={tr('Chỉ tiêu', 'Quota')} required error={errors.quotaCount?.message as string}><Input type="number" className="tabular" {...register('quotaCount')} /></Field>
              <Field label={tr('Hạn nộp', 'Deadline')} required error={errors.deadlineAt?.message as string}><Input type="datetime-local" min={minimumDeadline} className="tabular" {...register('deadlineAt')} /></Field>
              <Field label={tr('GPA tối thiểu (0–4)', 'Minimum GPA (0–4)')} error={errors.minimumGpa?.message as string}><Input type="number" step="0.01" min="0" max="4" aria-invalid={!!errors.minimumGpa} placeholder={tr('Không bắt buộc', 'Optional')} className="tabular" {...register('minimumGpa')} /></Field>
              <label className="flex items-center gap-gutter-sm h-11 font-label text-label-md text-on-surface-body"><input type="checkbox" {...register('hasAllowance')} />{tr('Có trợ cấp', 'With allowance')}</label>
              {has && <Field label={tr('Trợ cấp (VNĐ/tháng)', 'Allowance (VND/month)')} error={errors.allowanceAmount?.message as string}><Input type="number" className="tabular" {...register('allowanceAmount', { shouldUnregister: true })} /></Field>}
            </div>
          </FormSection>
          <FormSection title={tr('3. Thông tin liên hệ', '3. Contact Information')}>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
              <Field label={tr('Người liên hệ', 'Contact person')} error={errors.contactName?.message as string}><Input {...register('contactName')} /></Field>
              <Field label="Email" error={errors.contactEmail?.message as string}><Input {...register('contactEmail')} /></Field>
              <Field label={tr('Số điện thoại', 'Phone number')} error={errors.contactPhone?.message as string}><Input placeholder={tr('VD: 0909123456', 'e.g. 0909123456')} {...register('contactPhone')} /></Field>
            </div>
          </FormSection>
          </fieldset>
        </form>
      </Panel>
      <aside className="lg:col-span-4 lg:sticky lg:top-24 flex flex-col gap-gutter-lg">
        <SideCard className="shadow-card">
          {!readOnly && <Button type="submit" form="posting-form" full loading={save.isPending}>{postingId && ex?.postingStatus === 'PUBLISHED' ? tr('Lưu thay đổi', 'Save changes') : tr('Lưu bản nháp', 'Save draft')}</Button>}
          {!readOnly && canPublish && <Button variant="secondary" full loading={publish.isPending} onClick={() => publish.mutate()}>{tr('Gửi duyệt / Công bố', 'Submit / Publish')}</Button>}
          <Link to="/recruiter/postings"><Button type="button" variant="ghost" full>{tr('Hủy', 'Cancel')}</Button></Link>
        </SideCard>
        <div id="jd-analysis"><SideCard>
          <div className="flex items-center justify-between gap-2">
            <h2 className="flex items-center gap-gutter-sm font-headline text-headline-sm text-on-surface"><Icon name="auto_awesome" className="text-primary" />{tr('Phân tích JD', 'JD Analysis')}</h2>
            {postingId && review && <Button size="sm" variant="ghost" loading={jd.isPending} onClick={() => jd.mutate()}>{tr('Chấm lại', 'Re-evaluate')}</Button>}
          </div>
          {!postingId && <p className="text-body-md text-on-surface-muted">{tr('Lưu bản nháp để AI đánh giá JD so với mặt bằng sinh viên kỳ OJT.', 'Save as draft for AI to evaluate your JD against the OJT student pool.')}</p>}
          {postingId && !review && <Button variant="secondary" full icon="auto_awesome" loading={jd.isPending} onClick={() => jd.mutate()}>{tr('Đánh giá JD bằng AI', 'Evaluate JD with AI')}</Button>}
          {review && <JdReview r={review} />}
        </SideCard></div>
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
