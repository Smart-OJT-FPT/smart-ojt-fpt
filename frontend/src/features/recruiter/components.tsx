import { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { Icon } from '../../components/ui'

const cx = (...a: (string | false | undefined)[]) => a.filter(Boolean).join(' ')

/** Liên kết quay lại kiểu breadcrumb (SCR-17/18/19). */
export const BackLink = ({ to, label }: { to: string; label: string }) => (
  <Link to={to} className="inline-flex items-center gap-1 font-label text-label-md text-on-surface-secondary hover:text-on-surface w-fit">
    <Icon name="arrow_back" className="!text-[18px]" />{label}
  </Link>
)

/** Tiêu đề trang dạng Stitch: h1 + phụ đề ≤ 1 câu + khu vực hành động bên phải. */
export const Heading = ({ title, subtitle, badge, action, back }: { title: ReactNode; subtitle?: string; badge?: ReactNode; action?: ReactNode; back?: ReactNode }) => (
  <div className="flex flex-col gap-gutter-sm">
    {back}
    <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md">
      <div>
        <div className="flex items-center gap-gutter-sm flex-wrap">
          <h1 className="font-headline text-headline-lg text-on-surface">{title}</h1>{badge}
        </div>
        {subtitle && <p className="font-body text-body-md text-on-surface-muted mt-gutter-xs">{subtitle}</p>}
      </div>
      {action && <div className="self-start sm:self-auto">{action}</div>}
    </div>
  </div>
)

/** Thẻ nội dung có viền ấm + bóng nhẹ (form, panel). */
export const Panel = ({ children, className, soft }: { children: ReactNode; className?: string; soft?: boolean }) => (
  <section className={cx('bg-surface border border-border-warm rounded-xl p-gutter-xl flex flex-col gap-gutter-lg', soft ? 'shadow-[0_1px_2px_rgba(16,24,40,0.04)]' : 'shadow-card', className)}>{children}</section>
)

/** Thẻ phụ ở cột phải (aside). */
export const SideCard = ({ children, className }: { children: ReactNode; className?: string }) => (
  <section className={cx('bg-surface border border-border-warm rounded-xl p-gutter-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-md', className)}>{children}</section>
)

/** Tiêu đề mục đánh số trong form: "1. Thông tin vị trí". */
export const FormSection = ({ title, children, first }: { title: string; children: ReactNode; first?: boolean }) => (
  <div className={cx('flex flex-col gap-gutter-md', !first && 'pt-gutter-lg border-t border-border-hairline')}>
    <h2 className="font-headline text-headline-sm text-on-surface">{title}</h2>
    {children}
  </div>
)

/** Bộ lọc trạng thái dạng pill (SCR-16). */
export function FilterPills<T extends string>({ value, onChange, items, label }: { value: T; onChange: (v: T) => void; items: { id: T; label: string }[]; label: string }) {
  return (
    <div role="tablist" aria-label={label} className="flex flex-wrap items-center gap-gutter-sm">
      {items.map((it) => (
        <button key={it.id} type="button" role="tab" aria-selected={value === it.id} onClick={() => onChange(it.id)}
          className={cx('px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors duration-state-change focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary',
            value === it.id ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle')}>
          {it.label}
        </button>
      ))}
    </div>
  )
}

/** Tab nhỏ gọn co theo nội dung (SCR-15). */
export function InlineTabs<T extends string>({ value, onChange, items, label }: { value: T; onChange: (v: T) => void; items: { id: T; label: string }[]; label: string }) {
  return (
    <div role="tablist" aria-label={label} className="inline-flex items-center gap-1 p-1 rounded-lg bg-surface-subtle border border-border-hairline self-start">
      {items.map((it) => (
        <button key={it.id} type="button" role="tab" aria-selected={value === it.id} onClick={() => onChange(it.id)}
          className={cx('px-gutter-md py-2 rounded font-label text-label-md whitespace-nowrap transition-colors duration-state-change focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary',
            value === it.id ? 'bg-surface shadow-[0_1px_2px_rgba(16,24,40,0.06)] text-on-surface' : 'text-on-surface-secondary hover:text-on-surface')}>
          {it.label}
        </button>
      ))}
    </div>
  )
}

/** Ô tiêu đề + dòng phụ trong bảng (tên vị trí / MSSV). */
export const TwoLine = ({ title, sub, to, mono }: { title: ReactNode; sub?: ReactNode; to?: string; mono?: boolean }) => (
  <div>
    {to ? <Link to={to} className="font-label text-label-md text-on-surface hover:text-primary hover:underline">{title}</Link> : <p className="font-label text-label-md text-on-surface">{title}</p>}
    {sub && <p className={cx('text-label-sm text-on-surface-muted mt-0.5', mono && 'font-mono')}>{sub}</p>}
  </div>
)

/** Điểm AI dạng "84 / 100". */
export const ScorePill = ({ score }: { score: number }) => {
  const s = Math.round(score)
  const tone = s >= 80 ? 'bg-success-bg border-success-border text-success' : s >= 60 ? 'bg-info-bg border-info-border text-info' : 'bg-warning-bg border-warning-border text-warning'
  return <span className={cx('inline-flex items-center px-2.5 py-0.5 rounded-full border font-label text-label-sm tabular-nums whitespace-nowrap', tone)}>{s} / 100</span>
}

/** Banner thông tin nhỏ có icon (BR-08 advisory). */
export const Advisory = ({ children }: { children: ReactNode }) => (
  <div className="flex items-start gap-gutter-sm rounded border border-info-border bg-info-bg px-gutter-md py-gutter-sm text-info">
    <Icon name="info" className="!text-[18px] mt-0.5" /><p className="font-body text-body-md">{children}</p>
  </div>
)
