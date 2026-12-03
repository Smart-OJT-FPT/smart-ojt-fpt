import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link, useNavigate } from 'react-router-dom'
import { AppFooter, Brand } from '../../components/layout/Shells'
import { Banner, Button, Field, Icon, Input, Textarea } from '../../components/ui'
import { apiError, post } from '../../lib/api'
import { LangSwitch, trStatic, useI18n } from '../../lib/i18n'

declare global { interface Window { google?: any } }
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID as string | undefined

/** Lấy Google ID token qua Google Identity Services (nếu có client id). */
function googleIdToken(): Promise<string> {
  return new Promise((resolve, reject) => {
    if (!GOOGLE_CLIENT_ID) return reject(new Error(trStatic('Chưa cấu hình VITE_GOOGLE_CLIENT_ID', 'VITE_GOOGLE_CLIENT_ID is not configured')))
    const timer = window.setTimeout(() => {
      window.google?.accounts?.id?.cancel()
      reject(new Error(trStatic('Không nhận được xác thực Google. Hãy thử lại và kiểm tra cửa sổ đăng nhập.', 'Google sign-in did not complete. Please try again and check the sign-in window.')))
    }, 60000)
    const fail = (message: string) => { window.clearTimeout(timer); reject(new Error(message)) }
    const run = () => {
      window.google.accounts.id.initialize({ client_id: GOOGLE_CLIENT_ID, callback: (r: any) => { window.clearTimeout(timer); resolve(r.credential) } })
      window.google.accounts.id.prompt((moment: any) => {
        if (moment.isNotDisplayed?.() || moment.isSkippedMoment?.() || (moment.isDismissedMoment?.() && moment.getDismissedReason?.() !== 'credential_returned')) {
          fail(trStatic('Không thể hoàn tất xác thực Google. Hãy kiểm tra tài khoản Google và cấu hình địa chỉ trang.', 'Google sign-in could not be completed. Check your Google account and the configured site address.'))
        }
      })
    }
    if (window.google?.accounts) return run()
    const s = document.createElement('script'); s.src = 'https://accounts.google.com/gsi/client'; s.onload = run; s.onerror = () => fail(trStatic('Không tải được Google', 'Failed to load Google Sign-In'))
    document.head.appendChild(s)
  })
}

/* ---------------- SCR-14 Đăng ký đơn vị ---------------- */

/** Khung trang đăng ký: header 64px có nút "Quay lại đăng nhập" + card 760px vừa gọn 1 màn hình. */
function RegisterFrame({ children }: { children: React.ReactNode }) {
  const { tr } = useI18n()
  return (
    <div className="auth-glow">
      <div className="min-h-screen flex flex-col">
        <header className="h-16 bg-surface border-b border-border-hairline px-3 sm:px-page-margin">
          <div className="max-w-[1280px] h-full mx-auto flex items-center justify-between gap-2">
            <Brand height="h-8 sm:h-10" />
            <div className="flex items-center gap-2">
              <LangSwitch />
              <Link to="/login" className="inline-flex items-center justify-center whitespace-nowrap h-9 px-gutter-md rounded bg-surface border border-border-steel text-on-surface-body font-label text-label-md hover:bg-surface-subtle active:translate-y-[1px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary transition-colors duration-state-change">{tr('Quay lại đăng nhập', 'Back to sign in')}</Link>
            </div>
          </div>
        </header>
        <main className="flex-1 flex items-center justify-center px-gutter-md py-gutter-md">{children}</main>
      </div>
      <AppFooter />
    </div>
  )
}

export function OrgRegisterPage() {
  const { tr } = useI18n()
  const nav = useNavigate()
  const [err, setErr] = useState<string>()
  const [busy, setBusy] = useState(false)
  const [done, setDone] = useState(false)
  const schema = z.object({
    organizationName: z.string().min(2, tr('Nhập tên đơn vị', 'Enter organization name')).max(255),
    industryField: z.string().min(1, tr('Nhập lĩnh vực', 'Enter industry')).max(255),
    addressText: z.string().min(1, tr('Nhập địa chỉ', 'Enter address')),
    websiteUrl: z.string().url(tr('URL không hợp lệ', 'Invalid URL')).optional().or(z.literal('')),
    introductionText: z.string().optional(),
    contactName: z.string().min(1, tr('Nhập người liên hệ', 'Enter contact person')),
    jobTitle: z.string().min(1, tr('Nhập chức danh', 'Enter job title')),
  })
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(schema) })
  if (done) return (
    <RegisterFrame>
      <article className="w-full max-w-[640px] bg-surface border border-border-warm rounded-xl p-gutter-xl shadow-card flex flex-col items-center text-center gap-gutter-md">
        <span className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-success-bg text-success"><Icon name="check_circle" /></span>
        <h1 className="font-headline text-headline-md text-on-surface">{tr('Đã gửi đăng ký', 'Registration submitted')}</h1>
        <p className="text-body-md text-on-surface-muted">{tr('P. QHDN sẽ duyệt trong thời gian sớm nhất.', 'Industry Relations will review your request shortly.')}</p>
        <Button onClick={() => nav('/login')}>{tr('Về trang đăng nhập', 'Back to sign in')}</Button>
      </article>
    </RegisterFrame>
  )
  return (
    <RegisterFrame>
      <article className="w-full max-w-[760px] bg-surface border border-border-warm rounded-xl p-gutter-lg shadow-card">
        <header className="mb-gutter-md pb-gutter-sm border-b border-border-hairline">
          <h1 className="font-headline text-headline-md text-on-surface">{tr('Đăng ký cho Doanh Nghiệp', 'Organization Registration')}</h1>
          <p className="text-body-md text-on-surface-muted mt-1">{tr('Hồ sơ gửi P. QHDN phê duyệt trước khi đăng tin OJT', 'Profile is submitted to Industry Relations for approval before posting OJT jobs')}</p>
        </header>
        {err && <div className="mb-gutter-sm"><Banner tone="error">{err}</Banner></div>}
        <form className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm" onSubmit={handleSubmit(async (v) => {
          setErr(undefined); setBusy(true)
          try {
            const idToken = await googleIdToken()
            await post('/organizations/registrations', { idToken, ...v, websiteUrl: v.websiteUrl || undefined })
            setDone(true)
          } catch (e) { setErr(e instanceof Error && !('response' in e) ? e.message : apiError(e).message) } finally { setBusy(false) }
        })}>
          <Field label={tr('Tên doanh nghiệp', 'Organization name')} required error={errors.organizationName?.message}><Input placeholder={tr('VD: Công ty TNHH Phần mềm TechCorp Việt Nam', 'e.g. TechCorp Vietnam Software Co., Ltd.')} {...register('organizationName')} /></Field>
          <Field label={tr('Lĩnh vực hoạt động', 'Industry')} required error={errors.industryField?.message}><Input placeholder={tr('VD: Phát triển phần mềm & AI', 'e.g. Software Development & AI')} {...register('industryField')} /></Field>
          <Field label={tr('Địa chỉ làm việc', 'Work address')} required error={errors.addressText?.message}><Input placeholder={tr('VD: Khu Công nghệ cao, TP. Thủ Đức, TP.HCM', 'e.g. Saigon Hi-Tech Park, Thu Duc City, HCMC')} {...register('addressText')} /></Field>
          <Field label={tr('Website (tùy chọn)', 'Website (optional)')} error={errors.websiteUrl?.message}><Input placeholder="https://techcorp.vn" {...register('websiteUrl')} /></Field>
          <Field label={tr('Người phụ trách', 'Contact person')} required error={errors.contactName?.message}><Input placeholder={tr('VD: Trần Thị Minh Anh', 'e.g. Minh Anh Tran')} {...register('contactName')} /></Field>
          <Field label={tr('Chức vụ', 'Job title')} required error={errors.jobTitle?.message}><Input placeholder={tr('VD: HR Specialist', 'e.g. HR Specialist')} {...register('jobTitle')} /></Field>
          <div className="md:col-span-2"><Field label={tr('Giới thiệu ngắn', 'Short introduction')}><Textarea rows={2} placeholder={tr('Quy mô, sản phẩm chính và môi trường thực tập OJT tại doanh nghiệp…', 'Company size, main products, and OJT internship environment…')} {...register('introductionText')} /></Field></div>
          <div className="md:col-span-2 flex justify-end pt-gutter-xs"><Button type="submit" loading={busy} className="w-full sm:w-auto sm:px-gutter-xl">{tr('Gửi đăng ký', 'Submit registration')}</Button></div>
        </form>
      </article>
    </RegisterFrame>
  )
}
