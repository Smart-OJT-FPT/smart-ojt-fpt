import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Banner, Button, Empty, Field, Icon, Input, Modal, Pill, Select, StatusBadge, Table, Td, Textarea } from '../../components/ui'
import { Async, useAct } from '../../lib/hooks'
import { get, itemsOf, post, put } from '../../lib/api'
import { useI18n } from '../../lib/i18n'
import { getOrgLogoUrl } from '../../lib/orgLogos'
import { Heading, InlineTabs, Panel } from './components'

/* ================= SCR-15 Hồ sơ đơn vị ================= */
type Tab = 'info' | 'members'

export function OrgProfilePage() {
  const { tr } = useI18n()
  const [tab, setTab] = useState<Tab>('info')
  const q = useQuery({ queryKey: ['org'], queryFn: () => get<any>('/organizations/me') })
  const members = useQuery({ queryKey: ['org-members'], queryFn: () => get<any>('/organizations/me/members') })
  const memberCount = members.data ? itemsOf<any>(members.data).length : undefined
  return <>
    <Heading title={tr('Thông tin doanh nghiệp', 'Organization Profile')} subtitle={tr('Cập nhật hồ sơ đơn vị và quản lý người phỏng vấn.', 'Update organization profile and manage interviewers.')}
      badge={q.data?.approvalStatus ? <StatusBadge status={q.data.approvalStatus} /> : undefined} />
    <InlineTabs label={tr('Quản lý hồ sơ đơn vị', 'Manage organization profile')} value={tab} onChange={setTab}
      items={[{ id: 'info', label: tr('Thông tin đơn vị', 'Organization Info') }, { id: 'members', label: `${tr('Thành viên & Người phỏng vấn', 'Members & Interviewers')}${memberCount != null ? ` (${memberCount})` : ''}` }]} />
    {tab === 'info' ? <Async q={q}>{(o) => <OrgForm o={o} memberCount={memberCount} />}</Async> : <MembersPanel q={members} />}
  </>
}

function OrgForm({ o, memberCount }: { o: any; memberCount?: number }) {
  const { tr } = useI18n()
  const [logoFailed, setLogoFailed] = useState(false)
  const orgSchema = z.object({
    organizationName: z.string().min(2, tr('Nhập tên đơn vị', 'Enter organization name')),
    industryField: z.string().min(1, tr('Nhập lĩnh vực', 'Enter industry')),
    addressText: z.string().min(1, tr('Nhập địa chỉ', 'Enter address')),
    websiteUrl: z.string().url(tr('URL không hợp lệ', 'Invalid URL')).or(z.literal('')).optional(),
    introductionText: z.string().optional(),
  })
  const { register, handleSubmit, watch, formState: { errors } } = useForm({ resolver: zodResolver(orgSchema), defaultValues: { ...o, websiteUrl: o.websiteUrl ?? '', introductionText: o.introductionText ?? '' } })
  const save = useAct((v: any) => put('/organizations/me', v), { ok: tr('Đã lưu hồ sơ đơn vị', 'Organization profile saved'), invalidate: [['org']] })
  const liveName = watch('organizationName') || o.organizationName || ''
  const liveIndustry = watch('industryField') || o.industryField || ''
  const liveWebsite = watch('websiteUrl') || o.websiteUrl || ''
  const liveAddress = watch('addressText') || o.addressText || ''
  const logoUrl = !logoFailed ? getOrgLogoUrl(liveName, liveWebsite) : null
  const initials = liveName.trim().split(/\s+/).slice(0, 2).map((w: string) => w[0]?.toUpperCase() ?? '').join('') || 'DN'

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-gutter-md items-stretch">
      <div className="lg:col-span-1 flex flex-col gap-gutter-md h-full">
        <article className="bg-surface border border-border-warm rounded-lg shadow-card overflow-hidden flex flex-col h-full">
          <div className="relative h-36 bg-gradient-to-br from-primary/20 via-primary-tint to-surface-subtle overflow-hidden">
            <img
              src="/landing/partner-campus.png"
              alt={liveName}
              className="w-full h-full object-cover opacity-85"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/50 via-black/15 to-transparent" />
            {o.approvalStatus && (
              <div className="absolute top-3 right-3">
                <StatusBadge status={o.approvalStatus} />
              </div>
            )}
          </div>
          <div className="px-gutter-lg pb-gutter-lg flex flex-col items-center text-center -mt-11 relative z-10 flex-1">
            <div className="w-20 h-20 rounded-xl bg-white border-2 border-white shadow-card flex items-center justify-center overflow-hidden p-2 mb-gutter-sm">
              {logoUrl ? (
                <img
                  src={logoUrl}
                  alt={liveName}
                  className="w-full h-full object-contain"
                  onError={() => setLogoFailed(true)}
                />
              ) : (
                <span className="font-headline text-headline-md text-primary">{initials}</span>
              )}
            </div>
            <h2 className="font-headline text-headline-sm text-on-surface leading-snug">{liveName}</h2>
            {liveIndustry && (
              <p className="font-label text-label-md text-primary mt-1">{liveIndustry}</p>
            )}
            <dl className="w-full mt-gutter-md pt-gutter-md border-t border-border-hairline flex flex-col gap-gutter-sm text-left text-body-md">
              {liveWebsite && (
                <div className="flex items-start gap-2 text-on-surface-secondary">
                  <Icon name="language" className="text-[18px] text-on-surface-muted shrink-0 mt-0.5" />
                  <a href={liveWebsite} target="_blank" rel="noreferrer" className="truncate hover:text-primary hover:underline">
                    {liveWebsite.replace(/^https?:\/\//, '')}
                  </a>
                </div>
              )}
              {liveAddress && (
                <div className="flex items-start gap-2 text-on-surface-secondary">
                  <Icon name="location_on" className="text-[18px] text-on-surface-muted shrink-0 mt-0.5" />
                  <span className="line-clamp-2">{liveAddress}</span>
                </div>
              )}
              {memberCount != null && (
                <div className="flex items-center gap-2 text-on-surface-secondary">
                  <Icon name="group" className="text-[18px] text-on-surface-muted shrink-0" />
                  <span>{memberCount} {tr('thành viên & người phỏng vấn', 'members & interviewers')}</span>
                </div>
              )}
            </dl>
          </div>
        </article>
      </div>
      <div className="lg:col-span-2 h-full">
        <Panel className="h-full">
          {o.approvalStatus !== 'APPROVED' && <Banner>{tr('Đơn vị cần được P. QHDN duyệt trước khi đăng tin.', 'Your organization must be approved by Industry Relations before posting jobs.')}</Banner>}
          <form className="flex flex-col gap-gutter-lg h-full justify-between" onSubmit={handleSubmit((v) => save.mutate(v))}>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
              <div className="md:col-span-2"><Field label={tr('Tên đơn vị tiếp nhận', 'Organization name')} required error={errors.organizationName?.message as string}><Input {...register('organizationName')} /></Field></div>
              <Field label={tr('Lĩnh vực hoạt động', 'Industry')} required error={errors.industryField?.message as string}><Input {...register('industryField')} /></Field>
              <Field label="Website" error={errors.websiteUrl?.message as string}><Input placeholder="https://" {...register('websiteUrl')} /></Field>
              <div className="md:col-span-2"><Field label={tr('Địa chỉ làm việc', 'Work address')} required error={errors.addressText?.message as string}><Input {...register('addressText')} /></Field></div>
              <div className="md:col-span-2"><Field label={tr('Giới thiệu ngắn về đơn vị', 'Short introduction')}><Textarea rows={4} {...register('introductionText')} /></Field></div>
            </div>
            <div className="flex items-center justify-end pt-gutter-md border-t border-border-hairline">
              <Button type="submit" loading={save.isPending}>{tr('Lưu thay đổi', 'Save changes')}</Button>
            </div>
          </form>
        </Panel>
      </div>
    </div>
  )
}

function MembersPanel({ q }: { q: any }) {
  const { tr } = useI18n()
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<any>(null)
  return (
    <div className="flex flex-col gap-gutter-md">
      <Async q={q}>{(m: any) => {
        const items = itemsOf<any>(m)
        return <>
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-sm">
            <span className="self-start px-3 py-1.5 rounded-full bg-surface border border-border-hairline font-label text-label-sm text-on-surface-body">{tr('Đang hoạt động:', 'Active:')} {items.filter((x) => x.isActive !== false).length} {tr('thành viên', 'members')}</span>
            <Button icon="person_add" onClick={() => setOpen(true)}>{tr('Thêm thành viên', 'Add member')}</Button>
          </div>
          {items.length === 0 ? <Empty text={tr('Chưa có thành viên', 'No members yet')} icon="group" /> : (
            <Table head={[tr('Họ và tên', 'Full name'), 'Email', tr('Chức danh', 'Job title'), tr('Vai trò', 'Role'), tr('Trạng thái', 'Status'), tr('Thao tác', 'Actions')]}>{items.map((x) => (
              <tr key={x.memberId} className="hover:bg-surface-canvas">
                <Td className="font-label text-label-md text-on-surface">{x.fullName}</Td>
                <Td className="text-on-surface-secondary">{x.email}</Td>
                <Td className="text-on-surface-secondary">{x.jobTitle ?? '—'}</Td>
                <Td><Pill tone={x.memberRole === 'OWNER' ? 'info' : 'neutral'}>{x.memberRole}</Pill></Td>
                <Td><Pill tone={x.isActive ? 'success' : 'neutral'}>{x.isActive ? tr('Hoạt động', 'Active') : tr('Ngưng', 'Inactive')}</Pill></Td>
                <Td><div className="flex items-center gap-gutter-sm"><Button size="sm" variant="secondary" onClick={() => setEditing(x)}>{tr('Sửa', 'Edit')}</Button><MemberStatus m={x} /></div></Td>
              </tr>))}</Table>)}
        </>
      }}</Async>
      <AddMemberModal open={open} onClose={() => setOpen(false)} />
      {editing && <EditMemberModal member={editing} onClose={() => setEditing(null)} />}
    </div>
  )
}

function EditMemberModal({ member, onClose }: { member: any; onClose: () => void }) {
  const { tr } = useI18n()
  const schema = z.object({
    fullName: z.string().trim().min(2, tr('Nhập ít nhất 2 ký tự', 'Enter at least 2 characters')).max(100, tr('Tối đa 100 ký tự', 'Maximum 100 characters')),
    jobTitle: z.string(),
    memberRole: z.enum(['OWNER', 'RECRUITER', 'INTERVIEWER']),
  })
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(schema),
    defaultValues: { fullName: member.fullName, jobTitle: member.jobTitle ?? '', memberRole: member.memberRole },
  })
  const save = useAct((values: z.infer<typeof schema>) => put(`/organizations/me/members/${member.memberId}`, {
    ...values,
    isActive: member.isActive,
  }), { ok: tr('Đã cập nhật thành viên', 'Member updated'), invalidate: [['org-members']], onDone: onClose })
  return (
    <Modal open title={tr('Sửa thành viên', 'Edit member')} onClose={onClose}
      footer={<><Button variant="secondary" onClick={onClose}>{tr('Hủy', 'Cancel')}</Button><Button loading={save.isPending} onClick={handleSubmit((values) => save.mutate(values))}>{tr('Lưu thay đổi', 'Save changes')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <Field label={tr('Họ và tên', 'Full name')} required error={errors.fullName?.message as string}><Input {...register('fullName')} /></Field>
        <Field label="Email"><Input value={member.email} disabled /></Field>
        <Field label={tr('Chức danh', 'Job title')}><Input {...register('jobTitle')} /></Field>
        <Field label={tr('Vai trò', 'Role')} required>
          <Select {...register('memberRole')}>
            {member.memberRole === 'OWNER' && <option value="OWNER">{tr('Chủ đơn vị', 'Owner')}</option>}
            <option value="INTERVIEWER">{tr('Người phỏng vấn', 'Interviewer')}</option>
            <option value="RECRUITER">{tr('Nhà tuyển dụng', 'Recruiter')}</option>
          </Select>
        </Field>
      </div>
    </Modal>
  )
}

function MemberStatus({ m }: { m: any }) {
  const { tr } = useI18n()
  const toggle = useAct(() => put(`/organizations/me/members/${m.memberId}`, { fullName: m.fullName, jobTitle: m.jobTitle, memberRole: m.memberRole, isActive: !m.isActive }),
    { ok: m.isActive ? tr('Đã vô hiệu hóa thành viên', 'Member deactivated') : tr('Đã kích hoạt thành viên', 'Member activated'), invalidate: [['org-members']] })
  if (m.memberRole === 'OWNER') return null
  return <Button size="sm" variant="secondary" loading={toggle.isPending} onClick={() => toggle.mutate()}>{m.isActive ? tr('Vô hiệu', 'Deactivate') : tr('Kích hoạt', 'Activate')}</Button>
}

function AddMemberModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { tr } = useI18n()
  const memberSchema = z.object({ fullName: z.string().min(2, tr('Nhập họ tên', 'Enter full name')), email: z.string().email(tr('Email không hợp lệ', 'Invalid email')), jobTitle: z.string().optional(), memberRole: z.enum(['RECRUITER', 'INTERVIEWER']) })
  const { register, handleSubmit, reset, formState: { errors } } = useForm({ resolver: zodResolver(memberSchema), defaultValues: { memberRole: 'INTERVIEWER' as const } })
  const add = useAct((v: any) => post('/organizations/me/members', v), { ok: tr('Đã thêm thành viên', 'Member added'), invalidate: [['org-members']], onDone: () => { reset(); onClose() } })
  return (
    <Modal open={open} title={tr('Thêm thành viên', 'Add Member')} onClose={onClose}
      footer={<><Button variant="secondary" onClick={onClose}>{tr('Hủy', 'Cancel')}</Button><Button loading={add.isPending} onClick={handleSubmit((v) => add.mutate(v))}>{tr('Thêm', 'Add')}</Button></>}>
      <div className="flex flex-col gap-gutter-md">
        <Field label={tr('Họ và tên', 'Full name')} required error={errors.fullName?.message as string}><Input {...register('fullName')} /></Field>
        <Field label="Email" required error={errors.email?.message as string}><Input type="email" {...register('email')} /></Field>
        <Field label={tr('Chức danh', 'Job title')}><Input {...register('jobTitle')} /></Field>
        <Field label={tr('Vai trò', 'Role')} required><Select {...register('memberRole')}><option value="INTERVIEWER">{tr('Người phỏng vấn', 'Interviewer')}</option><option value="RECRUITER">{tr('Nhà tuyển dụng', 'Recruiter')}</option></Select></Field>
      </div>
    </Modal>
  )
}
