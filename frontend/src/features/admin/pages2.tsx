import { ReactNode, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { z } from 'zod'
import { Banner, Button, Card, Empty, Field, Icon, Input, Modal, PageHeader, Pagination, PdfViewer, Pill, Select, StatusBadge, Table, Tabs, Td, Textarea } from '../../components/ui'
import { AiSummaryList } from '../../components/AiText'
import { Async, useAct } from '../../lib/hooks'
import { apiError, del, get, http, itemsOf, Paged, patch, post, put } from '../../lib/api'
import { fmtDate, fmtDateTime } from '../../lib/format'
import { toast } from '../../lib/toast'
import { trStatic, useI18n } from '../../lib/i18n'
import { isDocMandatory } from './adminAdapter'

/* ---------- helpers ---------- */
const toLocalInput = (iso?: string | null) => { if (!iso) return ''; const d = new Date(iso); return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16) }
const toIso = (v: string) => (v ? new Date(v).toISOString() : undefined)
type Errs = Record<string, string>
/** Chạy Zod, trả về lỗi theo trường (hoặc null nếu hợp lệ). */
function check<T>(schema: z.ZodType<T>, v: unknown): { data?: T; errs: Errs } {
  const r = schema.safeParse(v)
  if (r.success) return { data: r.data, errs: {} }
  const errs: Errs = {}; r.error.issues.forEach((i) => { const k = String(i.path[0] ?? '_'); errs[k] ??= i.message })
  return { errs }
}
/** details[] của server (ERR_VALIDATION) → lỗi theo trường; lỗi khác → toast. */
function serverErrs(e: unknown, set: (e: Errs) => void) {
  const er = apiError(e)
  if (er.statusCode === 400 && er.details?.length) { const m: Errs = {}; er.details.forEach((d) => { if (d.field) m[d.field] = d.message ?? '' }); set(m) }
  else if (er.statusCode >= 500 || er.statusCode === 0) toast.error(trStatic('Lỗi hệ thống, vui lòng thử lại', 'System error, please try again'))
  else toast.error(er.message)
  return er
}
const useTerms = () => useQuery({ queryKey: ['adm-terms-all'], queryFn: () => get<Paged<any>>('/admin/terms', { pageSize: 100 }) })
const CurrentTermHint = () => {
  const { tr } = useI18n()
  return <Banner tone="info">{tr('Thay đổi chỉ áp dụng cho giao dịch mới (BR-ADM-CFG-002).', 'Changes apply only to new transactions (BR-ADM-CFG-002).')}</Banner>
}

/* ================= SCR-22 Dashboard (bố cục theo Stitch scr_22) ================= */
const BAR: Record<string, { vi: string; en: string; text: string; bar: string }> = {
  PLACED: { vi: 'PLACED (Đã chốt vị trí)', en: 'PLACED (Placement confirmed)', text: 'text-success', bar: 'bg-fpt-green' },
  ACTIVE: { vi: 'ACTIVE (Đang phỏng vấn / chờ Offer)', en: 'ACTIVE (Interviewing / awaiting Offer)', text: 'text-fpt-blue', bar: 'bg-fpt-blue' },
  ELIGIBLE: { vi: 'ELIGIBLE (Chưa nộp đơn)', en: 'ELIGIBLE (Not yet applied)', text: 'text-on-primary-tint', bar: 'bg-fpt-orange' },
  AWAITING_ASSIGNMENT: { vi: 'AWAITING_ASSIGNMENT (Cần P. QHDN phân bổ)', en: 'AWAITING_ASSIGNMENT (Needs Industry Relations assignment)', text: 'text-warning', bar: 'bg-warning' },
  INELIGIBLE: { vi: 'INELIGIBLE (Không đủ điều kiện)', en: 'INELIGIBLE (Ineligible)', text: 'text-on-surface-muted', bar: 'bg-border-steel' },
}
export function AdminDashboardPage() {
  const { tr } = useI18n()
  const q = useQuery({ queryKey: ['adm-overview'], queryFn: () => get<any>('/admin/statistics/overview') })
  const orgAll = useQuery({ queryKey: ['adm-orgs-count'], queryFn: () => get<Paged<any>>('/admin/organizations', { page: 1, pageSize: 1 }) })
  const orgPend = useQuery({ queryKey: ['adm-orgs-pend-count'], queryFn: () => get<Paged<any>>('/admin/organizations', { page: 1, pageSize: 1, status: 'PENDING' }) })
  const postPend = useQuery({ queryKey: ['adm-posts-pend-count'], queryFn: () => get<any>('/admin/job-postings', { page: 1, pageSize: 1, status: 'PENDING_APPROVAL' }) })
  const propPend = useQuery({ queryKey: ['adm-props-pend-count'], queryFn: () => get<Paged<any>>('/admin/proposals', { page: 1, pageSize: 1, status: 'SUBMITTED' }) })
  const open = useQuery({ queryKey: ['adm-open-postings'], queryFn: () => get<any>('/admin/job-postings', { page: 1, pageSize: 50, status: 'PUBLISHED' }) })

  const pendingOrgs = orgPend.data?.totalItems ?? 0
  const pendingPosts = postPend.data?.totalItems ?? 0
  const pendingProps = propPend.data?.totalItems ?? 0
  const totalPending = pendingOrgs + pendingPosts + pendingProps

  const kpi = (label: string, value: ReactNode, note: string, badge?: ReactNode) => (
    <div key={label} className="bg-surface border border-border-warm rounded-xl p-gutter-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-xs">
      <span className="font-label text-label-sm text-on-surface-secondary uppercase">{label}</span>
      <div className="flex items-baseline gap-gutter-sm"><span className="font-headline text-display-lg text-on-surface tabular-nums">{value}</span>{badge}</div>
      <span className="font-body text-label-sm text-on-surface-muted">{note}</span>
    </div>
  )
  const panel = 'bg-surface border border-border-warm rounded-xl p-gutter-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-md'
  return <>
    <PageHeader title={tr('Bảng điều khiển Quản trị OJT', 'OJT Admin Dashboard')} subtitle={tr('Theo dõi tiến độ phân bổ sinh viên và hàng chờ phê duyệt.', 'Monitor student placement progress and approval queues.')}
      action={<div className="flex flex-wrap gap-gutter-sm">
        {q.data && <Link to={`/admin/terms/${q.data.termId}/fap-export`}><Button variant="secondary" icon="download">{tr('Xuất báo cáo', 'Export Report')}</Button></Link>}
        <Link to="/admin/organizations"><Button>{tr('Duyệt chờ xử lý', 'Pending Approvals')}{totalPending > 0 ? ` (${totalPending})` : ''}</Button></Link></div>} />
    <Async q={q} rows={2}>{(d) => {
      const enr = d?.enrollments
      const pos = d?.postings
      const app = d?.applications
      if (!d || !enr) return <Empty text={tr('Chưa có dữ liệu thống kê trong kỳ', 'No statistics available for this term')} icon="monitoring" />
      const totalStudents = enr.total ?? 0
      const dist = [
        { status: 'PLACED', count: enr.placed ?? 0 },
        { status: 'ACTIVE', count: enr.active ?? 0 },
        { status: 'ELIGIBLE', count: enr.eligible ?? 0 },
        { status: 'AWAITING_ASSIGNMENT', count: enr.awaitingAssignment ?? 0 },
        { status: 'INELIGIBLE', count: enr.ineligible ?? 0 },
      ]
      return <>
        <section aria-label={tr('Chỉ số tổng quan kỳ OJT', 'OJT Term KPIs')} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-gutter-md">
          {kpi(tr('Tổng sinh viên', 'Total Students'), totalStudents, `${tr('Kỳ', 'Term')} ${d.termCode} · ${app?.total ?? 0} ${tr('đơn', 'apps')}`)}
          {kpi(tr('Tổng doanh nghiệp', 'Total Partners'), orgAll.data?.totalItems ?? 0, `${pendingProps} ${tr('đề xuất chờ duyệt', 'proposals pending')}`, pendingOrgs > 0 ? <Pill tone="warning">{pendingOrgs} {tr('chờ duyệt', 'pending')}</Pill> : undefined)}
          {kpi(tr('Vị trí còn chỗ', 'Remaining Quota'), `${pos?.remainingQuota ?? 0}/${pos?.totalQuota ?? 0}`, `${pos?.publishedCount ?? 0} ${tr('tin mở', 'open')} · ${pendingPosts} ${tr('chờ duyệt', 'pending')}`)}
          {kpi(tr('SV đã chốt (PLACED)', 'Placed Students'), enr.placed ?? 0, tr('Tỷ lệ chốt vị trí', 'Placement rate'), <span className="px-2 py-0.5 rounded-full bg-success-bg border border-success-border text-success font-label text-label-sm tabular-nums">{enr.placementRatePercent ?? 0}%</span>)}
        </section>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-gutter-lg items-start">
          <section aria-label={tr('Phân bố trạng thái sinh viên', 'Student Status Distribution')} className={panel}>
            <h2 className="font-headline text-headline-sm text-on-surface">{tr('Phân bố trạng thái sinh viên', 'Student Status Distribution')} ({totalStudents} {tr('SV', 'students')})</h2>
            <div className="flex flex-col gap-gutter-md">{dist.map((r) => {
              const m = BAR[r.status]; const pct = totalStudents > 0 ? (r.count / totalStudents) * 100 : 0
              return <div key={r.status} className="flex flex-col gap-1">
                <div className="flex items-center justify-between font-label text-label-sm"><span className="text-on-surface">{tr(m.vi, m.en)}</span><span className={`${m.text} tabular-nums`}>{r.count} ({pct.toFixed(1)}%)</span></div>
                <div className="h-2.5 w-full rounded-full bg-surface-subtle overflow-hidden"><div className={`h-full rounded-full ${m.bar}`} style={{ width: `${Math.max(pct, r.count > 0 ? 2 : 0)}%` }} /></div></div>
            })}</div>
          </section>
          <section aria-label={tr('Tin đang mở gần hạn', 'Closing Soon Postings')} className={panel}>
            <div className="flex items-center justify-between gap-gutter-sm"><h2 className="font-headline text-headline-sm text-on-surface">{tr('Tin đang mở gần hạn', 'Closing Soon Postings')}</h2><Link to="/admin/postings" className="font-label text-label-sm text-primary hover:underline whitespace-nowrap">{tr('Xem tất cả →', 'View all →')}</Link></div>
            <div className="overflow-x-auto"><table className="w-full text-left border-collapse">
              <thead><tr className="border-b border-border-hairline">{[tr('Vị trí', 'Position'), tr('Đơn vị', 'Organization'), tr('Chỉ tiêu', 'Quota'), tr('Hạn nộp', 'Deadline')].map((h, i) => <th key={h} className={`py-2 font-label text-label-sm text-on-surface-secondary uppercase ${i === 3 ? 'pl-3 text-right' : 'pr-3'}`}>{h}</th>)}</tr></thead>
              <tbody className="divide-y divide-border-hairline">{[...(open.data?.items ?? [])].sort((a: any, b: any) => +new Date(a.deadlineAt) - +new Date(b.deadlineAt)).slice(0, 5).map((p: any) => (
                <tr key={p.postingId}><td className="py-3 pr-3 font-label text-label-md text-on-surface max-w-[220px] truncate">{p.postingTitle}</td><td className="py-3 pr-3 font-body text-body-md text-on-surface-secondary max-w-[160px] truncate">{p.organizationName}</td>
                  <td className="py-3 pr-3 font-label text-label-md text-on-primary-tint tabular-nums">{p.quotaCount}</td><td className="py-3 pl-3 font-body text-body-md text-on-surface-secondary text-right tabular-nums">{fmtDate(p.deadlineAt)}</td></tr>))}</tbody></table></div>
          </section>
        </div></>
    }}</Async>
  </>
}

/* ================= SCR-27 Danh mục ================= */
export function AdminCatalogsPage() {
  const { tr } = useI18n()
  const catSchema = (t: string) => z.object({
    code: t === 'majors' ? z.string().regex(/^[A-Z0-9_]{2,20}$/, tr('2..20 ký tự viết hoa', '2..20 uppercase characters')) : z.string().optional(),
    name: z.string().trim().min(t === 'majors' ? 2 : 1, tr('Nhập tên', 'Enter name')).max(t === 'majors' ? 150 : 100, tr('Tên quá dài', 'Name is too long')),
    category: z.string().max(30, tr('Tối đa 30 ký tự', 'Max 30 characters')).optional(),
  })
  const [type, setType] = useState<'majors' | 'skills'>('majors')
  const [kw, setKw] = useState('')
  const q = useQuery({ queryKey: ['adm-cat', type], queryFn: () => get<any>(`/catalogs/${type}`, { includeInactive: true }) })
  const [edit, setEdit] = useState<any>(null) // {} = tạo mới
  const [f, setF] = useState({ code: '', name: '', category: '' }); const [errs, setErrs] = useState<Errs>({})
  const open = (it: any) => { const id = it.itemId ?? it.id; setEdit({ ...it, itemId: id }); setErrs({}); setF({ code: it.code ?? '', name: it.name ?? '', category: it.category ?? '' }) }
  const save = useAct((v: { id?: number; body: any }) => v.id ? put(`/admin/catalogs/${type}/${v.id}`, v.body) : post(`/admin/catalogs/${type}`, v.body),
    { ok: tr('Đã lưu danh mục', 'Catalog item saved'), invalidate: [['adm-cat']], onDone: () => setEdit(null), onError: (e) => serverErrs(e, setErrs) })
  const toggle = useAct((it: any) => put(`/admin/catalogs/${type}/${it.itemId ?? it.id}`, { code: it.code, name: it.name, category: it.category, isActive: !it.isActive }), { ok: tr('Đã cập nhật', 'Updated'), invalidate: [['adm-cat']] })
  const submit = () => {
    const { data, errs: e } = check(catSchema(type), f); setErrs(e); if (!data) return
    save.mutate({ id: edit.itemId, body: { ...(type === 'majors' ? { code: data.code } : { category: data.category || undefined }), name: data.name, isActive: edit.isActive ?? true } })
  }
  return <>
    <PageHeader title={tr('Danh mục Ngành & Kỹ năng', 'Majors & Skills Catalogs')} subtitle={tr('Chuẩn hóa mã ngành đào tạo và từ điển kỹ năng dùng chung toàn hệ thống.', 'Standardize major codes and shared skill dictionary.')} action={<Button icon="add" onClick={() => open({})}>{tr('Thêm mục', 'Add item')}</Button>} />
    <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
      <div className="max-w-[360px]"><Tabs value={type} onChange={(v) => { setType(v); setKw('') }} items={[{ id: 'majors', label: tr('Ngành học', 'Majors') }, { id: 'skills', label: tr('Kỹ năng', 'Skills') }]} /></div>
      <div className="w-60"><Input placeholder={tr('Tìm theo mã hoặc tên…', 'Search by code or name…')} value={kw} onChange={(e) => setKw(e.target.value)} /></div>
    </div>
    <Async q={q}>{(d) => {
      const filtered = (d.items ?? []).filter((it: any) => !kw.trim() || `${it.code ?? ''} ${it.name} ${it.category ?? ''}`.toLowerCase().includes(kw.trim().toLowerCase()))
      return filtered.length === 0 ? <Empty text={tr('Chưa có dữ liệu danh mục', 'No catalog items yet')} /> :
        <Table head={type === 'majors' ? [tr('Mã ngành', 'Major Code'), tr('Tên ngành', 'Major Name'), tr('Đang sử dụng', 'Usage'), tr('Trạng thái', 'Status'), ''] : [tr('Tên kỹ năng', 'Skill Name'), tr('Nhóm', 'Category'), tr('Đang sử dụng', 'Usage'), tr('Trạng thái', 'Status'), '']}>{filtered.map((it: any) => {
          const id = it.itemId ?? it.id
          return (
            <tr key={id}>{type === 'majors' ? <><Td className="font-mono text-mono-sm">{it.code}</Td><Td className="font-label">{it.name}</Td></> : <><Td className="font-label">{it.name}</Td><Td>{it.category ? <Pill>{it.category}</Pill> : '—'}</Td></>}
              <Td className="tabular text-on-surface-muted">{it.usageCount ?? 0} {tr('lượt', 'uses')}</Td>
              <Td><StatusBadge status={it.isActive ? 'ACTIVE' : 'LOCKED'} /></Td>
              <Td><div className="flex gap-gutter-xs justify-end"><Button size="sm" variant="secondary" onClick={() => open(it)}>{tr('Sửa', 'Edit')}</Button><Button size="sm" variant={it.isActive ? 'danger' : 'secondary'} loading={toggle.isPending} onClick={() => toggle.mutate(it)}>{it.isActive ? tr('Ẩn', 'Hide') : tr('Bật', 'Enable')}</Button></div></Td></tr>
          )
        })}</Table>
    }}</Async>
    <Modal open={!!edit} title={edit?.itemId ? tr('Sửa mục', 'Edit Item') : tr('Thêm mục', 'Add Item')} onClose={() => setEdit(null)} footer={<><Button variant="secondary" onClick={() => setEdit(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={save.isPending} onClick={submit}>{tr('Lưu', 'Save')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        {type === 'majors' && <Field label={tr('Mã ngành', 'Major code')} required error={errs.code}><Input value={f.code} onChange={(e) => setF({ ...f, code: e.target.value.toUpperCase() })} /></Field>}
        <Field label={tr('Tên', 'Name')} required error={errs.name}><Input value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} /></Field>
        {type === 'skills' && <Field label={tr('Nhóm', 'Category')} error={errs.category} hint={tr('Ví dụ LANGUAGE, FRAMEWORK, SOFT_SKILL', 'e.g. LANGUAGE, FRAMEWORK, SOFT_SKILL')}><Input value={f.category} onChange={(e) => setF({ ...f, category: e.target.value })} /></Field>}
      </div></Modal>
  </>
}

/* ================= SCR-27 Kỳ OJT ================= */
const MILESTONES: Record<string, { vi: string; en: string }> = {
  ORIENTATION: { vi: 'Định hướng', en: 'Orientation' },
  REGISTRATION_OPEN: { vi: 'Mở đăng ký', en: 'Registration Open' },
  REGISTRATION_CLOSE: { vi: 'Đóng đăng ký', en: 'Registration Close' },
  INTERVIEW_PERIOD: { vi: 'Giai đoạn PV', en: 'Interview Period' },
  OFFER_DEADLINE: { vi: 'Hạn Offer', en: 'Offer Deadline' },
  OJT_START: { vi: 'Bắt đầu OJT', en: 'OJT Start' },
  OJT_END: { vi: 'Kết thúc OJT', en: 'OJT End' },
}
interface MsRow { milestoneType: string; startsAt: string; endsAt: string; descriptionText?: string }
export function AdminTermsPage() {
  const { tr } = useI18n()
  const termSchema = z.object({ termCode: z.string().min(2, tr('2..20 ký tự', '2..20 chars')).max(20).optional(), termName: z.string().trim().min(2, tr('2..100 ký tự', '2..100 chars')).max(100), startsAt: z.string().min(1, tr('Chọn thời điểm', 'Select start time')), endsAt: z.string().min(1, tr('Chọn thời điểm', 'Select end time')) })
    .refine((v) => !v.startsAt || !v.endsAt || new Date(v.endsAt) > new Date(v.startsAt), { path: ['endsAt'], message: tr('Phải sau thời điểm bắt đầu', 'Must be after start time') })
  const [page, setPage] = useState(1)
  const q = useQuery({ queryKey: ['adm-terms', page], queryFn: () => get<Paged<any>>('/admin/terms', { page, pageSize: 10 }) })
  const [edit, setEdit] = useState<any>(null); const [sets, setSets] = useState<any>(null)
  const [f, setF] = useState<any>({}); const [ms, setMs] = useState<MsRow[]>([]); const [errs, setErrs] = useState<Errs>({}); const [stg, setStg] = useState<any[]>([])
  const inv = [['adm-terms'], ['adm-terms-all'], ['adm-overview']]
  const open = (t: any) => { setEdit(t); setErrs({}); setF({ termCode: t.termCode ?? '', termName: t.termName ?? '', startsAt: toLocalInput(t.startsAt), endsAt: toLocalInput(t.endsAt), isCurrent: !!t.isCurrent }); setMs((t.milestones ?? []).map((m: any) => ({ milestoneType: m.milestoneType, startsAt: toLocalInput(m.startsAt), endsAt: toLocalInput(m.endsAt), descriptionText: m.descriptionText ?? '' }))) }
  const save = useAct((v: { id?: number; body: any }) => v.id ? put(`/admin/terms/${v.id}`, v.body) : post('/admin/terms', v.body), { ok: tr('Đã lưu kỳ OJT', 'OJT term saved'), invalidate: inv, onDone: () => setEdit(null), onError: (e) => serverErrs(e, setErrs) })
  const saveSettings = useAct((v: { id: number; settings: any[] }) => put(`/admin/terms/${v.id}/settings`, { settings: v.settings }), { ok: tr('Đã lưu tham số kỳ', 'Term settings saved'), invalidate: inv, onDone: () => setSets(null), onError: (e) => serverErrs(e, () => undefined) })
  const submit = () => {
    const { data, errs: e } = check(termSchema, { ...(edit.termId ? {} : { termCode: f.termCode }), termName: f.termName, startsAt: f.startsAt, endsAt: f.endsAt })
    const bad = ms.findIndex((m) => !m.startsAt || (m.endsAt && new Date(m.endsAt) < new Date(m.startsAt)))
    if (bad >= 0) { const mt = MILESTONES[ms[bad].milestoneType]; e.milestones = tr(`Mốc “${mt?.vi ?? ms[bad].milestoneType}” chưa hợp lệ`, `Milestone “${mt?.en ?? ms[bad].milestoneType}” is invalid`) }
    if (!ms.length) e.milestones = tr('Cần ít nhất một mốc thời gian', 'At least one milestone is required')
    setErrs(e); if (!data || Object.keys(e).length) return
    const body = { ...(edit.termId ? {} : { termCode: data.termCode }), termName: data.termName, startsAt: toIso(data.startsAt), endsAt: toIso(data.endsAt), isCurrent: !!f.isCurrent,
      milestones: ms.map((m) => ({ milestoneType: m.milestoneType, startsAt: toIso(m.startsAt), endsAt: toIso(m.endsAt), descriptionText: m.descriptionText || undefined })) }
    save.mutate({ id: edit.termId, body })
  }
  const setMsAt = (i: number, patch: Partial<MsRow>) => setMs(ms.map((m, j) => (j === i ? { ...m, ...patch } : m)))
  return <>
    <PageHeader title={tr('Kỳ OJT', 'OJT Terms')} subtitle={tr('Kỳ thực tập, mốc thời gian và tham số.', 'Internship terms, milestones, and parameters.')} action={<Button icon="add" onClick={() => open({})}>{tr('Tạo kỳ', 'Create term')}</Button>} />
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Chưa có kỳ OJT nào', 'No OJT terms yet')} icon="event" /> : <>
      <div className="flex flex-col gap-gutter-md">{d.items.map((t: any) => (
        <Card key={t.termId} className="flex flex-col gap-gutter-md">
          <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
            <div><div className="flex flex-wrap items-center gap-gutter-sm"><h2 className="font-headline text-headline-sm">{t.termName}</h2><span className="font-mono text-mono-sm text-on-surface-muted">{t.termCode}</span>{t.isCurrent && <Pill tone="success">{tr('Kỳ hiện tại', 'Current term')}</Pill>}{t.studentCount != null && <Pill>{t.studentCount} {tr('SV', 'students')}</Pill>}{t.postingCount != null && <Pill>{t.postingCount} {tr('tin', 'postings')}</Pill>}</div>
              <p className="text-body-md text-on-surface-muted">{fmtDate(t.startsAt)} – {fmtDate(t.endsAt)}</p></div>
            <div className="flex flex-wrap gap-gutter-xs">
              <Link to={`/admin/terms/${t.termId}/eligible-students`}><Button size="sm" variant="secondary" icon="groups">{tr('Sinh viên', 'Students')}</Button></Link>
              <Link to={`/admin/terms/${t.termId}/fap-export`}><Button size="sm" variant="secondary" icon="upload_file">{tr('Xuất FAP', 'FAP Export')}</Button></Link>
              <Button size="sm" variant="secondary" onClick={() => { setSets(t); setStg((t.settings ?? []).map((s: any) => ({ ...s }))) }}>{tr('Tham số', 'Settings')}</Button>
              <Button size="sm" onClick={() => open(t)}>{tr('Sửa', 'Edit')}</Button></div></div>
          {!!t.milestones?.length && <Table head={[tr('Mốc', 'Milestone'), tr('Bắt đầu', 'Starts'), tr('Kết thúc', 'Ends')]}>{t.milestones.map((m: any, i: number) => <tr key={i}><Td className="font-label">{MILESTONES[m.milestoneType] ? tr(MILESTONES[m.milestoneType].vi, MILESTONES[m.milestoneType].en) : m.milestoneType}</Td><Td>{fmtDateTime(m.startsAt)}</Td><Td>{fmtDateTime(m.endsAt)}</Td></tr>)}</Table>}
        </Card>))}</div>
      <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} /></>}</Async>

    <Modal open={!!edit} maxWidth={720} title={edit?.termId ? tr('Sửa kỳ OJT', 'Edit OJT Term') : tr('Tạo kỳ OJT', 'Create OJT Term')} onClose={() => setEdit(null)} footer={<><Button variant="secondary" onClick={() => setEdit(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={save.isPending} onClick={submit}>{tr('Lưu', 'Save')}</Button></>}>
      <div className="flex flex-col gap-gutter-md max-h-[60vh] overflow-y-auto pr-1">
        {!edit?.termId && <Field label={tr('Mã kỳ', 'Term code')} required error={errs.termCode}><Input value={f.termCode ?? ''} onChange={(e) => setF({ ...f, termCode: e.target.value.toUpperCase() })} /></Field>}
        <Field label={tr('Tên kỳ', 'Term name')} required error={errs.termName}><Input value={f.termName ?? ''} onChange={(e) => setF({ ...f, termName: e.target.value })} /></Field>
        <div className="grid grid-cols-2 gap-gutter-md">
          <Field label={tr('Bắt đầu', 'Starts at')} required error={errs.startsAt}><Input type="datetime-local" value={f.startsAt ?? ''} onChange={(e) => setF({ ...f, startsAt: e.target.value })} /></Field>
          <Field label={tr('Kết thúc', 'Ends at')} required error={errs.endsAt}><Input type="datetime-local" value={f.endsAt ?? ''} onChange={(e) => setF({ ...f, endsAt: e.target.value })} /></Field></div>
        <label className="flex items-center gap-gutter-sm text-body-md"><input type="checkbox" checked={!!f.isCurrent} onChange={(e) => setF({ ...f, isCurrent: e.target.checked })} />{tr('Đặt làm kỳ hiện tại', 'Set as current term')}</label>
        <div className="flex flex-col gap-gutter-sm">
          <div className="flex items-center justify-between"><span className="font-label text-label-md">{tr('Mốc thời gian', 'Milestones')}</span>
            <Button size="sm" variant="secondary" icon="add" onClick={() => setMs([...ms, { milestoneType: Object.keys(MILESTONES).find((k) => !ms.some((m) => m.milestoneType === k)) ?? 'ORIENTATION', startsAt: '', endsAt: '' }])}>{tr('Thêm mốc', 'Add milestone')}</Button></div>
          {ms.map((m, i) => (
            <div key={i} className="grid grid-cols-[1fr_1fr_1fr_auto] gap-gutter-xs items-center">
              <Select value={m.milestoneType} onChange={(e) => setMsAt(i, { milestoneType: e.target.value })}>{Object.entries(MILESTONES).map(([k, v]) => <option key={k} value={k}>{tr(v.vi, v.en)}</option>)}</Select>
              <Input type="datetime-local" value={m.startsAt} onChange={(e) => setMsAt(i, { startsAt: e.target.value })} />
              <Input type="datetime-local" value={m.endsAt} onChange={(e) => setMsAt(i, { endsAt: e.target.value })} />
              <Button size="sm" variant="ghost" aria-label={tr('Xóa mốc', 'Remove milestone')} onClick={() => setMs(ms.filter((_, j) => j !== i))}><Icon name="close" /></Button></div>))}
          {errs.milestones && <span role="alert" className="text-body-md text-error">{errs.milestones}</span>}
        </div></div></Modal>

    <Modal open={!!sets} title={`${tr('Tham số kỳ', 'Term settings')} ${sets?.termCode ?? ''}`} onClose={() => setSets(null)} footer={<><Button variant="secondary" onClick={() => setSets(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={saveSettings.isPending} disabled={!stg.length} onClick={() => saveSettings.mutate({ id: sets.termId, settings: stg.map((s) => ({ settingCode: s.settingCode, settingValue: s.settingValue, descriptionText: s.descriptionText ?? '' })) })}>{tr('Lưu', 'Save')}</Button></>}>
      <div className="flex flex-col gap-gutter-md max-h-[60vh] overflow-y-auto pr-1">
        <CurrentTermHint />
        {stg.length === 0 ? <Empty text={tr('Kỳ chưa có tham số', 'No parameters configured for this term')} /> : stg.map((s, i) => (
          <Field key={s.settingCode} label={s.settingCode} hint={s.descriptionText}>
            <ValueInput type={s.valueType} value={s.settingValue} onChange={(v) => setStg(stg.map((x, j) => (j === i ? { ...x, settingValue: v } : x)))} /></Field>))}
      </div></Modal>
  </>
}
/** Ô nhập theo Value_Type: BOOL → select, INT/DECIMAL → number, TEXT → text. */
function ValueInput({ type, value, onChange }: { type?: string; value: string; onChange: (v: string) => void }) {
  const { tr } = useI18n()
  if (type === 'BOOL') return <Select value={String(value).toLowerCase()} onChange={(e) => onChange(e.target.value)}><option value="true">{tr('Bật', 'Enabled')}</option><option value="false">{tr('Tắt', 'Disabled')}</option></Select>
  return <Input type={type === 'INT' || type === 'DECIMAL' ? 'number' : 'text'} step={type === 'DECIMAL' ? 'any' : undefined} value={value ?? ''} onChange={(e) => onChange(e.target.value)} />
}

/* ================= SCR-28 Cấu hình hệ thống ================= */
export function AdminSystemConfigPage() {
  const { tr } = useI18n()
  const [kw, setKw] = useState('')
  const q = useQuery({ queryKey: ['adm-config', kw], queryFn: () => get<any>('/admin/system-config', { keyword: kw || undefined }) })
  const [row, setRow] = useState<any>(null); const [val, setVal] = useState(''); const [desc, setDesc] = useState(''); const [err, setErr] = useState('')
  const save = useAct((v: { code: string; body: any }) => put(`/admin/system-config/${v.code}`, v.body), { ok: tr('Đã cập nhật tham số', 'Parameter updated'), invalidate: [['adm-config']], onDone: () => setRow(null), onError: (e) => serverErrs(e, (m) => setErr(m.configValue ?? '')) })
  const submit = () => {
    const t = row.valueType
    if (!val.trim() || val.length > 200) return setErr(tr('1..200 ký tự', '1..200 characters'))
    if (t === 'INT' && !/^-?\d+$/.test(val)) return setErr(tr('Cần số nguyên', 'Must be an integer'))
    if (t === 'DECIMAL' && Number.isNaN(Number(val))) return setErr(tr('Cần số thập phân', 'Must be a decimal'))
    if (t === 'BOOL' && !['true', 'false'].includes(val.toLowerCase())) return setErr(tr('Cần true hoặc false', 'Must be true or false'))
    setErr(''); save.mutate({ code: row.configCode, body: { configValue: val, descriptionText: desc || undefined } })
  }
  return <>
    <PageHeader title={tr('Cấu hình hệ thống', 'System Configuration')} subtitle={tr('Tham số vận hành toàn cục, không cần sửa mã nguồn.', 'Global operational parameters without code changes.')} action={<div className="w-56"><Input placeholder={tr('Tìm mã tham số…', 'Search config key…')} value={kw} maxLength={60} onChange={(e) => setKw(e.target.value)} /></div>} />
    <CurrentTermHint />
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Không có tham số', 'No parameters found')} icon="tune" /> :
      <Table head={[tr('Mã', 'Key'), tr('Giá trị', 'Value'), tr('Kiểu', 'Type'), tr('Cập nhật', 'Updated'), '']}>{d.items.map((c: any) => (
        <tr key={c.configCode}><Td><div className="font-mono text-mono-sm">{c.configCode}</div><div className="text-label-sm text-on-surface-muted font-normal normal-case">{c.descriptionText}</div></Td>
          <Td className="font-label tabular">{c.configValue}</Td><Td><Pill>{c.valueType}</Pill></Td>
          <Td className="text-on-surface-muted text-label-md">{c.updatedByDisplayName ?? '—'}<br />{fmtDateTime(c.updatedAt)}</Td>
          <Td><div className="flex justify-end"><Button size="sm" variant="secondary" onClick={() => { setRow(c); setVal(String(c.configValue)); setDesc(c.descriptionText ?? ''); setErr('') }}>{tr('Sửa', 'Edit')}</Button></div></Td></tr>))}</Table>}</Async>
    <Modal open={!!row} title={row?.configCode ?? ''} onClose={() => setRow(null)} footer={<><Button variant="secondary" onClick={() => setRow(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={save.isPending} onClick={submit}>{tr('Lưu', 'Save')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <Field label={tr('Giá trị', 'Value')} required error={err}><ValueInput type={row?.valueType} value={val} onChange={setVal} /></Field>
        <Field label={tr('Ghi chú', 'Notes')}><Textarea maxLength={300} value={desc} onChange={(e) => setDesc(e.target.value)} /></Field>
        <CurrentTermHint /></div></Modal>
  </>
}

/* ================= SCR-29 Nhập SV đủ điều kiện + cấp FEID ================= */
const ENROLL_STATUS = ['ELIGIBLE', 'ACTIVE', 'PLACED', 'AWAITING_ASSIGNMENT', 'INELIGIBLE']
export function AdminEligiblePage() {
  const { tr } = useI18n()
  const { termId } = useParams()
  const qc = useQueryClient()
  const terms = useTerms(); const term = terms.data?.items.find((t: any) => String(t.termId) === termId)
  const majors = useQuery({ queryKey: ['majors-filter'], queryFn: () => get<any>('/catalogs/majors') })
  const [page, setPage] = useState(1); const [status, setStatus] = useState(''); const [majorId, setMajorId] = useState(''); const [kw, setKw] = useState('')
  const q = useQuery({ queryKey: ['adm-enroll', termId, page, status, majorId, kw], queryFn: () => get<Paged<any>>(`/admin/terms/${termId}/enrollments`, { page, pageSize: 20, status: status || undefined, majorId: majorId || undefined, keyword: kw || undefined }) })
  const fileRef = useRef<HTMLInputElement>(null)
  const [source, setSource] = useState('FILE'); const [issue, setIssue] = useState(true); const [ferr, setFerr] = useState('')
  const [result, setResult] = useState<any>(null)
  const imp = useMutation({
    mutationFn: async () => {
      const fd = new FormData(); fd.append('source', source); fd.append('issueFeidAccounts', String(issue))
      if (fileRef.current?.files?.[0]) fd.append('file', fileRef.current.files[0])
      return (await http.post(`/admin/terms/${termId}/eligible-students/import`, fd)).data.data
    },
    onSuccess: (d) => { setResult(d); toast.success(tr('Đã nhập danh sách', 'List imported')); qc.invalidateQueries({ queryKey: ['adm-enroll'] }) },
    onError: (e) => { const er = serverErrs(e, () => undefined); if (er.statusCode === 503) setFerr(tr('FAP tạm thời không khả dụng', 'FAP is temporarily unavailable')) },
  })
  const onImport = () => {
    const f = fileRef.current?.files?.[0]
    if (source === 'FILE') {
      if (!f) return setFerr(tr('Chọn tệp .xlsx hoặc .csv', 'Select a .xlsx or .csv file'))
      if (!/\.(xlsx|csv)$/i.test(f.name)) return setFerr(tr('Chỉ nhận .xlsx hoặc .csv', 'Only .xlsx or .csv accepted'))
    }
    setFerr(''); imp.mutate()
  }
  return <>
    <PageHeader title={tr('Sinh viên đủ điều kiện & cấp FEID', 'Eligible Students & FEID Issuance')} subtitle={term ? `${tr('Kỳ', 'Term')} ${term.termCode} · ${term.termName}` : undefined} action={<Link to="/admin/terms"><Button variant="secondary" size="sm" icon="arrow_back">{tr('Kỳ OJT', 'OJT Terms')}</Button></Link>} />
    <Card className="flex flex-col gap-gutter-md">
      <div className="grid gap-gutter-md md:grid-cols-[160px_1fr_auto] items-end">
        <Field label={tr('Nguồn dữ liệu', 'Data source')}><Select value={source} onChange={(e) => { setSource(e.target.value); setFerr('') }}><option value="FILE">{tr('Tệp .xlsx / .csv', '.xlsx / .csv file')}</option><option value="FAP_GATEWAY">{tr('Cổng FAP', 'FAP Gateway')}</option></Select></Field>
        <Field label={tr('Tệp .xlsx / .csv', '.xlsx / .csv file')} error={ferr}><input ref={fileRef} type="file" accept=".xlsx,.csv" disabled={source !== 'FILE'} className="h-11 text-body-md file:mr-3 file:h-9 file:rounded file:border file:border-border-steel file:bg-surface file:px-3" /></Field>
        <Button icon="upload" loading={imp.isPending} onClick={onImport}>{tr('Nhập danh sách', 'Import list')}</Button>
      </div>
      <label className="flex items-center gap-gutter-sm text-body-md"><input type="checkbox" checked={issue} onChange={(e) => setIssue(e.target.checked)} />{tr('Tự động cấp tài khoản FEID & gửi email cho sinh viên chưa có tài khoản', 'Automatically issue FEID accounts & email students without an account')}</label>
      <Banner tone="info">{tr('Theo chính sách bảo mật (BR-AUTH-010), mật khẩu tạm được gửi thẳng qua email sinh viên và không hiển thị trên màn hình.', 'Per security policy (BR-AUTH-010), temporary passwords are sent directly to student email and never shown on screen.')}</Banner>
      {result && <div className="flex flex-col gap-gutter-sm">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-gutter-sm">
          {[[tr('Đã nhập', 'Imported'), result.importedCount], [tr('Cấp FEID', 'FEID Issued'), result.issuedFeidCount], [tr('Không đủ ĐK', 'Ineligible'), result.ineligibleCount], [tr('Bỏ qua', 'Skipped'), result.skippedCount]].map(([l, v]) => <div key={l as string} className="bg-surface-subtle rounded p-gutter-md"><div className="text-label-sm text-on-surface-muted uppercase font-label">{l}</div><div className="font-display text-headline-md tabular">{v}</div></div>)}</div>
        {!!result.skippedItems?.length && <Table head={[tr('Dòng', 'Row'), tr('MSSV', 'Student ID'), tr('Lý do', 'Reason')]}>{result.skippedItems.map((s: any, i: number) => <tr key={i}><Td className="tabular">{s.rowNumber}</Td><Td className="font-mono text-mono-sm">{s.studentCode}</Td><Td>{s.reason}</Td></tr>)}</Table>}</div>}
    </Card>
    <div className="flex gap-gutter-sm flex-wrap">
      <div className="w-60"><Input placeholder={tr('MSSV, họ tên, email…', 'ID, name, email…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>
      <div className="w-44"><Select value={majorId} onChange={(e) => { setMajorId(e.target.value); setPage(1) }}><option value="">{tr('Mọi ngành', 'All majors')}</option>{(majors.data?.items ?? []).map((m: any) => <option key={m.itemId ?? m.id} value={m.itemId ?? m.id}>{m.code} — {m.name}</option>)}</Select></div>
      <div className="w-52"><Select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1) }}><option value="">{tr('Mọi trạng thái', 'All statuses')}</option>{ENROLL_STATUS.map((s) => <option key={s} value={s}>{s}</option>)}</Select></div></div>
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Chưa có sinh viên trong kỳ', 'No students in this term')} icon="groups" /> : <>
      <Table head={[tr('MSSV', 'Student ID'), tr('Họ tên & Email', 'Name & Email'), tr('Ngành', 'Major'), tr('Tiêu chí ĐK', 'Eligibility Criteria'), tr('Trạng thái', 'Status'), tr('Đơn vị & Vị trí', 'Partner & Role')]}>{d.items.map((s: any) => (
        <tr key={s.termEnrollmentId}><Td className="font-mono text-mono-sm">{s.studentCode}</Td>
          <Td><div className="font-label">{s.fullName}</div>{s.email && <div className="text-label-sm text-on-surface-muted font-normal">{s.email}</div>}</Td>
          <Td>{s.majorCode}</Td>
          <Td>
            <div className="flex flex-wrap gap-1">
              <Pill tone={s.tuitionPaid !== false ? 'success' : 'error'}>{s.tuitionPaid !== false ? tr('Đã nộp HP', 'Tuition OK') : tr('Nợ HP', 'Unpaid')}</Pill>
              <Pill tone={(s.creditPercent ?? 95) >= 90 ? 'success' : 'error'}>{tr('TC:', 'Cr:')} {s.creditPercent ?? 95}%</Pill>
              <Pill tone={s.hasAttendedOrientation ? 'success' : 'warning'}>{s.hasAttendedOrientation ? 'Orientation ✓' : 'Orientation ✗'}</Pill>
            </div>
          </Td>
          <Td><StatusBadge status={s.enrollmentStatus} /></Td>
          <Td>{s.placedOrganizationName ? <><div className="font-label text-label-md">{s.placedOrganizationName}</div>{s.placedPostingTitle && <div className="text-label-sm text-on-surface-muted">{s.placedPostingTitle}</div>}</> : '—'}</Td>
        </tr>))}</Table>
      <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} /></>}</Async>
  </>
}

/* ================= SCR-30 Tri thức RAG & câu hỏi chuyển lên ================= */
const DOC_TYPES: Record<string, { vi: string; en: string }> = {
  REGULATION: { vi: 'Quy chế', en: 'Regulation' },
  FAQ: { vi: 'FAQ', en: 'FAQ' },
  ANNOUNCEMENT: { vi: 'Thông báo', en: 'Announcement' },
  ORGANIZATION: { vi: 'Đơn vị', en: 'Organization' },
}
export function AdminKnowledgePage() {
  const { tr } = useI18n()
  const [tab, setTab] = useState<'docs' | 'esc'>('docs')
  const escCount = useQuery({ queryKey: ['adm-esc-count'], queryFn: () => get<Paged<any>>('/admin/chat-escalations', { page: 1, pageSize: 1, handlingStatus: 'PENDING' }) })
  const pendingEsc = escCount.data?.totalItems ?? 0
  return <>
    <PageHeader title={tr('Tri thức RAG & Tài liệu bắt buộc', 'RAG Knowledge & Mandatory Docs')} subtitle={tr('Tài liệu cho chatbot, tài liệu sinh viên bắt buộc đọc và hàng chờ câu hỏi.', 'Chatbot documents, mandatory student reading, and escalated questions.')} />
    <div className="max-w-[460px]"><Tabs value={tab} onChange={setTab} items={[{ id: 'docs', label: tr('Kho tài liệu', 'Documents') }, { id: 'esc', label: `${tr('Câu hỏi chuyển lên', 'Escalations')}${pendingEsc > 0 ? ` (${pendingEsc})` : ''}` }]} /></div>
    {tab === 'docs' ? <KnowledgeDocs /> : <Escalations />}
  </>
}
function KnowledgeDocs() {
  const { tr } = useI18n()
  const docSchema = z.object({
    documentTitle: z.string().trim().min(2, tr('2..300 ký tự', '2..300 chars')).max(300), sourceName: z.string().trim().min(2, tr('2..200 ký tự', '2..200 chars')).max(200),
    documentType: z.enum(['REGULATION', 'FAQ', 'ANNOUNCEMENT', 'ORGANIZATION']), applicableTermCode: z.string().max(20).optional(),
    effectiveFromAt: z.string().min(1, tr('Chọn ngày hiệu lực', 'Select effective date')), effectiveToAt: z.string().optional(),
  }).refine((v) => !v.effectiveToAt || !v.effectiveFromAt || new Date(v.effectiveToAt) > new Date(v.effectiveFromAt), { path: ['effectiveToAt'], message: tr('Phải sau ngày hiệu lực', 'Must be after effective start') })
  const [page, setPage] = useState(1); const [type, setType] = useState(''); const [termCode, setTermCode] = useState(''); const [kw, setKw] = useState('')
  const q = useQuery({ queryKey: ['adm-kdocs', page, type, termCode, kw], queryFn: () => get<Paged<any>>('/admin/knowledge-documents', { page, pageSize: 20, documentType: type || undefined, applicableTermCode: termCode.trim() || undefined, keyword: kw || undefined }) })
  const [up, setUp] = useState(false); const [f, setF] = useState<any>({ documentType: 'REGULATION', confidenceLevel: 'MEDIUM', isMandatory: false }); const [errs, setErrs] = useState<Errs>({}); const fileRef = useRef<HTMLInputElement>(null)
  const [off, setOff] = useState<any>(null)
  const [previewDoc, setPreviewDoc] = useState<any>(null)
  const closePreview = () => {
    if (previewDoc?.blobUrl) URL.revokeObjectURL(previewDoc.blobUrl)
    setPreviewDoc(null)
  }
  const openDocPreview = async (x: any) => {
    try {
      const res = await get<any>(`/chat/knowledge-documents/${x.documentId}`)
      let blobUrl: string | null = null
      if (res?.hasFile && res?.viewType !== 'excel') {
        try {
          const fileRes = await http.get(`/chat/knowledge-documents/${x.documentId}/file`, { responseType: 'blob' })
          blobUrl = URL.createObjectURL(fileRes.data)
        } catch {
          blobUrl = null
        }
      }
      setPreviewDoc({ ...res, blobUrl })
    } catch {
      toast.error(tr('Không mở được tài liệu', 'Unable to open document'))
    }
  }
  const qc = useQueryClient()
  const upload = useMutation({
    mutationFn: async () => {
      const fd = new FormData(); fd.append('file', fileRef.current!.files![0])
      ;['documentTitle', 'sourceName', 'documentType', 'applicableTermCode', 'confidenceLevel'].forEach((k) => f[k] && fd.append(k, f[k]))
      fd.append('effectiveFromAt', toIso(f.effectiveFromAt)!); if (f.effectiveToAt) fd.append('effectiveToAt', toIso(f.effectiveToAt)!)
      fd.append('isMandatory', String(!!f.isMandatory))
      return (await http.post('/admin/knowledge-documents', fd)).data.data
    },
    onSuccess: () => { toast.success(tr('Đã nạp tài liệu vào kho tri thức', 'Document added to knowledge base')); setUp(false); qc.invalidateQueries({ queryKey: ['adm-kdocs'] }) },
    onError: (e) => serverErrs(e, setErrs),
  })
  const deact = useAct((id: number) => del(`/admin/knowledge-documents/${id}`), { ok: tr('Đã vô hiệu hóa tài liệu', 'Document deactivated'), invalidate: [['adm-kdocs']], onDone: () => setOff(null) })
  const reactivate = useAct((id: number) => patch(`/admin/knowledge-documents/${id}/reactivate`), { ok: tr('Đã kích hoạt lại tài liệu', 'Document reactivated'), invalidate: [['adm-kdocs']] })
  const submit = () => {
    const { errs: e } = check(docSchema, { ...f, applicableTermCode: f.applicableTermCode || undefined, effectiveToAt: f.effectiveToAt || undefined })
    const file = fileRef.current?.files?.[0]
    if (!file) e.file = tr('Chọn tệp', 'Select a file'); else if (!/\.(pdf|docx|txt|md)$/i.test(file.name)) e.file = tr('Chỉ nhận PDF, DOCX, TXT, MD', 'Only PDF, DOCX, TXT, MD accepted'); else if (file.size > 20 * 1024 * 1024) e.file = tr('Tối đa 20 MB', 'Max 20 MB')
    setErrs(e); if (!Object.keys(e).length) upload.mutate()
  }
  return <>
    <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
      <div className="flex flex-wrap gap-gutter-sm"><div className="w-56"><Input placeholder={tr('Tìm tài liệu…', 'Search documents…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>
        <div className="w-40"><Select value={type} onChange={(e) => { setType(e.target.value); setPage(1) }}><option value="">{tr('Mọi loại', 'All types')}</option>{Object.entries(DOC_TYPES).map(([k, v]) => <option key={k} value={k}>{tr(v.vi, v.en)}</option>)}</Select></div>
        <div className="w-36"><Input placeholder={tr('Mã kỳ (VD SP26)', 'Term (e.g. SP26)')} value={termCode} onChange={(e) => { setTermCode(e.target.value.toUpperCase()); setPage(1) }} /></div></div>
      <Button icon="upload_file" onClick={() => { setUp(true); setErrs({}); setF({ documentType: 'REGULATION', confidenceLevel: 'MEDIUM', isMandatory: false }) }}>{tr('Tải lên', 'Upload')}</Button></div>
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Chưa có tài liệu tri thức', 'No knowledge documents yet')} icon="menu_book" /> : <>
      <Table head={[tr('Tài liệu', 'Document'), tr('Loại & Kỳ', 'Type & Term'), tr('Hiệu lực', 'Effective'), tr('Chỉ mục', 'Index'), '']}>{d.items.map((x: any) => (
        <tr key={x.documentId}><Td><div className="font-label flex items-center gap-1.5 flex-wrap">{x.documentTitle}{isDocMandatory(x) && <Pill tone="warning">{tr('Bắt buộc đọc', 'Mandatory')}</Pill>}</div><div className="text-label-sm text-on-surface-muted font-normal normal-case">{x.sourceName}</div></Td>
          <Td><div className="flex flex-wrap gap-1"><Pill>{DOC_TYPES[x.documentType] ? tr(DOC_TYPES[x.documentType].vi, DOC_TYPES[x.documentType].en) : x.documentType}</Pill>{x.applicableTermCode && <Pill>{x.applicableTermCode}</Pill>}</div></Td>
          <Td className="text-label-md whitespace-nowrap">{fmtDate(x.effectiveFromAt)} – {x.effectiveToAt ? fmtDate(x.effectiveToAt) : tr('Không giới hạn', 'No end date')}</Td>
          <Td>{x.isActive ? <StatusBadge status={x.isIndexed ? 'INDEXED' : 'PENDING'} /> : <StatusBadge status="CLOSED" />}</Td>
          <Td><div className="flex gap-gutter-xs justify-end">
            <Button size="sm" variant="secondary" onClick={() => openDocPreview(x)}>{tr('Xem', 'View')}</Button>
            {x.isActive
              ? <Button size="sm" variant="danger" onClick={() => setOff(x)}>{tr('Vô hiệu', 'Deactivate')}</Button>
              : <Button size="sm" variant="secondary" loading={reactivate.isPending && reactivate.variables === x.documentId} onClick={() => reactivate.mutate(x.documentId)}>{tr('Kích hoạt lại', 'Reactivate')}</Button>}
          </div></Td></tr>))}</Table>
      <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} /></>}</Async>
    <Modal open={up} title={tr('Tải tài liệu tri thức', 'Upload Knowledge Document')} onClose={() => !upload.isPending && setUp(false)} footer={<><Button variant="secondary" disabled={upload.isPending} onClick={() => setUp(false)}>{tr('Hủy', 'Cancel')}</Button><Button loading={upload.isPending} onClick={submit}>{tr('Nạp & lập chỉ mục', 'Upload & Index')}</Button></>}>
      <div className="flex flex-col gap-gutter-md max-h-[60vh] overflow-y-auto pr-1">
        <Field label={tr('Tệp (PDF, DOCX, TXT, MD · ≤ 20 MB)', 'File (PDF, DOCX, TXT, MD · ≤ 20 MB)')} required error={errs.file}><input ref={fileRef} type="file" accept=".pdf,.docx,.txt,.md" className="text-body-md" /></Field>
        <Field label={tr('Tiêu đề', 'Title')} required error={errs.documentTitle}><Input value={f.documentTitle ?? ''} onChange={(e) => setF({ ...f, documentTitle: e.target.value })} /></Field>
        <Field label={tr('Nguồn', 'Source')} required error={errs.sourceName}><Input value={f.sourceName ?? ''} onChange={(e) => setF({ ...f, sourceName: e.target.value })} /></Field>
        <div className="grid grid-cols-2 gap-gutter-md">
          <Field label={tr('Loại', 'Type')} required error={errs.documentType}><Select value={f.documentType} onChange={(e) => setF({ ...f, documentType: e.target.value })}>{Object.entries(DOC_TYPES).map(([k, v]) => <option key={k} value={k}>{tr(v.vi, v.en)}</option>)}</Select></Field>
          <Field label={tr('Độ tin cậy', 'Confidence')}><Select value={f.confidenceLevel} onChange={(e) => setF({ ...f, confidenceLevel: e.target.value })}><option value="HIGH">{tr('Cao', 'High')}</option><option value="MEDIUM">{tr('Vừa', 'Medium')}</option><option value="LOW">{tr('Thấp', 'Low')}</option></Select></Field>
          <Field label={tr('Hiệu lực từ', 'Effective from')} required error={errs.effectiveFromAt}><Input type="datetime-local" value={f.effectiveFromAt ?? ''} onChange={(e) => setF({ ...f, effectiveFromAt: e.target.value })} /></Field>
          <Field label={tr('Đến', 'Until')} error={errs.effectiveToAt}><Input type="datetime-local" value={f.effectiveToAt ?? ''} onChange={(e) => setF({ ...f, effectiveToAt: e.target.value })} /></Field></div>
        <Field label={tr('Mã kỳ áp dụng', 'Applicable term code')} error={errs.applicableTermCode} hint={tr('Để trống nếu áp dụng chung', 'Leave blank if global')}><Input maxLength={20} value={f.applicableTermCode ?? ''} onChange={(e) => setF({ ...f, applicableTermCode: e.target.value.toUpperCase() })} /></Field>
        <label className="flex items-center gap-gutter-sm text-body-md"><input type="checkbox" checked={!!f.isMandatory} onChange={(e) => setF({ ...f, isMandatory: e.target.checked })} />{tr('Gắn nhãn bắt buộc sinh viên đọc', 'Mark as mandatory student reading')}</label>
      </div></Modal>
    <Modal open={!!off} title={tr('Vô hiệu hóa tài liệu', 'Deactivate Document')} onClose={() => setOff(null)} footer={<><Button variant="secondary" onClick={() => setOff(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" loading={deact.isPending} onClick={() => deact.mutate(off.documentId)}>{tr('Vô hiệu', 'Deactivate')}</Button></>}>
      {tr(`“${off?.documentTitle}” sẽ bị gỡ khỏi chỉ mục vector và chatbot không còn trích dẫn.`, `“${off?.documentTitle}” will be removed from the vector index and no longer cited by the chatbot.`)}</Modal>
    <Modal open={!!previewDoc} maxWidth={860} title={previewDoc?.documentTitle ?? tr('Xem tài liệu tri thức', 'View Knowledge Document')} onClose={closePreview}
      footer={previewDoc ? <>{previewDoc.blobUrl && <a href={previewDoc.blobUrl} download={previewDoc.fileName || 'document'} target="_blank" rel="noreferrer"><Button variant="secondary" icon="download">{tr('Tải tệp', 'Download')}</Button></a>}<Button onClick={closePreview}>{tr('Đóng', 'Close')}</Button></> : undefined}>
      {previewDoc && (
        previewDoc.viewType === 'excel' && previewDoc.tableRows?.length ? (
          <div className="max-h-[65vh] overflow-auto border border-border-hairline rounded">
            <table className="w-full text-left text-body-md border-collapse">
              <tbody>
                {previewDoc.tableRows.map((row: string[], rIdx: number) => (
                  <tr key={rIdx} className={rIdx === 0 ? 'bg-surface-subtle font-label sticky top-0' : 'border-t border-border-hairline'}>
                    {row.map((cell: string, cIdx: number) => (
                      <td key={cIdx} className="px-3 py-2 align-top whitespace-pre-wrap">{cell}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : previewDoc.blobUrl && previewDoc.viewType === 'image' ? (
          <div className="flex justify-center max-h-[65vh] overflow-auto">
            <img src={previewDoc.blobUrl} alt={previewDoc.documentTitle} className="max-w-full rounded border border-border-hairline" />
          </div>
        ) : previewDoc.blobUrl ? (
          <PdfViewer url={previewDoc.blobUrl} />
        ) : previewDoc.contentText ? (
          <div className="max-h-[65vh] overflow-y-auto bg-surface-subtle rounded p-gutter-md text-body-md whitespace-pre-wrap">{previewDoc.contentText}</div>
        ) : (
          <div className="flex flex-col gap-gutter-sm bg-surface-subtle rounded p-gutter-md text-body-md">
            <div><span className="text-label-sm text-on-surface-muted">{tr('Nguồn:', 'Source:')}</span> <b>{previewDoc.sourceName}</b></div>
            <Banner tone="info">{tr('Tài liệu này chưa có tệp đính kèm trực tiếp trên hệ thống.', 'This document does not have a direct file attachment on the system.')}</Banner>
          </div>
        )
      )}
    </Modal>
  </>
}
function Escalations() {
  const { tr } = useI18n()
  const [page, setPage] = useState(1); const [st, setSt] = useState('PENDING'); const [showAll, setShowAll] = useState(false)
  const q = useQuery({ queryKey: ['adm-esc', page, st], queryFn: () => get<Paged<any>>('/admin/chat-escalations', { page, pageSize: 50, handlingStatus: st }) })
  const [row, setRow] = useState<any>(null); const [f, setF] = useState<any>({}); const [errs, setErrs] = useState<Errs>({})
  const ans = useAct((v: { id: number; body: any }) => post(`/admin/chat-escalations/${v.id}/answer`, v.body), { ok: tr('Đã trả lời, sinh viên sẽ nhận thông báo', 'Answered; the student will be notified'), invalidate: [['adm-esc'], ['adm-esc-count'], ['adm-kdocs']], onDone: () => setRow(null), onError: (e) => serverErrs(e, setErrs) })
  const submit = () => {
    const e: Errs = {}
    if (!f.answerText?.trim() || f.answerText.length > 4000) e.answerText = tr('1..4000 ký tự', '1..4000 characters')
    if (f.saveAsKnowledge && (!f.knowledgeTitle || f.knowledgeTitle.length < 2 || f.knowledgeTitle.length > 300)) e.knowledgeTitle = tr('2..300 ký tự', '2..300 characters')
    setErrs(e); if (Object.keys(e).length) return
    ans.mutate({ id: row.messageId, body: { answerText: f.answerText, handlingStatus: f.handlingStatus ?? 'ANSWERED', saveAsKnowledge: !!f.saveAsKnowledge, knowledgeTitle: f.saveAsKnowledge ? f.knowledgeTitle : undefined } })
  }
  const ESC_TABS: [string, string, string][] = [
    ['PENDING', 'Chờ trả lời', 'Pending'],
    ['ANSWERED', 'Đã trả lời', 'Answered'],
    ['CLOSED', 'Đã đóng', 'Closed'],
  ]
  return <>
    <div className="flex flex-wrap gap-2">
      {ESC_TABS.map(([k, viLbl, enLbl]) => (
        <button key={k} type="button" onClick={() => { setSt(k); setPage(1); setShowAll(false) }}
          className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors ${st === k ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
          {tr(viLbl, enLbl)}
        </button>
      ))}
    </div>
    <Async q={q}>{(d) => {
      const items = d.items ?? []
      const visible = showAll || items.length <= 5 ? items : items.slice(0, 5)
      return items.length === 0 ? <Empty text={tr('Không có câu hỏi chuyển lên', 'No escalated questions')} icon="mark_chat_read" /> : <>
        <div className="flex flex-col gap-gutter-sm">{visible.map((m: any) => (
          <Card key={m.messageId} className="flex flex-col gap-gutter-sm">
            <div className="flex items-start justify-between gap-gutter-md">
              <div className="min-w-0"><p className="font-label text-label-lg">{m.questionText}</p>
                <p className="text-label-md text-on-surface-muted mt-1">{m.studentName} · <span className="font-mono">{m.studentCode}</span> · {fmtDateTime(m.escalatedAt)}</p></div>
              <div className="flex items-center gap-gutter-sm shrink-0"><StatusBadge status={m.handlingStatus} />{m.handlingStatus === 'PENDING' && <Button size="sm" onClick={() => { setRow(m); setF({ handlingStatus: 'ANSWERED' }); setErrs({}) }}>{tr('Trả lời', 'Answer')}</Button>}</div>
            </div>
            {m.answerText && (
              <div className="bg-surface-subtle border border-border-hairline rounded p-gutter-sm text-body-md text-on-surface-body">
                <span className="font-label text-label-sm text-primary uppercase">{tr('Phản hồi P. QHDN', 'Admin Reply')}{m.answeredAt ? ` · ${fmtDateTime(m.answeredAt)}` : ''}:</span>
                <p className="mt-1 whitespace-pre-line">{m.answerText}</p>
              </div>
            )}
          </Card>))}</div>
        {items.length > 5 && (
          <div className="flex justify-center pt-1">
            <Button size="sm" variant="secondary" icon={showAll ? 'expand_less' : 'expand_more'} onClick={() => setShowAll(!showAll)}>
              {showAll ? tr('Thu gọn danh sách', 'Collapse list') : tr(`Xem tất cả (${items.length} câu trả lời)`, `Show all (${items.length})`)}
            </Button>
          </div>
        )}
        <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} />
      </>
    }}</Async>
    <Modal open={!!row} title={tr('Trả lời sinh viên', 'Reply to Student')} onClose={() => setRow(null)} footer={<><Button variant="secondary" onClick={() => setRow(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={ans.isPending} onClick={submit}>{tr('Gửi trả lời', 'Send reply')}</Button></>}>
      <div className="flex flex-col gap-gutter-md"><p className="bg-surface-subtle rounded p-gutter-md">{row?.questionText}</p>
        <Field label={tr('Câu trả lời', 'Answer')} required error={errs.answerText}><Textarea maxLength={4000} value={f.answerText ?? ''} onChange={(e) => setF({ ...f, answerText: e.target.value })} /></Field>
        <Field label={tr('Sau khi trả lời', 'After replying')}><Select value={f.handlingStatus} onChange={(e) => setF({ ...f, handlingStatus: e.target.value })}><option value="ANSWERED">{tr('Đã trả lời', 'Answered')}</option><option value="CLOSED">{tr('Đóng', 'Closed')}</option></Select></Field>
        <label className="flex items-center gap-gutter-sm text-body-md"><input type="checkbox" checked={!!f.saveAsKnowledge} onChange={(e) => setF({ ...f, saveAsKnowledge: e.target.checked })} />{tr('Lưu thành tài liệu tri thức', 'Save as knowledge document')}</label>
        {f.saveAsKnowledge && <Field label={tr('Tiêu đề tài liệu', 'Document title')} required error={errs.knowledgeTitle}><Input value={f.knowledgeTitle ?? ''} onChange={(e) => setF({ ...f, knowledgeTitle: e.target.value })} /></Field>}
      </div></Modal>
  </>
}

/* ================= SCR-31 Thiếu hụt kỹ năng ================= */
export function AdminSkillGapPage() {
  const { tr } = useI18n()
  const [termId, setTermId] = useState(''); const [majorId, setMajorId] = useState('')
  const terms = useTerms(); const majors = useQuery({ queryKey: ['majors'], queryFn: () => get<any>('/catalogs/majors') })
  const q = useQuery({ queryKey: ['adm-skillgap', termId, majorId], queryFn: () => get<any>('/admin/statistics/skill-gap', { termId: termId || undefined, majorId: majorId || undefined, includeAiSummary: true }) })
  return <>
    <PageHeader title={tr('Phân tích thiếu hụt kỹ năng', 'Skill Gap Analysis')} subtitle={tr('So sánh nhu cầu tuyển dụng doanh nghiệp và nguồn cung từ CV sinh viên.', 'Compare company hiring demand against student CV supply.')} action={<div className="flex gap-gutter-sm">
      <div className="w-44"><Select value={termId} onChange={(e) => setTermId(e.target.value)}><option value="">{tr('Kỳ hiện tại', 'Current term')}</option>{terms.data?.items.map((t: any) => <option key={t.termId} value={t.termId}>{t.termCode}</option>)}</Select></div>
      <div className="w-44"><Select value={majorId} onChange={(e) => setMajorId(e.target.value)}><option value="">{tr('Mọi ngành', 'All majors')}</option>{itemsOf<any>(majors.data?.items ?? []).map((m: any) => <option key={m.itemId ?? m.id} value={m.itemId ?? m.id}>{m.code}</option>)}</Select></div></div>} />
    <Async q={q} rows={3}>{(d) => {
      const skills: any[] = (d.skills ?? []).slice().sort((a: any, b: any) => b.gapCount - a.gapCount)
      const max = Math.max(1, ...skills.map((s) => Math.max(s.demandPostingsCount, s.supplyStudentsCount)))
      const topGap = skills[0]
      return skills.length === 0 ? <Empty text={tr('Chưa có dữ liệu kỹ năng', 'No skill data available')} icon="query_stats" /> : <>
        {skills.length < (d.minSampleSize ?? 5) && <Banner tone="warning">{tr(`Mẫu dưới ${d.minSampleSize} kỹ năng, độ tin cậy thấp.`, `Sample size below ${d.minSampleSize} skills; low statistical confidence.`)}</Banner>}
        <section className="grid grid-cols-1 sm:grid-cols-3 gap-gutter-md">
          <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Kỹ năng thống kê', 'Analyzed Skills')}</p><p className="font-headline text-display-lg tabular mt-1">{skills.length}</p></Card>
          <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Thiếu hụt cao nhất', 'Highest Gap')}</p><p className="font-headline text-headline-md text-error mt-1 truncate">{topGap?.skillName ?? '—'} {topGap ? `(+${topGap.gapCount})` : ''}</p></Card>
          <Card className="p-gutter-md"><p className="text-label-sm uppercase text-on-surface-muted font-label">{tr('Ngưỡng mẫu tin cậy', 'Confidence Threshold')}</p><p className="font-headline text-display-lg tabular mt-1">{d.minSampleSize ?? 5}</p></Card>
        </section>
        <Card className="flex flex-col gap-gutter-sm">
          <div className="flex gap-gutter-md text-label-md text-on-surface-muted pb-2 border-b border-border-hairline"><span className="flex items-center gap-1"><i className="w-3 h-3 rounded-sm bg-fpt-orange inline-block" />{tr('Nhu cầu (tin)', 'Demand (postings)')}</span><span className="flex items-center gap-1"><i className="w-3 h-3 rounded-sm bg-fpt-blue inline-block" />{tr('Nguồn cung (SV)', 'Supply (students)')}</span></div>
          {skills.slice(0, 12).map((s) => (
            <div key={s.skillId} className="grid grid-cols-[160px_1fr_90px] items-center gap-gutter-md">
              <span className="font-label text-label-md truncate" title={s.skillName}>{s.skillName}</span>
              <div className="flex flex-col gap-1"><div className="h-2 rounded-full bg-surface-subtle"><div className="h-2 rounded-full bg-fpt-orange" style={{ width: `${(s.demandPostingsCount / max) * 100}%` }} /></div><div className="h-2 rounded-full bg-surface-subtle"><div className="h-2 rounded-full bg-fpt-blue" style={{ width: `${(s.supplyStudentsCount / max) * 100}%` }} /></div></div>
              <span className={`text-right tabular font-label ${s.gapCount > 0 ? 'text-error' : 'text-success'}`}>{s.gapCount > 0 ? `+${s.gapCount}` : s.gapCount}</span></div>))}
        </Card>
        <Table head={[tr('Kỹ năng', 'Skill'), tr('Nhu cầu (Tin)', 'Demand (Postings)'), tr('Nguồn cung (SV)', 'Supply (Students)'), tr('Chênh lệch (Gap)', 'Gap')]}>{skills.map((s) => (
          <tr key={s.skillId}>
            <Td className="font-label text-on-surface">{s.skillName}</Td>
            <Td className="tabular font-label text-primary">{s.demandPostingsCount}</Td>
            <Td className="tabular font-label text-fpt-blue">{s.supplyStudentsCount}</Td>
            <Td className={`tabular font-label ${s.gapCount > 0 ? 'text-error' : 'text-success'}`}>{s.gapCount > 0 ? `+${s.gapCount} (${tr('Thiếu', 'Shortage')})` : s.gapCount}</Td>
          </tr>
        ))}</Table>
        {d.aiSummary && !d.fallbackActive && (
          <Card className="bg-primary-tint/30 border-primary-border flex flex-col gap-gutter-xs">
            <div className="flex items-center gap-2 font-headline text-headline-sm text-primary"><Icon name="auto_awesome" />{tr('Nhận định AI cho đào tạo & P. QHDN', 'AI Insights for Academic & Industry Relations')}</div>
            <AiSummaryList text={d.aiSummary} className="text-on-surface" />
            <p className="text-label-sm text-on-surface-muted">{tr('Tổng hợp tham khảo từ dữ liệu kỳ OJT (BR-AI-HUM-001).', 'Advisory summary based on OJT term data (BR-AI-HUM-001).')}</p>
          </Card>
        )}
      </>
    }}</Async>
  </>
}

function downloadBase64(b64: string, fileName: string, mime = 'application/octet-stream') {
  const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0))
  const url = URL.createObjectURL(new Blob([bytes], { type: mime }))
  const a = document.createElement('a'); a.href = url; a.download = fileName; document.body.appendChild(a); a.click(); a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

/* ================= SCR-32 Xuất kết quả sang FAP ================= */
export function AdminFapExportPage() {
  const { tr } = useI18n()
  const { termId } = useParams()
  const terms = useTerms(); const term = terms.data?.items.find((t: any) => String(t.termId) === termId)
  const preview = useQuery({ queryKey: ['adm-enroll', termId, 'placed'], queryFn: () => get<Paged<any>>(`/admin/terms/${termId}/enrollments`, { status: 'PLACED', pageSize: 15 }) })
  const [f, setF] = useState({ mode: 'DOWNLOAD_FILE', format: 'CSV', includeAwaitingAssignment: true }); const [res, setRes] = useState<any>(null); const [err, setErr] = useState('')
  const exp = useMutation({
    mutationFn: () => post<any>(`/admin/terms/${termId}/fap-exports`, f),
    onSuccess: (d) => {
      setRes(d); setErr('')
      if (d.mode === 'DOWNLOAD_FILE' && d.contentBase64 && d.fileName) downloadBase64(d.contentBase64, d.fileName, d.mimeType)
      toast.success(d.mode === 'PUSH_FAP' ? tr('Đã đẩy kết quả sang FAP', 'Results pushed to FAP') : tr(`Đã tạo và tải xuống ${d.fileName}`, `Generated and downloaded ${d.fileName}`))
    },
    onError: (e) => { const er = apiError(e); setErr(er.errorCode === 'ERR_FAP_UNAVAILABLE' || er.statusCode === 503 ? tr('FAP tạm thời không khả dụng, thử lại sau hoặc tải tệp.', 'FAP is temporarily unavailable; please retry later or download the file.') : ''); serverErrs(e, () => undefined) },
  })
  return <>
    <PageHeader title={tr('Xuất báo cáo kết quả OJT sang FAP', 'Export OJT Results to FAP')} subtitle={term ? `${tr('Kỳ', 'Term')} ${term.termCode} · ${term.termName}` : undefined} action={<Link to="/admin/terms"><Button variant="secondary" size="sm" icon="arrow_back">{tr('Kỳ OJT', 'OJT Terms')}</Button></Link>} />
    <Card className="flex flex-col gap-gutter-md">
      <div className="grid gap-gutter-md md:grid-cols-3">
        <Field label={tr('Cách xuất', 'Export mode')}><Select value={f.mode} onChange={(e) => setF({ ...f, mode: e.target.value })}><option value="DOWNLOAD_FILE">{tr('Tải tệp', 'Download file')}</option><option value="PUSH_FAP">{tr('Đẩy sang FAP', 'Push to FAP')}</option></Select></Field>
        <Field label={tr('Định dạng', 'Format')}><Select value={f.format} disabled={f.mode === 'PUSH_FAP'} onChange={(e) => setF({ ...f, format: e.target.value })}><option value="CSV">CSV (UTF-8 BOM)</option><option value="XLSX">XLSX</option></Select></Field>
        <div className="flex items-end"><label className="flex items-center gap-gutter-sm text-body-md h-11"><input type="checkbox" checked={f.includeAwaitingAssignment} onChange={(e) => setF({ ...f, includeAwaitingAssignment: e.target.checked })} />{tr('Gồm SV chờ phân công', 'Include awaiting assignment')}</label></div></div>
      {err && <Banner tone="warning">{err}</Banner>}
      <div className="flex flex-wrap gap-gutter-sm">
        <Button icon="upload_file" loading={exp.isPending} onClick={() => exp.mutate()}>{tr('Xuất kết quả', 'Export results')}</Button>
        {res?.contentBase64 && res?.fileName && <Button variant="secondary" icon="download" onClick={() => downloadBase64(res.contentBase64, res.fileName, res.mimeType)}>{tr('Tải lại', 'Download again')} {res.fileName}</Button>}
      </div>
      {res && <div className="grid grid-cols-2 md:grid-cols-4 gap-gutter-sm">
        {[[tr('Tổng bản ghi', 'Total Records'), res.totalRecords], [tr('Đã chốt', 'Placed'), res.placedCount], [tr('Chờ phân công', 'Awaiting Assignment'), res.awaitingAssignmentCount], [tr('Tệp / Trạng thái', 'File / Status'), res.fileName ?? tr('Đã đẩy FAP', 'Pushed to FAP')]].map(([l, v]) => <div key={l as string} className="bg-surface-subtle rounded p-gutter-md min-w-0"><div className="text-label-sm text-on-surface-muted uppercase font-label">{l}</div><div className="font-headline text-headline-sm tabular truncate">{v}</div></div>)}</div>}
    </Card>
    <h2 className="font-headline text-headline-sm">{tr('Xem trước: sinh viên đã chốt vị trí', 'Preview: Placed Students')}</h2>
    <Async q={preview}>{(d) => d.items.length === 0 ? <Empty text={tr('Chưa có dữ liệu kết quả OJT trong kỳ', 'No OJT results available for this term')} icon="inventory_2" /> :
      <Table head={[tr('MSSV', 'Student ID'), tr('Họ tên', 'Full Name'), tr('Đơn vị tiếp nhận', 'Organization'), tr('Vị trí OJT', 'OJT Position'), tr('Ngày chốt', 'Placed Date')]}>{d.items.map((s: any) => <tr key={s.termEnrollmentId}><Td className="font-mono text-mono-sm">{s.studentCode}</Td><Td className="font-label">{s.fullName}</Td><Td>{s.placedOrganizationName ?? '—'}</Td><Td className="text-on-surface-secondary">{s.placedPostingTitle ?? '—'}</Td><Td className="tabular">{fmtDate(s.placedAt)}</Td></tr>)}</Table>}</Async>
  </>
}
