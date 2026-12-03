import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { ReactNode, useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Button, Icon, Modal } from '../ui'
import { useAuth } from '../../app/auth'
import { get, Role } from '../../lib/api'
import { useNotificationHub } from '../../lib/signalr'
import { LangSwitch, useI18n } from '../../lib/i18n'

export function Brand({ height = 'h-7 sm:h-9' }: { height?: string }) {
  return (
    <span className="flex items-center gap-1.5 sm:gap-gutter-sm shrink-0">
      <img src="/logo-fpt.png" alt="FPT Education" className={`${height} w-auto object-contain shrink-0`} />
      <span className="w-px h-5 sm:h-7 bg-border-steel" aria-hidden />
      <span className="font-headline text-[16px] sm:text-headline-md text-on-surface tracking-tight leading-none">Smart<span className="text-primary">OJT</span></span>
    </span>
  )
}

export function AppFooter({ bordered = false }: { bordered?: boolean }) {
  const { tr } = useI18n()
  return (
    <footer className={`py-gutter-lg px-page-margin text-body-md text-on-surface-muted ${bordered ? 'border-t border-border-hairline bg-surface' : ''}`}>
      <div className="max-w-content mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
        <span>© 2026 SmartOJT · {tr('ĐH FPT TP.HCM · Nhóm VETERAN', 'FPT University HCM · Team VETERAN')}</span>
        <span className="flex flex-wrap items-center justify-center gap-x-2 gap-y-1">
          <span>P. QHDN:</span>
          <a href="tel:0934177713" className="hover:text-on-surface underline-offset-2 hover:underline">0934 177 713</a>
          <span>·</span>
          <a href="mailto:qhdn.fuhcm@fe.edu.vn" className="hover:text-on-surface underline-offset-2 hover:underline">qhdn.fuhcm@fe.edu.vn</a>
        </span>
      </div>
    </footer>
  )
}

/** Khung Auth/Public: card giữa (SCR-01, 02, 14). */
export function AuthShell({ children, width = 440, title, subtitle, right }: { children: ReactNode; width?: number; title: string; subtitle?: string; right?: ReactNode }) {
  return (
    <div className="auth-glow">
      <div className="min-h-screen flex flex-col">
        <header className="h-20 bg-surface border-b border-border-hairline px-3 sm:px-page-margin">
          <div className="max-w-[1280px] h-full mx-auto flex items-center justify-between gap-2">
            <Brand height="h-8 sm:h-11" />
            <div className="flex items-center gap-2">
              <LangSwitch />
              {right}
            </div>
          </div>
        </header>
        <main className="flex-1 flex items-center justify-center px-gutter-md py-gutter-lg">
          <article className="w-full flex flex-col bg-surface border border-border-warm rounded-xl p-gutter-xl shadow-card" style={{ maxWidth: width }}>
            <header className="flex flex-col items-center text-center mb-gutter-lg">
              <img src="/logo-fpt.png" alt="FPT" className="h-11 w-auto mb-gutter-md" />
              <h1 className="font-headline text-headline-md text-on-surface">{title}</h1>
              {subtitle && <p className="text-body-md text-on-surface-muted mt-gutter-xs">{subtitle}</p>}
            </header>
            {children}
          </article>
        </main>
      </div>
      <AppFooter />
    </div>
  )
}
type NavItem = { to: string; vi: string; en: string; end?: boolean; also?: string[] }
const NAV: Record<Role, NavItem[]> = {
  STUDENT: [
    { to: '/student', vi: 'Giới thiệu', en: 'Overview', end: true },
    { to: '/student/jobs', vi: 'Tìm vị trí', en: 'Find Jobs' },
    { to: '/student/applications', vi: 'Đơn ứng tuyển', en: 'Applications' },
    { to: '/student/proposals', vi: 'Đề xuất OJT', en: 'Propose OJT' },
    { to: '/student/interviews', vi: 'Phỏng vấn & AI', en: 'Interviews & AI', also: ['/student/offers'] },
    { to: '/student/chatbot', vi: 'Trợ lý OJT', en: 'OJT Chatbot' },
  ],
  RECRUITER: [
    { to: '/recruiter/postings', vi: 'Tin tuyển dụng', en: 'Job Postings' },
    { to: '/recruiter/interviews', vi: 'Lịch phỏng vấn', en: 'Interviews' },
    { to: '/recruiter/offers', vi: 'Lời mời thực tập', en: 'Offers' },
  ],
  ADMIN: [
    { to: '/admin', vi: 'Tổng quan', en: 'Overview', end: true },
    { to: '/admin/students', vi: 'Sinh viên', en: 'Students' },
    { to: '/admin/proposals', vi: 'Đề xuất', en: 'Proposals' },
    { to: '/admin/postings', vi: 'Duyệt tin', en: 'Postings' },
    { to: '/admin/knowledge-base', vi: 'Tri thức', en: 'Knowledge' },
    { to: '/admin/terms', vi: 'Kỳ OJT', en: 'Terms' },
    { to: '/admin/users', vi: 'Tài khoản', en: 'Users' },
  ],
}
const isActive = (n: NavItem, path: string) => [n.to, ...(n.also ?? [])].some((t) => (n.end ? path === t : path === t || path.startsWith(t + '/')))
const ROLE_LABEL: Record<Role, { vi: string; en: string }> = {
  STUDENT: { vi: 'Sinh viên', en: 'Student' },
  RECRUITER: { vi: 'Đơn vị tiếp nhận', en: 'Recruiter' },
  ADMIN: { vi: 'P. QHDN', en: 'Admin' },
}

/** Khung workspace 3 vai trò: topbar sticky 80px + pill nav + chuông + account pill. */
export function AppShell({ role }: { role: Role }) {
  const { user, logout } = useAuth()
  const { lang, setLang, tr } = useI18n()
  const nav = useNavigate()
  const [open, setOpen] = useState(false)
  const [menu, setMenu] = useState(false)
  const [langModal, setLangModal] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)
  const { pathname } = useLocation()

  useEffect(() => {
    if (!menu) return
    const onDown = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) setMenu(false)
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMenu(false)
    }
    document.addEventListener('mousedown', onDown)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', onDown)
      document.removeEventListener('keydown', onKey)
    }
  }, [menu])

  // SignalR đẩy thông báo; mất kết nối thì polling 30s, đang kết nối vẫn quét nền 120s phòng sự kiện bị lỡ
  const hubUp = useNotificationHub(role !== 'ADMIN')
  const { data } = useQuery({ queryKey: ['notif-count'], queryFn: () => get<{ unreadCount: number }>('/notifications', { unreadOnly: true, pageSize: 1 }), refetchInterval: hubUp ? 120000 : 30000, enabled: role !== 'ADMIN' })
  const unread = data?.unreadCount ?? 0
  const fullBleed = role === 'STUDENT' && pathname.startsWith('/student/chatbot') // SCR-12: sidebar + khung chat chiếm hết bề ngang
  const maxW = role === 'ADMIN' ? 'max-w-[1360px]' : 'max-w-[1280px]'
  const link = (n: NavItem) =>
    `${role === 'ADMIN' ? 'px-2.5 py-1.5 text-[13px]' : 'px-3 py-2 text-label-md'} rounded-sm font-label whitespace-nowrap transition-colors duration-state-change ease-state-change ${isActive(n, pathname) ? 'bg-primary-tint border border-primary-border text-on-primary-tint' : 'text-on-surface-secondary hover:text-on-surface hover:bg-surface-subtle border border-transparent'}`
  return (
    <div className={role === 'STUDENT' ? 'bg-surface-canvas' : 'bg-surface-app'}>
      <div className="min-h-screen flex flex-col">
        <header className="sticky top-0 z-30 h-20 bg-surface/90 backdrop-blur-md border-b border-border-hairline px-3 sm:px-page-margin">
          <div className={`${maxW} h-full mx-auto flex items-center justify-between gap-1.5 sm:gap-gutter-sm`}>
            <Brand />
            <nav className="hidden xl:flex items-center gap-gutter-xs min-w-0" aria-label={tr('Điều hướng', 'Navigation')}>
              {NAV[role].map((n) => <Link key={n.to} to={n.to} aria-current={isActive(n, pathname) ? 'page' : undefined} className={link(n)}>{tr(n.vi, n.en)}</Link>)}
            </nav>
            <div ref={menuRef} className="flex items-center gap-1.5 sm:gap-gutter-sm shrink-0 relative">
              {role !== 'ADMIN' && (
                <button aria-label={tr(`Thông báo (${unread} chưa đọc)`, `Notifications (${unread} unread)`)} onClick={() => nav(role === 'STUDENT' ? '/student/notifications' : '/recruiter/notifications')}
                  className="relative inline-flex items-center justify-center w-9 h-9 sm:w-10 sm:h-10 rounded bg-surface border border-border-hairline hover:bg-surface-subtle">
                  <Icon name="notifications" />
                  {unread > 0 && <span className="absolute -top-1 -right-1 inline-flex items-center justify-center min-w-[20px] h-5 px-1.5 rounded-full bg-error text-on-primary text-label-sm font-label">{unread}</span>}
                </button>
              )}
              <button onClick={() => setMenu(!menu)} className="inline-flex items-center gap-1 sm:gap-gutter-sm h-9 sm:h-10 pl-1 pr-2 sm:pl-1.5 sm:pr-3 rounded-full bg-surface border border-border-hairline hover:bg-surface-subtle max-w-[260px]">
                {role === 'STUDENT'
                  ? <img src="/avatar-student.jpg" alt={user?.displayName ?? 'Avatar'} className="w-7 h-7 rounded-full object-cover object-top shrink-0" />
                  : <span className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-primary-tint text-on-primary-tint font-label text-label-sm shrink-0">{(user?.displayName ?? '?')[0]}</span>}
                <span className={`hidden sm:inline font-label text-label-md text-on-surface-body tabular-nums truncate ${role === 'ADMIN' ? 'max-w-[115px]' : 'max-w-[180px]'}`}>{role === 'STUDENT' ? ((user as any)?.studentCode ?? (user as any)?.username ?? user?.displayName) : user?.displayName}</span>
                <span className="hidden 2xl:inline-flex px-2 py-0.5 rounded-full bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm shrink-0">{tr(ROLE_LABEL[role].vi, ROLE_LABEL[role].en)}</span>
                <Icon name="expand_more" className="text-[18px] text-on-surface-muted shrink-0" />
              </button>
              {menu && (
                <div className="absolute right-0 top-12 w-56 bg-surface border border-border-warm rounded-md shadow-card p-gutter-xs z-40 flex flex-col gap-0.5">
                  {role === 'STUDENT' && <>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/student/profile') }}><Icon name="person" className="text-[18px] text-on-surface-muted" />{tr('Hồ sơ cá nhân', 'Personal Profile')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/student/cvs') }}><Icon name="description" className="text-[18px] text-on-surface-muted" />{tr('Quản lý CV', 'Manage CV')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/student/documents') }}><Icon name="menu_book" className="text-[18px] text-on-surface-muted" />{tr('Tài liệu OJT', 'OJT Documents')}</button>
                  </>}
                  {role === 'RECRUITER' && (
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/recruiter/organization') }}><Icon name="business" className="text-[18px] text-on-surface-muted" />{tr('Hồ sơ doanh nghiệp', 'Company Profile')}</button>
                  )}
                  {role === 'ADMIN' && <>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/quotas') }}><Icon name="analytics" className="text-[18px] text-on-surface-muted" />{tr('Thống kê chỉ tiêu', 'Quota Stats')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/ai-screening') }}><Icon name="auto_awesome" className="text-[18px] text-on-surface-muted" />{tr('AI duyệt hồ sơ', 'AI Screening')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/wishes') }}><Icon name="rule" className="text-[18px] text-on-surface-muted" />{tr('Quy tắc nguyện vọng', 'Wish Rules')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/interviews') }}><Icon name="video_call" className="text-[18px] text-on-surface-muted" />{tr('Lịch họp & FAP', 'Meetings & FAP')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/catalogs') }}><Icon name="category" className="text-[18px] text-on-surface-muted" />{tr('Danh mục ngành & KN', 'Catalogs')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/system-config') }}><Icon name="tune" className="text-[18px] text-on-surface-muted" />{tr('Cấu hình hệ thống', 'System Config')}</button>
                    <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/admin/skill-gap') }}><Icon name="query_stats" className="text-[18px] text-on-surface-muted" />{tr('Thiếu hụt kỹ năng', 'Skill Gap')}</button>
                  </>}
                  <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center justify-between gap-2" onClick={() => { setMenu(false); setLangModal(true) }}>
                    <span className="flex items-center gap-2">
                      <Icon name="settings" className="text-[18px] text-on-surface-muted" />
                      {tr('Cấu hình ngôn ngữ', 'Language Settings')}
                    </span>
                    <span className="px-1.5 py-0.5 rounded bg-surface-subtle border border-border-hairline font-label text-label-sm text-on-surface-secondary">
                      {lang.toUpperCase()}
                    </span>
                  </button>
                  {user?.loginMethod === 'password' && <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); nav('/change-password') }}><Icon name="lock" className="text-[18px] text-on-surface-muted" />{tr('Đổi mật khẩu', 'Change password')}</button>}
                  <div className="my-1 border-t border-border-hairline" />
                  <button className="w-full text-left px-gutter-md py-2 rounded hover:bg-surface-subtle text-body-md flex items-center gap-2" onClick={() => { setMenu(false); logout().then(() => nav('/login')) }}><Icon name="logout" className="text-[18px] text-on-surface-muted" />{tr('Đăng xuất', 'Sign out')}</button>
                </div>
              )}
              <button aria-label={tr('Mở menu', 'Open menu')} className="xl:hidden inline-flex items-center justify-center w-9 h-9 sm:w-10 sm:h-10 rounded bg-surface border border-border-hairline" onClick={() => setOpen(!open)}><Icon name="menu" className="text-[22px]" /></button>
            </div>
          </div>
          {open && (
            <nav className="xl:hidden absolute left-0 right-0 top-20 z-40 shadow-card bg-surface border-b border-border-hairline p-gutter-md flex flex-col gap-gutter-xs">
              {NAV[role].map((n) => <Link key={n.to} to={n.to} aria-current={isActive(n, pathname) ? 'page' : undefined} className={link(n)} onClick={() => setOpen(false)}>{tr(n.vi, n.en)}</Link>)}
            </nav>
          )}
        </header>
        {fullBleed ? <Outlet /> : <main className={`flex-1 w-full ${maxW} mx-auto px-page-margin py-gutter-xl flex flex-col gap-gutter-lg`}><Outlet /></main>}
      </div>
      {!fullBleed && <AppFooter bordered />}

      <Modal
        open={langModal}
        title={tr('Cấu hình ngôn ngữ', 'Language Settings')}
        onClose={() => setLangModal(false)}
        footer={<Button variant="secondary" size="sm" onClick={() => setLangModal(false)}>{tr('Đóng', 'Close')}</Button>}
      >
        <p className="text-body-md text-on-surface-muted mb-gutter-md">
          {tr('Chọn ngôn ngữ hiển thị cho giao diện SmartOJT:', 'Choose the display language for SmartOJT:')}
        </p>
        <div className="grid grid-cols-2 gap-gutter-sm">
          {([
            { code: 'vi', label: 'Tiếng Việt', sub: 'Vietnamese (VI)' },
            { code: 'en', label: 'English', sub: 'English (EN)' },
          ] as const).map((opt) => {
            const active = lang === opt.code
            return (
              <button
                key={opt.code}
                type="button"
                onClick={() => setLang(opt.code)}
                aria-pressed={active}
                className={`p-gutter-md rounded-lg border text-left transition-colors flex items-center justify-between gap-2 ${
                  active
                    ? 'bg-primary-tint border-primary text-on-primary-tint'
                    : 'bg-surface border-border-steel text-on-surface-body hover:bg-surface-subtle'
                }`}
              >
                <div>
                  <div className="font-label text-label-lg">{opt.label}</div>
                  <div className="text-label-sm text-on-surface-muted font-normal normal-case">{opt.sub}</div>
                </div>
                {active && <Icon name="check_circle" className="text-primary shrink-0" />}
              </button>
            )
          })}
        </div>
      </Modal>
    </div>
  )
}
