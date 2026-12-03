import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Banner, Button, Card, Chip, Empty, Field, Icon, Input, Modal, PageHeader, Pagination, PdfViewer, Pill, Select, StatusBadge, Table, Td, Textarea } from '../../components/ui'
import { getOrgJdPdfUrl } from '../../lib/orgJds'
import { Async, useAct } from '../../lib/hooks'
import { get, itemsOf, Paged, patch, post } from '../../lib/api'
import { fmtDate, vi } from '../../lib/format'
import { toast } from '../../lib/toast'
import { useI18n } from '../../lib/i18n'

const ORG_TABS: [string, string, string][] = [['', 'Tất cả', 'All'], ['APPROVED', 'Đang hoạt động', 'Active'], ['SUSPENDED', 'Tạm ngưng', 'Suspended']]
const POST_TABS: [string, string, string][] = [['PENDING_APPROVAL', 'Chờ duyệt', 'Pending'], ['PUBLISHED', 'Đã đăng', 'Published'], ['DRAFT', 'Nháp / Từ chối', 'Draft / Rejected'], ['CLOSED', 'Đã đóng', 'Closed'], ['', 'Tất cả', 'All']]

/* ================= SCR-23 Duyệt đơn vị ================= */
export function AdminOrganizationsPage() {
  const { tr } = useI18n()
  const [page, setPage] = useState(1); const [status, setStatus] = useState(''); const [kw, setKw] = useState('')
  const [creating, setCreating] = useState(false)
  const emptyOrg = { organizationName: '', industryField: '', addressText: '', websiteUrl: '', introductionText: '', contactName: '', jobTitle: '', email: '', password: '' }
  const [org, setOrg] = useState(emptyOrg)
  const [orgErrors, setOrgErrors] = useState<Record<string, string>>({})
  const createOrg = useAct(() => post('/admin/organizations', Object.fromEntries(Object.entries(org).map(([key, value]) => [key, key === 'password' ? value : value.trim()]))), { ok: tr('Đã tạo doanh nghiệp', 'Organization created'), invalidate: [['adm-orgs'], ['adm-overview'], ['adm-orgs-count']], onDone: () => { setCreating(false); setOrg(emptyOrg); setOrgErrors({}); setStatus('APPROVED'); setPage(1) } })
  const q = useQuery({ queryKey: ['adm-orgs', page, status, kw], queryFn: () => get<Paged<any>>('/admin/organizations', { page, pageSize: 15, status: status || undefined, keyword: kw || undefined }) })
  const [rej, setRej] = useState<any>(null); const [reason, setReason] = useState(''); const [jdPdf, setJdPdf] = useState<{ title: string; url: string } | null>(null); const [detail, setDetail] = useState<any>(null)
  const act = useAct((p: { id: number; status: string; reason?: string }) => patch(`/admin/organizations/${p.id}/status`, { status: p.status, reason: p.reason ?? null }), { ok: tr('Đã cập nhật trạng thái đơn vị', 'Organization status updated'), invalidate: [['adm-orgs'], ['adm-overview'], ['adm-orgs-count'], ['adm-orgs-pend-count']], onDone: () => { setRej(null); setReason(''); setDetail(null) } })
  return <>
    <PageHeader title={tr('Quản lý đơn vị tiếp nhận', 'Manage organizations')} subtitle={tr('Tạo doanh nghiệp và quản lý trạng thái hoạt động.', 'Create organizations and manage their status.')}
      action={<div className="flex flex-wrap gap-2"><div className="w-60"><Input placeholder={tr('Tìm tên đơn vị, email…', 'Search organization, email…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div><Button icon="add" onClick={() => { setOrg(emptyOrg); setOrgErrors({}); setCreating(true) }}>{tr('Thêm doanh nghiệp', 'Add organization')}</Button></div>} />
    <div className="flex flex-wrap gap-2">
      {ORG_TABS.map(([v, viLbl, enLbl]) => (
        <button key={v} type="button" onClick={() => { setStatus(v); setPage(1) }}
          className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors ${status === v ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
          {tr(viLbl, enLbl)}
        </button>
      ))}
    </div>
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Không có đơn vị phù hợp', 'No matching organizations')} icon="business" /> : <>
      <Table head={[tr('Đơn vị & Địa chỉ', 'Organization & Address'), tr('Lĩnh vực', 'Industry'), tr('Email chủ tài khoản', 'Owner Email'), tr('Ngày đăng ký', 'Registered'), tr('Trạng thái', 'Status'), tr('Thao tác', 'Actions')]}>{d.items.map((o: any) => (
        <tr key={o.organizationId} className="hover:bg-surface-canvas cursor-pointer" onClick={() => setDetail(o)}>
          <Td><div className="font-label text-on-surface">{o.organizationName}</div>{o.addressText && <div className="text-label-sm text-on-surface-muted font-normal truncate max-w-[260px]">{o.addressText}</div>}</Td>
          <Td className="text-on-surface-secondary">{o.industryField}</Td>
          <Td className="font-mono text-mono-sm text-on-surface-secondary">{o.ownerEmail}</Td>
          <Td className="tabular text-on-surface-muted">{fmtDate(o.createdAt)}</Td>
          <Td><StatusBadge status={o.approvalStatus} /></Td>
          <Td><div className="flex gap-gutter-xs justify-end" onClick={(e) => e.stopPropagation()}>
            {o.approvalStatus === 'APPROVED' && <Button size="sm" variant="danger" onClick={() => { setRej({ ...o, suspend: true }); setReason('') }}>{tr('Tạm ngưng', 'Suspend')}</Button>}
            {o.approvalStatus === 'SUSPENDED' && <Button size="sm" variant="secondary" onClick={() => act.mutate({ id: o.organizationId, status: 'APPROVED' })}>{tr('Mở lại', 'Reactivate')}</Button>}
          </div></Td>
        </tr>))}</Table>
      <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} /></>}</Async>
    <Modal open={creating} title={tr('Thêm doanh nghiệp', 'Add organization')} onClose={() => setCreating(false)} footer={<><Button variant="secondary" onClick={() => setCreating(false)}>{tr('Hủy', 'Cancel')}</Button><Button loading={createOrg.isPending} onClick={() => {
      const errs: Record<string, string> = {}; const required = (key: keyof typeof org, min: number, max: number) => { const n = org[key].trim().length; if (n < min || n > max) errs[key] = tr(`Nhập từ ${min} đến ${max} ký tự.`, `Enter ${min} to ${max} characters.`) }; required('organizationName', 2, 200); required('industryField', 2, 100); required('addressText', 5, 300); required('contactName', 2, 100); if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(org.email.trim()) || org.email.trim().length > 254) errs.email = tr('Nhập email hợp lệ.', 'Enter a valid email.'); if (org.password.length < 8 || new TextEncoder().encode(org.password).length > 72 || !/[A-Za-z]/.test(org.password) || !/[0-9]/.test(org.password)) errs.password = tr('Mật khẩu cần ít nhất 8 ký tự, gồm chữ và số, tối đa 72 byte.', 'Use at least 8 characters including letters and digits, up to 72 bytes.'); if (org.websiteUrl.trim()) { try { const u = new URL(org.websiteUrl.trim()); if (!['http:', 'https:'].includes(u.protocol) || org.websiteUrl.trim().length > 300) throw new Error() } catch { errs.websiteUrl = tr('Nhập website bắt đầu bằng http:// hoặc https://.', 'Enter a valid http:// or https:// website.') } }; setOrgErrors(errs); if (!Object.keys(errs).length) createOrg.mutate()
    }}>{tr('Tạo doanh nghiệp', 'Create organization')}</Button></>}>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-gutter-md">
        {([{ key: 'organizationName', vi: 'Tên doanh nghiệp', en: 'Organization name', max: 200 }, { key: 'industryField', vi: 'Lĩnh vực', en: 'Industry', max: 100 }, { key: 'addressText', vi: 'Địa chỉ', en: 'Address', max: 300 }, { key: 'websiteUrl', vi: 'Website', en: 'Website', max: 300 }, { key: 'contactName', vi: 'Người phụ trách', en: 'Contact person', max: 100 }, { key: 'jobTitle', vi: 'Chức vụ', en: 'Job title', max: 100 }, { key: 'email', vi: 'Email người phụ trách', en: 'Contact email', max: 254 }] as const).map(({ key, vi: label, en, max }) => <Field key={key} label={tr(label, en)} required={!['websiteUrl', 'jobTitle'].includes(key)} error={orgErrors[key]}><Input type={key === 'email' ? 'email' : 'text'} maxLength={max} value={org[key]} onChange={(e) => { setOrg({ ...org, [key]: e.target.value }); setOrgErrors({ ...orgErrors, [key]: '' }) }} /></Field>)}
        <Field label={tr('Mật khẩu ban đầu', 'Initial password')} required error={orgErrors.password} hint={tr('Ít nhất 8 ký tự, gồm chữ và số.', 'At least 8 characters, including letters and digits.')}><Input type="password" autoComplete="new-password" value={org.password} onChange={(e) => { setOrg({ ...org, password: e.target.value }); setOrgErrors({ ...orgErrors, password: '' }) }} /></Field><div className="sm:col-span-2"><Field label={tr('Giới thiệu', 'Introduction')}><Textarea maxLength={2000} value={org.introductionText} onChange={(e) => setOrg({ ...org, introductionText: e.target.value })} /></Field></div>
        <p className="sm:col-span-2 text-body-md text-on-surface-muted">{tr('Người phụ trách đăng nhập bằng email và mật khẩu do admin cấp.', 'The contact signs in with the email and password set by the admin.')}</p>
      </div>
    </Modal>
    <Modal open={!!detail} title={detail?.organizationName ?? ''} onClose={() => setDetail(null)}
      footer={detail ? <>
        <Button variant="secondary" onClick={() => setDetail(null)}>{tr('Đóng', 'Close')}</Button>
      </> : undefined}>
      {detail && (
        <div className="flex flex-col gap-gutter-sm text-body-md bg-surface-subtle rounded p-gutter-md">
          <div><span className="text-label-sm text-on-surface-muted">{tr('Lĩnh vực', 'Industry')}</span><p className="font-label">{detail.industryField || '—'}</p></div>
          <div><span className="text-label-sm text-on-surface-muted">{tr('Email chủ tài khoản', 'Owner Email')}</span><p className="font-mono text-mono-sm">{detail.ownerEmail || '—'}</p></div>
          <div><span className="text-label-sm text-on-surface-muted">{tr('Địa chỉ', 'Address')}</span><p>{detail.addressText || '—'}</p></div>
          <div className="flex items-center justify-between pt-1">
            <span>{tr('Số thành viên hoạt động:', 'Active members:')} <b>{detail.activeMemberCount ?? 0}</b></span>
            <StatusBadge status={detail.approvalStatus} />
          </div>
        </div>
      )}
    </Modal>
    <Modal open={!!rej} title={`${tr('Tạm ngưng:', 'Suspend:')} ${rej?.organizationName ?? ''}`} onClose={() => setRej(null)}
      footer={<><Button variant="secondary" onClick={() => setRej(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" disabled={reason.trim().length < 5} loading={act.isPending} onClick={() => act.mutate({ id: rej.organizationId, status: 'SUSPENDED', reason })}>{tr('Xác nhận', 'Confirm')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        {rej?.suspend && <Banner tone="warning">{tr('Tạm ngưng đơn vị sẽ đóng các tin tuyển dụng đang mở và chặn gửi Offer mới.', 'Suspending an organization will close its open postings and block new Offers.')}</Banner>}
        <Field label={tr('Lý do (tối thiểu 5 ký tự)', 'Reason (min 5 characters)')} required><Textarea rows={3} value={reason} onChange={(e) => setReason(e.target.value)} /></Field>
      </div>
    </Modal>
  </>
}

/* ================= SCR-24 Duyệt tin tuyển dụng ================= */
export function AdminPostingsPage() {
  const { lang, tr } = useI18n()
  const [page, setPage] = useState(1); const [status, setStatus] = useState('PENDING_APPROVAL')
  const [kw, setKw] = useState(''); const [orgId, setOrgId] = useState(''); const [termId, setTermId] = useState('')
  const [selected, setSelected] = useState<any>(null)
  const [rej, setRej] = useState<any>(null); const [reason, setReason] = useState(''); const [jdPdf, setJdPdf] = useState<{ title: string; url: string } | null>(null)
  const orgs = useQuery({ queryKey: ['adm-orgs-filter'], queryFn: () => get<Paged<any>>('/admin/organizations', { page: 1, pageSize: 100, status: 'APPROVED' }) })
  const terms = useQuery({ queryKey: ['adm-terms-filter'], queryFn: () => get<Paged<any>>('/admin/terms', { page: 1, pageSize: 50 }) })
  const q = useQuery({
    queryKey: ['adm-posts', page, status, kw, orgId, termId],
    queryFn: () => get<any>('/admin/job-postings', { page, pageSize: 15, status: status || undefined, keyword: kw || undefined, organizationId: orgId || undefined, termId: termId || undefined }),
  })
  const act = useAct((p: { id: number; decision: string; reason?: string }) => patch(`/admin/job-postings/${p.id}/status`, { decision: p.decision, reason: p.reason ?? null }),
    { ok: tr('Đã xử lý tin tuyển dụng', 'Job posting updated'), invalidate: [['adm-posts'], ['adm-overview']], onDone: () => { setRej(null); setReason(''); setSelected(null) } })
  return <>
    <PageHeader title={tr('Phê duyệt tin tuyển dụng', 'Job Posting Approvals')} subtitle={tr('Kiểm duyệt nội dung JD, kỹ năng và chỉ tiêu trước khi công bố tới sinh viên.', 'Review JD content, skills, and quotas before publishing to students.')} />
    {q.data && q.data.requiresAdminApproval === false && <Banner tone="info">{tr('Cấu hình hiện tại cho phép tin hợp lệ tự động công bố (không qua hàng chờ duyệt tay).', 'Current config allows valid postings to publish automatically without manual approval.')}</Banner>}
    <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
      <div className="flex flex-wrap gap-2">
        {POST_TABS.map(([v, viLbl, enLbl]) => (
          <button key={v} type="button" onClick={() => { setStatus(v); setPage(1); setSelected(null) }}
            className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors ${status === v ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>
            {tr(viLbl, enLbl)}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap gap-gutter-sm">
        <div className="w-48"><Input placeholder={tr('Tìm tiêu đề vị trí…', 'Search position title…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>
        <div className="w-44"><Select value={orgId} onChange={(e) => { setOrgId(e.target.value); setPage(1) }}><option value="">{tr('Mọi đơn vị', 'All organizations')}</option>{itemsOf<any>(orgs.data).map((o) => <option key={o.organizationId} value={o.organizationId}>{o.organizationName}</option>)}</Select></div>
        <div className="w-36"><Select value={termId} onChange={(e) => { setTermId(e.target.value); setPage(1) }}><option value="">{tr('Mọi kỳ', 'All terms')}</option>{itemsOf<any>(terms.data).map((t) => <option key={t.termId} value={t.termId}>{t.termCode}</option>)}</Select></div>
      </div>
    </div>
    <Async q={q}>{(d) => {
      const items: any[] = d.items ?? []
      const active = selected && items.find((x) => x.postingId === selected.postingId) ? selected : items[0] ?? null
      return items.length === 0 ? <Empty text={tr('Không có tin tuyển dụng phù hợp', 'No matching job postings')} icon="work_outline" /> : (
        <div className="grid lg:grid-cols-12 gap-gutter-lg items-start">
          <div className="lg:col-span-8 flex flex-col gap-gutter-md">
            <Table head={[tr('Vị trí & Đơn vị', 'Position & Organization'), tr('Chỉ tiêu', 'Quota'), tr('Hạn nộp', 'Deadline'), tr('Trạng thái', 'Status'), tr('Thao tác', 'Actions')]}>{items.map((p: any) => (
              <tr key={p.postingId} onClick={() => setSelected(p)} className={`cursor-pointer transition-colors ${active?.postingId === p.postingId ? 'bg-primary-tint/30' : 'hover:bg-surface-canvas'}`}>
                <Td><div className="font-label text-on-surface">{p.postingTitle}</div><div className="text-label-sm text-on-surface-muted font-normal">{p.organizationName}</div></Td>
                <Td className="tabular font-label">{p.quotaCount}</Td>
                <Td className="tabular text-on-surface-secondary whitespace-nowrap">{fmtDate(p.deadlineAt)}</Td>
                <Td><StatusBadge status={p.postingStatus} /></Td>
                <Td><div className="flex gap-gutter-xs justify-end" onClick={(e) => e.stopPropagation()}>
                  {p.postingStatus === 'PENDING_APPROVAL' && <><Button size="sm" loading={act.isPending && act.variables?.id === p.postingId} onClick={() => act.mutate({ id: p.postingId, decision: 'APPROVE' })}>{tr('Duyệt', 'Approve')}</Button><Button size="sm" variant="danger" onClick={() => { setRej(p); setReason('') }}>{tr('Từ chối', 'Reject')}</Button></>}
                </div></Td>
              </tr>))}</Table>
            <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} />
          </div>
          {active && (
            <aside className="lg:col-span-4 lg:sticky lg:top-24">
              <Card className="flex flex-col gap-gutter-md">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-label-sm text-on-surface-muted uppercase font-label">{tr('Xem nhanh JD', 'JD Quick View')}</p>
                    <h3 className="font-headline text-headline-sm text-on-surface mt-0.5">{active.postingTitle}</h3>
                    <p className="text-body-md text-on-surface-secondary">{active.organizationName}</p>
                  </div>
                  <StatusBadge status={active.postingStatus} />
                </div>
                <div className="flex flex-wrap gap-2 text-label-sm text-on-surface-muted">
                  <Pill>{vi(active.workMode, lang) || 'OJT'}</Pill>
                  {active.workLocationText && <span>· {active.workLocationText}</span>}
                  <span>· {tr('Hạn', 'Due')} {fmtDate(active.deadlineAt)}</span>
                </div>
                {!!active.majors?.length && <div><p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Ngành phù hợp', 'Eligible Majors')}</p><div className="flex flex-wrap gap-1">{active.majors.map((m: any, i: number) => { const txt = typeof m === 'string' ? m : (m.majorName ?? m.majorCode ?? m.name ?? ''); return <Chip key={m.majorId ?? m.majorCode ?? i}>{txt}</Chip> })}</div></div>}
                {!!active.skills?.length && <div><p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Kỹ năng yêu cầu', 'Required Skills')}</p><div className="flex flex-wrap gap-1">{active.skills.map((s: any, i: number) => { const txt = typeof s === 'string' ? s : (s.skillName ?? s.name ?? ''); return <Chip key={s.skillId ?? s.skillName ?? i}>{txt}</Chip> })}</div></div>}
                <div><p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Mô tả công việc', 'Job Description')}</p><p className="text-body-md whitespace-pre-line max-h-48 overflow-y-auto">{active.jobDescriptionText}</p></div>
                {active.requirementText && <div><p className="font-label text-label-sm text-on-surface-muted mb-1">{tr('Yêu cầu ứng viên', 'Candidate Requirements')}</p><p className="text-body-md whitespace-pre-line max-h-36 overflow-y-auto">{active.requirementText}</p></div>}
                <Button variant="secondary" icon="picture_as_pdf" full onClick={() => { const url = getOrgJdPdfUrl(active.organizationName) ?? `/org-jds/org-${String((((active.organizationId ?? 1) - 1) % 50) + 1).padStart(2, '0')}.pdf`; setJdPdf({ title: active.postingTitle, url }) }}>{tr('Xem file PDF JD đính kèm', 'View Attached JD PDF')}</Button>
                {active.postingStatus === 'PENDING_APPROVAL' && (
                  <div className="grid grid-cols-2 gap-gutter-sm pt-2 border-t border-border-hairline">
                    <Button full loading={act.isPending && act.variables?.id === active.postingId} onClick={() => act.mutate({ id: active.postingId, decision: 'APPROVE' })}>{tr('Phê duyệt tin', 'Approve Posting')}</Button>
                    <Button full variant="danger" onClick={() => { setRej(active); setReason('') }}>{tr('Từ chối', 'Reject')}</Button>
                  </div>
                )}
              </Card>
            </aside>
          )}
        </div>
      )
    }}</Async>
    <Modal open={!!rej} title={`${tr('Từ chối tin:', 'Reject posting:')} ${rej?.postingTitle ?? ''}`} onClose={() => setRej(null)}
      footer={<><Button variant="secondary" onClick={() => setRej(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" disabled={reason.trim().length < 5} loading={act.isPending} onClick={() => act.mutate({ id: rej.postingId, decision: 'REJECT', reason })}>{tr('Xác nhận từ chối', 'Confirm rejection')}</Button></>}>
      <Field label={tr('Lý do từ chối (tối thiểu 5 ký tự)', 'Rejection reason (min 5 characters)')} required><Textarea rows={3} value={reason} onChange={(e) => setReason(e.target.value)} /></Field>
    </Modal>
    <Modal open={!!jdPdf} maxWidth={780} title={jdPdf?.title ?? tr('File PDF JD đính kèm', 'Attached JD PDF')} onClose={() => setJdPdf(null)}
      footer={jdPdf ? <><a href={jdPdf.url} target="_blank" rel="noreferrer"><Button variant="secondary" icon="open_in_new">{tr('Mở tab mới', 'Open in new tab')}</Button></a><Button onClick={() => setJdPdf(null)}>{tr('Đóng', 'Close')}</Button></> : undefined}>
      <PdfViewer url={jdPdf?.url} />
    </Modal>
  </>
}

/* ================= SCR-25 Người dùng ================= */
export function AdminUsersPage() {
  const { lang, tr } = useI18n()
  const [page, setPage] = useState(1); const [role, setRole] = useState(''); const [status, setStatus] = useState(''); const [provider, setProvider] = useState(''); const [kw, setKw] = useState('')
  const q = useQuery({
    queryKey: ['adm-users', page, role, status, provider, kw],
    queryFn: () => get<Paged<any>>('/admin/users', { page, pageSize: 15, role: role || undefined, status: status || undefined, loginProvider: provider || undefined, keyword: kw || undefined }),
  })
  const [lock, setLock] = useState<any>(null); const [reason, setReason] = useState('')
  const [roleModal, setRoleModal] = useState<any>(null); const [newRole, setNewRole] = useState('STUDENT')
  const [resetTarget, setResetTarget] = useState<any>(null)
  const act = useAct((p: { id: number; status?: string; role?: string; lockReason?: string }) => patch(`/admin/users/${p.id}`, { status: p.status, role: p.role, lockReason: p.lockReason ?? null }),
    { ok: tr('Đã cập nhật tài khoản', 'Account updated'), invalidate: [['adm-users']], onDone: () => { setLock(null); setReason(''); setRoleModal(null) } })
  const resetPw = useAct((accountId: number) => post<any>(`/admin/users/${accountId}/reset-feid-password`), {
    onDone: (d) => { toast.success(tr(`Đã gửi mật khẩu mới tới ${d.sentToEmail ?? 'email sinh viên'}`, `New password sent to ${d.sentToEmail ?? 'student email'}`)); setResetTarget(null) },
  })
  return <>
    <PageHeader title={tr('Quản lý người dùng', 'User Management')} subtitle={tr('Quản lý tài khoản sinh viên FEID, đơn vị tiếp nhận và phân quyền P. QHDN.', 'Manage FEID student accounts, partners, and Industry Relations roles.')} />
    <div className="flex flex-wrap gap-gutter-sm">
      <div className="w-60"><Input placeholder={tr('Tìm tên, email, MSSV…', 'Search name, email, ID…')} value={kw} onChange={(e) => { setKw(e.target.value); setPage(1) }} /></div>
      <div className="w-40"><Select value={role} onChange={(e) => { setRole(e.target.value); setPage(1) }}><option value="">{tr('Mọi vai trò', 'All roles')}</option><option value="STUDENT">{tr('Sinh viên', 'Student')}</option><option value="RECRUITER">{tr('Đơn vị', 'Recruiter')}</option><option value="ADMIN">Admin</option></Select></div>
      <div className="w-40"><Select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1) }}><option value="">{tr('Mọi trạng thái', 'All statuses')}</option><option value="ACTIVE">{tr('Hoạt động', 'Active')}</option><option value="LOCKED">{tr('Đã khóa', 'Locked')}</option></Select></div>
      <div className="w-40"><Select value={provider} onChange={(e) => { setProvider(e.target.value); setPage(1) }}><option value="">{tr('Mọi nguồn ĐN', 'All providers')}</option><option value="FEID">FEID</option><option value="GOOGLE">Google</option></Select></div>
    </div>
    <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Không có người dùng phù hợp', 'No matching users')} icon="manage_accounts" /> : <>
      <Table head={[tr('Người dùng', 'User'), 'Email', tr('Vai trò', 'Role'), tr('Nguồn ĐN', 'Provider'), tr('Trạng thái', 'Status'), tr('Thao tác', 'Actions')]}>{d.items.map((u: any) => (
        <tr key={u.accountId} className="hover:bg-surface-canvas">
          <Td><div className="font-label text-on-surface">{u.displayName}</div>{u.feidUsername && <div className="font-mono text-mono-sm text-on-surface-muted">{u.feidUsername}</div>}</Td>
          <Td className="text-on-surface-secondary">{u.email}</Td>
          <Td><Pill>{vi(u.role, lang)}</Pill></Td>
          <Td><span className="font-mono text-mono-sm">{u.loginProvider}</span></Td>
          <Td><StatusBadge status={u.status} /></Td>
          <Td><div className="flex flex-wrap gap-1.5 justify-end">
            {u.loginProvider === 'FEID' && <Button size="sm" variant="secondary" onClick={() => setResetTarget(u)}>{tr('Đặt lại MK', 'Reset PW')}</Button>}
            <Button size="sm" variant="secondary" onClick={() => { setRoleModal(u); setNewRole(u.role) }}>{tr('Vai trò', 'Role')}</Button>
            {u.status === 'ACTIVE' && u.role !== 'ADMIN' && <Button size="sm" variant="danger" onClick={() => { setLock(u); setReason('') }}>{tr('Khóa', 'Lock')}</Button>}
            {u.status === 'LOCKED' && <Button size="sm" variant="secondary" onClick={() => act.mutate({ id: u.accountId, status: 'ACTIVE' })}>{tr('Mở khóa', 'Unlock')}</Button>}
          </div></Td>
        </tr>))}</Table>
      <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} /></>}</Async>
    <Modal open={!!lock} title={`${tr('Khóa tài khoản:', 'Lock account:')} ${lock?.displayName ?? ''}`} onClose={() => setLock(null)}
      footer={<><Button variant="secondary" onClick={() => setLock(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" disabled={reason.trim().length < 5} loading={act.isPending} onClick={() => act.mutate({ id: lock.accountId, status: 'LOCKED', lockReason: reason })}>{tr('Khóa tài khoản', 'Lock account')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <Field label={tr('Lý do khóa (tối thiểu 5 ký tự)', 'Lock reason (min 5 characters)')} required><Textarea rows={3} value={reason} onChange={(e) => setReason(e.target.value)} /></Field>
        <Banner tone="info">{tr('Phiên đăng nhập hiện tại của tài khoản này sẽ bị thu hồi ngay lập tức.', 'The current session for this account will be revoked immediately.')}</Banner>
      </div>
    </Modal>
    <Modal open={!!roleModal} title={`${tr('Phân quyền:', 'Assign role:')} ${roleModal?.displayName ?? ''}`} onClose={() => setRoleModal(null)}
      footer={<><Button variant="secondary" onClick={() => setRoleModal(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={act.isPending} onClick={() => act.mutate({ id: roleModal.accountId, role: newRole })}>{tr('Lưu vai trò', 'Save role')}</Button></>}>
      <Field label={tr('Vai trò hệ thống', 'System role')}><Select value={newRole} onChange={(e) => setNewRole(e.target.value)}><option value="STUDENT">{tr('Sinh viên (STUDENT)', 'Student (STUDENT)')}</option><option value="RECRUITER">{tr('Đơn vị tiếp nhận (RECRUITER)', 'Recruiter (RECRUITER)')}</option><option value="ADMIN">{tr('Quản trị P. QHDN (ADMIN)', 'Industry Relations Admin (ADMIN)')}</option></Select></Field>
    </Modal>
    <Modal open={!!resetTarget} title={tr('Đặt lại mật khẩu FEID', 'Reset FEID Password')} onClose={() => setResetTarget(null)}
      footer={<><Button variant="secondary" onClick={() => setResetTarget(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={resetPw.isPending} onClick={() => resetPw.mutate(resetTarget.accountId)}>{tr('Gửi mật khẩu mới', 'Send new password')}</Button></>}>
      <div className="flex flex-col gap-gutter-sm">
        <p>{tr('Hệ thống sẽ tạo mật khẩu tạm mới và gửi trực tiếp tới email', 'The system will generate a temporary password and send it to')} <span className="font-mono">{resetTarget?.email}</span>.</p>
        <Banner tone="info">{tr('Theo chính sách bảo mật, mật khẩu tạm không hiển thị trên giao diện.', 'Per security policy, the temporary password is not displayed on screen.')}</Banner>
      </div>
    </Modal>
  </>
}
