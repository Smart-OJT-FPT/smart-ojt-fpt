import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link, useNavigate } from 'react-router-dom'
import { AuthShell } from '../../components/layout/Shells'
import { Button, Field, Input, Tabs, Banner, Textarea } from '../../components/ui'
import { useAuth } from '../../app/auth'
import { apiError, homeOf, post, SessionUser } from '../../lib/api'
import { toast } from '../../lib/toast'
import { trStatic, useI18n } from '../../lib/i18n'

declare global { interface Window { google?: any } }
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID as string | undefined
const DEV_ACCOUNTS = [
  { vi: 'Sinh viên SE203202', en: 'Student SE203202', email: 'nvmtamm@gmail.com' },
  { vi: 'Sinh viên SE203060', en: 'Student SE203060', email: 'sv.se203060@fpt.edu.vn' },
  { vi: 'Doanh nghiệp: FPT Software', en: 'Recruiter: FPT Software', email: 'recruiter.org02@ojt-partner.vn' },
  { vi: 'Admin P. QHDN', en: 'Admin (Industry Relations)', email: 'qhdn.admin@fe.edu.vn' },
]

/** Lấy Google ID token qua Google Identity Services (nếu có client id). */
function googleIdToken(): Promise<string> {
  return new Promise((resolve, reject) => {
    if (!GOOGLE_CLIENT_ID) return reject(new Error(trStatic('Chưa cấu hình VITE_GOOGLE_CLIENT_ID', 'VITE_GOOGLE_CLIENT_ID is not configured')))
    const run = () => {
      window.google.accounts.id.initialize({ client_id: GOOGLE_CLIENT_ID, callback: (r: any) => resolve(r.credential) })
      window.google.accounts.id.prompt()
    }
    if (window.google?.accounts) return run()
    const s = document.createElement('script'); s.src = 'https://accounts.google.com/gsi/client'; s.onload = run; s.onerror = () => reject(new Error(trStatic('Không tải được Google', 'Failed to load Google Sign-In')))
    document.head.appendChild(s)
  })
}

/* ---------------- SCR-01 Login ---------------- */
export function LoginPage() {
  const { tr } = useI18n()
  const [tab, setTab] = useState<'google' | 'feid'>('google')
  const [err, setErr] = useState<string>()
  const [busy, setBusy] = useState(false)
  const [show, setShow] = useState(false)
  const { loginGoogle, loginFeid, devLogin } = useAuth()
  const nav = useNavigate()
  const feidSchema = z.object({
    username: z.string().min(1, tr('Nhập MSSV', 'Enter Student ID')).max(50),
    password: z.string().min(1, tr('Nhập mật khẩu', 'Enter password')),
  })
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(feidSchema) })

  const done = (u: SessionUser) => nav(u.isPasswordChangeRequired ? '/change-password' : homeOf(u.role), { replace: true })
  const wrap = async (fn: () => Promise<void>) => {
    setErr(undefined); setBusy(true)
    try { await fn() } catch (e) { setErr(apiError(e).message) } finally { setBusy(false) }
  }

  return (
    <AuthShell title={tr('Đăng nhập SmartOJT', 'Sign in to SmartOJT')}>
      <Tabs value={tab} onChange={(t) => { setTab(t); setErr(undefined) }} items={[{ id: 'google', label: 'Google' }, { id: 'feid', label: tr('FEID (Sinh viên)', 'FEID (Student)') }]} />
      {err && <div className="mt-gutter-md"><Banner tone="error">{err}</Banner></div>}
      {tab === 'google' ? (
        <div className="mt-gutter-lg flex flex-col gap-gutter-md">
          <button type="button" disabled={busy}
            onClick={() => wrap(async () => {
              const r = await loginGoogle(await googleIdToken())
              if (r.registrationRequired) { toast.info(tr('Email chưa có tài khoản. Hãy đăng ký đơn vị.', 'Email is not registered yet. Please register your organization.')); nav('/register-organization') } else done(r.user!)
            })}
            className="w-full inline-flex items-center justify-center gap-gutter-sm h-11 px-gutter-lg rounded bg-surface border border-border-steel text-on-surface-body font-label text-label-lg hover:bg-surface-subtle active:translate-y-[1px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary transition-colors disabled:opacity-50">
            <svg className="w-5 h-5" viewBox="0 0 24 24" aria-hidden>
              <path fill="#4285F4" d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17Z" />
              <path fill="#34A853" d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24Z" />
              <path fill="#FBBC05" d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14Z" />
              <path fill="#EA4335" d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96Z" />
            </svg>
            {tr('Tiếp tục với Google', 'Continue with Google')}
          </button>
          <p className="text-body-md text-on-surface-muted text-center">{tr('Dành cho Doanh nghiệp, P. QHDN và Sinh viên (@fpt.edu.vn)', 'For Recruiters, Industry Relations & Students (@fpt.edu.vn)')}</p>
          <p className="text-body-md text-center"><Link to="/register-organization" className="text-primary font-label hover:underline">{tr('Đăng ký cho Doanh Nghiệp', 'Register as an Organization')}</Link></p>
        </div>
      ) : (
        <form className="mt-gutter-lg flex flex-col gap-gutter-md" onSubmit={handleSubmit((v) => wrap(async () => done(await loginFeid(v.username, v.password))))}>
          <Field label={tr('Mã số sinh viên (MSSV)', 'Student ID (MSSV)')} required error={errors.username?.message as string}>
            <Input placeholder={tr('VD: SE203202', 'e.g. SE203202')} autoComplete="username" {...register('username')} />
          </Field>
          <Field label={tr('Mật khẩu', 'Password')} required error={errors.password?.message as string}>
            <div className="relative flex items-center">
              <Input type={show ? 'text' : 'password'} placeholder={tr('Nhập mật khẩu FEID', 'Enter FEID password')} autoComplete="current-password" className="pr-10" {...register('password')} />
              <button type="button" aria-label={tr('Hiện mật khẩu', 'Show password')} onClick={() => setShow(!show)} className="absolute right-2 w-8 h-8 inline-flex items-center justify-center rounded-sm text-on-surface-muted hover:bg-surface-subtle">
                <span className="material-symbols-outlined text-[20px]">{show ? 'visibility_off' : 'visibility'}</span>
              </button>
            </div>
          </Field>
          <Button type="submit" loading={busy} full>{tr('Đăng nhập', 'Sign in')}</Button>
          <p className="text-body-md text-on-surface-muted text-center">{tr('Tài khoản FEID do FPT University cấp qua email trường. Không hỗ trợ tự đăng ký.', 'FEID accounts are issued by FPT University via campus email. Self-registration is not supported.')}</p>
        </form>
      )}
      {tab === 'google' && import.meta.env.DEV && (
        <div className="mt-gutter-lg pt-gutter-md border-t border-dashed border-border-steel flex flex-col gap-gutter-sm">
          <span className="font-label text-label-sm text-on-surface-muted uppercase tracking-[0.04em]">Dev-login</span>
          {DEV_ACCOUNTS.map((a) => (
            <Button key={a.email} variant="secondary" size="sm" disabled={busy} onClick={() => wrap(async () => done(await devLogin(a.email)))}>{tr(a.vi, a.en)}</Button>
          ))}
        </div>
      )}
    </AuthShell>
  )
}

/* ---------------- SCR-02 Đổi mật khẩu ---------------- */
export function ChangePasswordPage() {
  const { tr } = useI18n()
  const { changePassword, logout, user } = useAuth()
  const nav = useNavigate()
  const [err, setErr] = useState<string>()
  const [busy, setBusy] = useState(false)
  const [showPw, setShowPw] = useState(false)
  const pwSchema = z.object({
    currentPassword: z.string().min(1, tr('Nhập mật khẩu hiện tại', 'Enter current password')),
    newPassword: z.string().min(8, tr('Tối thiểu 8 ký tự', 'Minimum 8 characters')).regex(/[A-Za-z]/, tr('Cần có chữ cái', 'Must contain a letter')).regex(/\d/, tr('Cần có chữ số', 'Must contain a digit')),
    confirm: z.string(),
  }).refine((v) => v.newPassword === v.confirm, { path: ['confirm'], message: tr('Mật khẩu nhập lại không khớp', 'Passwords do not match') })
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(pwSchema) })
  return (
    <AuthShell
      title={tr('Đổi mật khẩu FEID', 'Change FEID Password')}
      subtitle={user?.isPasswordChangeRequired ? tr('Lần đăng nhập đầu tiên — vui lòng cập nhật mật khẩu mới', 'First sign-in — please set a new password') : tr('Cập nhật mật khẩu tài khoản sinh viên FEID', 'Update your FEID student account password')}
      right={<Button variant="secondary" size="sm" icon="logout" onClick={() => logout().then(() => nav('/login'))}>{tr('Đăng xuất', 'Sign out')}</Button>}
    >
      {user?.isPasswordChangeRequired && (
        <div className="mb-gutter-md rounded-md border border-warning-border bg-warning-bg px-3.5 py-2.5 text-body-md text-warning">
          {tr('Bạn cần đổi mật khẩu mặc định trước khi tiếp tục sử dụng SmartOJT.', 'You must change your default password before continuing to use SmartOJT.')}
        </div>
      )}
      {err && <div className="mb-gutter-md"><Banner tone="error">{err}</Banner></div>}
      <form className="flex flex-col gap-gutter-md" onSubmit={handleSubmit(async (v) => {
        setErr(undefined); setBusy(true)
        try { await changePassword(v.currentPassword, v.newPassword); toast.success(tr('Đã cập nhật mật khẩu', 'Password updated')); nav(homeOf(user!.role), { replace: true }) }
        catch (e) { setErr(apiError(e).message) } finally { setBusy(false) }
      })}>
        <Field label={tr('Mật khẩu hiện tại', 'Current password')} required error={errors.currentPassword?.message as string}><Input type={showPw ? 'text' : 'password'} autoComplete="current-password" {...register('currentPassword')} /></Field>
        <Field label={tr('Mật khẩu mới', 'New password')} required error={errors.newPassword?.message as string} hint={tr('Tối thiểu 8 ký tự, gồm chữ và số', 'Minimum 8 characters, including letters and numbers')}><Input type={showPw ? 'text' : 'password'} autoComplete="new-password" {...register('newPassword')} /></Field>
        <Field label={tr('Nhập lại mật khẩu mới', 'Confirm new password')} required error={errors.confirm?.message as string}><Input type={showPw ? 'text' : 'password'} autoComplete="new-password" {...register('confirm')} /></Field>
        <label className="inline-flex items-center gap-2 text-body-md text-on-surface-secondary cursor-pointer select-none">
          <input type="checkbox" checked={showPw} onChange={(e) => setShowPw(e.target.checked)} className="rounded border-border-steel" />
          {tr('Hiện mật khẩu', 'Show passwords')}
        </label>
        <Button type="submit" loading={busy} full>{tr('Cập nhật mật khẩu', 'Update password')}</Button>
      </form>
    </AuthShell>
  )
}

/* ---------------- SCR-14 Đăng ký đơn vị ---------------- */
const orgSchema = z.object({
  organizationName: z.string().min(2, 'Nhập tên đơn vị').max(255),
  industryField: z.string().min(1, 'Nhập lĩnh vực').max(255),
  addressText: z.string().min(1, 'Nhập địa chỉ'),
  websiteUrl: z.string().url('URL không hợp lệ').optional().or(z.literal('')),
  introductionText: z.string().optional(),
  contactName: z.string().min(1, 'Nhập người liên hệ'),
  jobTitle: z.string().min(1, 'Nhập chức danh'),
})
export function OrgRegisterPage() {
  const nav = useNavigate()
  const [err, setErr] = useState<string>()
  const [busy, setBusy] = useState(false)
  const [done, setDone] = useState(false)
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(orgSchema) })
  if (done) return (
    <AuthShell title="Đã gửi đăng ký" subtitle="P. QHDN sẽ duyệt trong thời gian sớm nhất" width={560}>
      <Button full onClick={() => nav('/login')}>Về trang đăng nhập</Button>
    </AuthShell>
  )
  return (
    <AuthShell title="Đăng ký cho Doanh Nghiệp" subtitle="Dùng tài khoản Google công việc của doanh nghiệp" width={560}>
      {err && <div className="mb-gutter-md"><Banner tone="error">{err}</Banner></div>}
      <form className="flex flex-col gap-gutter-md" onSubmit={handleSubmit(async (v) => {
        setErr(undefined); setBusy(true)
        try {
          const idToken = await googleIdToken()
          await post('/organizations/registrations', { idToken, ...v, websiteUrl: v.websiteUrl || undefined })
          setDone(true)
        } catch (e) { setErr(e instanceof Error && !('response' in e) ? e.message : apiError(e).message) } finally { setBusy(false) }
      })}>
        <Field label="Tên đơn vị" required error={errors.organizationName?.message}><Input {...register('organizationName')} /></Field>
        <div className="grid sm:grid-cols-2 gap-gutter-md">
          <Field label="Lĩnh vực" required error={errors.industryField?.message}><Input {...register('industryField')} /></Field>
          <Field label="Website" error={errors.websiteUrl?.message}><Input placeholder="https://" {...register('websiteUrl')} /></Field>
        </div>
        <Field label="Địa chỉ" required error={errors.addressText?.message}><Input {...register('addressText')} /></Field>
        <div className="grid sm:grid-cols-2 gap-gutter-md">
          <Field label="Người liên hệ" required error={errors.contactName?.message}><Input {...register('contactName')} /></Field>
          <Field label="Chức danh" required error={errors.jobTitle?.message}><Input {...register('jobTitle')} /></Field>
        </div>
        <Field label="Giới thiệu ngắn"><Textarea {...register('introductionText')} /></Field>
        <Button type="submit" loading={busy} full>Gửi đăng ký</Button>
        <p className="text-center text-body-md"><Link to="/login" className="text-primary font-label hover:underline">Quay lại đăng nhập</Link></p>
      </form>
    </AuthShell>
  )
}
