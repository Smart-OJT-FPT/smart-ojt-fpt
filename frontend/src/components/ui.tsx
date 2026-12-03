import { ButtonHTMLAttributes, forwardRef, InputHTMLAttributes, ReactNode, SelectHTMLAttributes, TextareaHTMLAttributes, useEffect, useState } from 'react'
import { toast, ToastMsg } from '../lib/toast'
import { toneOf, Tone, vi } from '../lib/format'
import { useI18n } from '../lib/i18n'

export const Icon = ({ name, className = '' }: { name: string; className?: string }) => {
  if (name === 'ai_mic') {
    return (
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.9"
        strokeLinecap="round"
        strokeLinejoin="round"
        className={`inline-block w-[1em] h-[1em] shrink-0 text-[20px] ${className}`}
        aria-hidden="true"
      >
        {/* Mic capsule (broken at top-right for AI sparkle) */}
        <path d="M13 4.3A3.5 3.5 0 0 0 7.5 7.2v4.8a3.5 3.5 0 0 0 7 0v-1" />
        {/* U-cradle, stem & base */}
        <path d="M4.5 11.5a6.5 6.5 0 0 0 13 0" />
        <path d="M11 18v3" />
        <path d="M7.5 21h7" />
        {/* 4-point AI sparkle star */}
        <path d="M18 2.5c.3 2.5 1 3.2 3.5 3.5-2.5.3-3.2 1-3.5 3.5-.3-2.5-1-3.2-3.5-3.5 2.5-.3 3.2-1 3.5-3.5Z" />
      </svg>
    )
  }
  return <span className={`material-symbols-outlined text-[20px] ${className}`} aria-hidden="true">{name}</span>
}

const cx = (...a: (string | false | undefined)[]) => a.filter(Boolean).join(' ')

/* ---------- Button ---------- */
type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'secondary' | 'ghost' | 'danger' | 'blue'; size?: 'md' | 'sm'; loading?: boolean; icon?: string; full?: boolean }
export function Button({ variant = 'primary', size = 'md', loading, icon, full, className, children, disabled, ...p }: BtnProps) {
  const v = {
    primary: 'bg-fpt-orange text-on-primary shadow-cta hover:bg-fpt-orange-soft focus-visible:ring-fpt-orange',
    blue: 'bg-fpt-blue text-on-primary shadow-cta hover:opacity-90 focus-visible:ring-fpt-blue',
    secondary: 'bg-surface border border-border-steel text-on-surface-body hover:bg-surface-subtle focus-visible:ring-primary',
    ghost: 'text-on-surface-secondary hover:bg-surface-subtle focus-visible:ring-primary',
    danger: 'bg-surface border border-error-border text-error hover:bg-error-bg focus-visible:ring-error',
  }[variant]
  const s = size === 'md' ? 'h-11 px-gutter-lg text-label-lg' : 'h-9 px-gutter-md text-label-md'
  return (
    <button {...p} disabled={disabled || loading}
      className={cx('inline-flex items-center justify-center gap-gutter-sm rounded font-label whitespace-nowrap shrink-0 active:translate-y-[1px] transition-colors duration-state-change ease-state-change focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none', v, s, full && 'w-full', className)}>
      {loading ? <Icon name="progress_activity" className="animate-spin" /> : icon ? <Icon name={icon} /> : null}
      {children}
    </button>
  )
}

/* ---------- Card ---------- */
export const Card = ({ children, className, onClick }: { children: ReactNode; className?: string; onClick?: () => void }) => (
  <div onClick={onClick} className={cx('bg-surface border border-border-warm rounded-lg p-gutter-lg shadow-card', onClick && 'cursor-pointer hover:border-primary-border transition-colors', className)}>{children}</div>
)

/* ---------- Form fields ---------- */
const inputCls = 'w-full rounded bg-surface border border-border-steel px-gutter-md font-body text-body-md text-on-surface placeholder:text-on-surface-muted focus:border-primary focus:ring-2 focus:ring-primary-peach focus:outline-none transition-colors duration-state-change ease-state-change disabled:bg-surface-subtle'
export function Field({ label, required, error, children, hint }: { label: string; required?: boolean; error?: string; children: ReactNode; hint?: string }) {
  return (
    <label className="flex flex-col gap-gutter-xs">
      <span className="font-label text-label-md text-on-surface-body">{label} {required && <span className="text-error">*</span>}</span>
      {children}
      {hint && !error && <span className="text-label-sm font-normal normal-case text-on-surface-muted">{hint}</span>}
      {error && <span role="alert" className="text-body-md text-error">{error}</span>}
    </label>
  )
}
export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(({ className, ...p }, ref) => <input ref={ref} {...p} className={cx(inputCls, 'h-11', className)} />)
export const Textarea = forwardRef<HTMLTextAreaElement, TextareaHTMLAttributes<HTMLTextAreaElement>>(({ className, ...p }, ref) => <textarea ref={ref} {...p} className={cx(inputCls, 'py-2.5 min-h-[96px]', className)} />)
export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(({ className, children, ...p }, ref) => (
  <div className="relative w-full">
    <select ref={ref} {...p} className={cx(inputCls, 'h-11 appearance-none pr-10', className)}>{children}</select>
    <Icon name="expand_more" className="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-[20px] text-on-surface-muted" />
  </div>
))

/* ---------- Badges ---------- */
const TONE: Record<Tone, string> = {
  success: 'bg-success-bg text-success border-success-border', warning: 'bg-warning-bg text-warning border-warning-border',
  error: 'bg-error-bg text-error border-error-border', info: 'bg-info-bg text-info border-info-border', neutral: 'bg-surface-subtle text-on-surface-secondary border-border-hairline',
}
export const Pill = ({ children, tone = 'neutral' }: { children: ReactNode; tone?: Tone }) => (
  <span className={cx('inline-flex items-center px-2.5 py-0.5 rounded-full border font-label text-label-sm whitespace-nowrap', TONE[tone])}>{children}</span>
)
export const StatusBadge = ({ status }: { status?: string | null }) => {
  const { lang } = useI18n()
  return status ? <Pill tone={toneOf(status)}>{vi(status, lang)}</Pill> : null
}
export const Chip = ({ children }: { children: ReactNode }) => (
  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full bg-primary-tint border border-primary-border text-on-primary-tint text-label-sm font-label">{children}</span>
)

/* ---------- Tabs (segmented) ---------- */
export function Tabs<T extends string>({ value, onChange, items }: { value: T; onChange: (v: T) => void; items: { id: T; label: string }[] }) {
  return (
    <div role="tablist" className="grid p-gutter-xs rounded bg-surface-subtle border border-border-hairline gap-gutter-xs" style={{ gridTemplateColumns: `repeat(${items.length}, 1fr)` }}>
      {items.map((t) => (
        <button key={t.id} type="button" role="tab" aria-selected={value === t.id} onClick={() => onChange(t.id)}
          className={cx('h-9 rounded-sm font-label text-label-lg transition-colors duration-state-change focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary', value === t.id ? 'bg-surface text-on-surface shadow-sm' : 'text-on-surface-muted hover:text-on-surface')}>
          {t.label}
        </button>
      ))}
    </div>
  )
}

/* ---------- Modal ---------- */
export function Modal({ open, title, onClose, children, footer, maxWidth = 480, titleClassName }: { open: boolean; title: string; onClose: () => void; children: ReactNode; footer?: ReactNode; maxWidth?: number; titleClassName?: string }) {
  const { tr } = useI18n()
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-gutter-md bg-on-surface/40" onClick={onClose}>
      <div role="dialog" aria-modal="true" style={{ maxWidth }} className="w-full max-h-[90vh] bg-surface rounded-xl border border-border-warm shadow-card p-gutter-lg flex flex-col gap-gutter-md" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between gap-2 shrink-0">
          <h3 className={cx('font-headline text-headline-sm text-on-surface-body', titleClassName)}>{title}</h3>
          <button type="button" aria-label={tr('Đóng', 'Close')} onClick={onClose} className="w-8 h-8 inline-flex items-center justify-center rounded text-on-surface-muted hover:bg-surface-subtle"><Icon name="close" className="text-[20px]" /></button>
        </div>
        <div className="text-body-md text-on-surface-body overflow-y-auto min-h-0">{children}</div>
        {footer && <div className="flex justify-end gap-gutter-sm shrink-0">{footer}</div>}
      </div>
    </div>
  )
}

/* ---------- States ---------- */
export const Skeleton = ({ rows = 3 }: { rows?: number }) => (
  <div className="flex flex-col gap-gutter-md" aria-busy="true">
    {Array.from({ length: rows }).map((_, i) => <div key={i} className="h-20 rounded-lg bg-surface-subtle animate-pulse" />)}
  </div>
)
export const Empty = ({ text, icon = 'inbox' }: { text?: string; icon?: string }) => {
  const { tr } = useI18n()
  return <div className="flex flex-col items-center gap-gutter-sm py-section text-on-surface-muted"><Icon name={icon} className="text-[36px]" /><p>{text ?? tr('Chưa có dữ liệu', 'No data')}</p></div>
}
export const ErrorBox = ({ text, onRetry }: { text?: string; onRetry?: () => void }) => {
  const { tr } = useI18n()
  return <div className="flex items-center justify-between gap-gutter-md bg-error-bg border border-error-border text-error rounded p-gutter-md"><span>{text ?? tr('Không tải được dữ liệu', 'Failed to load data')}</span>{onRetry && <Button variant="secondary" size="sm" onClick={onRetry}>{tr('Thử lại', 'Retry')}</Button>}</div>
}
export const Banner = ({ tone = 'warning', children }: { tone?: Tone; children: ReactNode }) => (
  <div className={cx('rounded border p-gutter-md text-body-md', TONE[tone])}>{children}</div>
)
export const PageHeader = ({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) => (
  <div className="flex items-end justify-between gap-gutter-md flex-wrap">
    <div><h1 className="font-headline text-headline-lg text-on-surface">{title}</h1>{subtitle && <p className="text-body-md text-on-surface-muted mt-gutter-xs">{subtitle}</p>}</div>
    {action}
  </div>
)
export function Pagination({ page, totalPages, onChange }: { page: number; totalPages: number; onChange: (p: number) => void }) {
  const { tr } = useI18n()
  if (totalPages <= 1) return null
  return (
    <div className="flex items-center justify-center gap-gutter-md pt-gutter-md">
      <Button variant="secondary" size="sm" disabled={page <= 1} onClick={() => onChange(page - 1)}>{tr('Trước', 'Prev')}</Button>
      <span className="text-body-md text-on-surface-muted tabular">{page} / {totalPages}</span>
      <Button variant="secondary" size="sm" disabled={page >= totalPages} onClick={() => onChange(page + 1)}>{tr('Sau', 'Next')}</Button>
    </div>
  )
}
export const Table = ({ head, children }: { head: ReactNode[]; children: ReactNode }) => (
  <div className="overflow-x-auto bg-surface border border-border-hairline rounded-md">
    <table className="w-full text-body-md">
      <thead className="bg-surface-subtle"><tr>{head.map((h, i) => <th key={i} className="text-left px-gutter-md py-3 font-label text-label-sm uppercase tracking-[0.04em] text-on-surface-muted whitespace-nowrap">{h}</th>)}</tr></thead>
      <tbody className="divide-y divide-border-hairline">{children}</tbody>
    </table>
  </div>
)
export const Td = ({ children, className }: { children?: ReactNode; className?: string }) => <td className={cx('px-gutter-md py-3 align-middle', className)}>{children}</td>

/* ---------- Toaster ---------- */
export function Toaster() {
  const [list, setList] = useState<ToastMsg[]>([])
  useEffect(() => toast.on((t) => { setList((l) => [...l, t]); setTimeout(() => setList((l) => l.filter((x) => x.id !== t.id)), 4500) }), [])
  return (
    <div className="fixed top-24 right-gutter-md z-[60] flex flex-col gap-gutter-sm w-[340px] max-w-[calc(100vw-32px)]" aria-live="polite">
      {list.map((t) => <div key={t.id} className={cx('rounded border p-gutter-md shadow-card bg-surface', TONE[t.kind])}>{t.text}</div>)}
    </div>
  )
}

/* ---------- CountdownTimer (offer TTL) ---------- */
export function CountdownTimer({ expiresAt, onExpire, large }: { expiresAt: string; onExpire?: () => void; large?: boolean }) {
  const { tr } = useI18n()
  const calc = () => Math.max(0, Math.floor((new Date(expiresAt).getTime() - Date.now()) / 1000))
  const [s, setS] = useState(calc)
  useEffect(() => {
    const id = setInterval(() => { const v = calc(); setS(v); if (v === 0) { clearInterval(id); onExpire?.() } }, 1000)
    return () => clearInterval(id)
  }, [expiresAt])
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60
  const p = (n: number) => String(n).padStart(2, '0')
  const urgent = s < 86400
  const dayUnit = tr('ngày', 'd')
  if (s === 0) return <Pill tone="error">{tr('Hết hạn', 'Expired')}</Pill>
  if (large) return <span className="font-display text-display-lg text-warning tabular-nums whitespace-nowrap">{d > 0 && `${d} ${dayUnit} `}{p(h)}:{p(m)}:{p(sec)}</span>
  return <span className={cx('font-label text-headline-sm tabular', urgent ? 'text-warning' : 'text-on-surface')}>{d > 0 && `${d} ${dayUnit} `}{p(h)}:{p(m)}:{p(sec)}</span>
}

/* ---------- PdfViewer (iframe + highlight trích dẫn) ---------- */
export function PdfViewer({ url, highlights = [] }: { url?: string; highlights?: { quote: string; page?: number }[] }) {
  const { tr } = useI18n()
  if (!url) return <Empty text={tr('Chưa có bản xem CV', 'No CV preview available')} icon="description" />
  return (
    <div className="flex flex-col gap-gutter-md">
      <iframe title="CV" src={url} className="w-full h-[min(62vh,520px)] rounded border border-border-hairline bg-surface-subtle" />
      {highlights.length > 0 && (
        <div className="flex flex-col gap-gutter-sm">
          {highlights.map((h, i) => (
            <p key={i} className="bg-primary-peach rounded px-gutter-md py-2 text-body-md text-on-surface-body">“{h.quote}” {h.page && <span className="text-on-surface-muted">· {tr('trang', 'page')} {h.page}</span>}</p>
          ))}
        </div>
      )}
    </div>
  )
}
