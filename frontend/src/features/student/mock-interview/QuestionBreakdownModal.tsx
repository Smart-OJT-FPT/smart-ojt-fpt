import { useEffect, useMemo, useState } from 'react'
import { Button, Icon } from '../../../components/ui'
import { useI18n } from '../../../lib/i18n'
import { MockTurnBreakdown } from './api'

export type QuestionFilter = 'all' | 'weak' | 'good'

export function getScoreTone(score: number) {
  if (score >= 7) {
    return {
      badge: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      bar: 'bg-emerald-500',
      text: 'text-emerald-700',
    }
  }
  if (score >= 5) {
    return {
      badge: 'bg-amber-50 text-amber-700 border-amber-200',
      bar: 'bg-amber-500',
      text: 'text-amber-700',
    }
  }
  return {
    badge: 'bg-rose-50 text-rose-700 border-rose-200',
    bar: 'bg-rose-500',
    text: 'text-rose-700',
  }
}

export function QuestionBreakdownModal({
  open,
  onClose,
  turnBreakdowns,
  initialTurnOrder,
  initialFilter = 'all',
}: {
  open: boolean
  onClose: () => void
  turnBreakdowns: MockTurnBreakdown[]
  initialTurnOrder?: number | null
  initialFilter?: QuestionFilter
}) {
  const { tr } = useI18n()
  const [filter, setFilter] = useState<QuestionFilter>(initialFilter)
  const [selectedTurnOrder, setSelectedTurnOrder] = useState<number | null>(
    initialTurnOrder ?? turnBreakdowns[0]?.turnOrder ?? null,
  )
  const [copiedTurn, setCopiedTurn] = useState<number | null>(null)

  useEffect(() => {
    if (!open) return
    setFilter(initialFilter)
    if (initialTurnOrder != null) {
      setSelectedTurnOrder(initialTurnOrder)
    } else if (initialFilter === 'weak') {
      const firstWeak = turnBreakdowns.find((t) => t.score < 5)
      setSelectedTurnOrder(firstWeak?.turnOrder ?? turnBreakdowns[0]?.turnOrder ?? null)
    } else {
      setSelectedTurnOrder(turnBreakdowns[0]?.turnOrder ?? null)
    }
  }, [open, initialTurnOrder, initialFilter, turnBreakdowns])

  useEffect(() => {
    if (!open) return
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [open, onClose])

  const counts = useMemo(() => {
    const weak = turnBreakdowns.filter((t) => t.score < 5).length
    const good = turnBreakdowns.filter((t) => t.score >= 5).length
    return { all: turnBreakdowns.length, weak, good }
  }, [turnBreakdowns])

  const filteredTurns = useMemo(() => {
    if (filter === 'weak') return turnBreakdowns.filter((t) => t.score < 5)
    if (filter === 'good') return turnBreakdowns.filter((t) => t.score >= 5)
    return turnBreakdowns
  }, [turnBreakdowns, filter])

  const activeTurn = useMemo(() => {
    if (filteredTurns.length === 0) return null
    return filteredTurns.find((t) => t.turnOrder === selectedTurnOrder) ?? filteredTurns[0]
  }, [filteredTurns, selectedTurnOrder])

  const activeIndex = activeTurn
    ? filteredTurns.findIndex((t) => t.turnOrder === activeTurn.turnOrder)
    : -1

  if (!open) return null

  const handleCopySuggested = async (turnOrder: number, text: string) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopiedTurn(turnOrder)
      window.setTimeout(() => {
        setCopiedTurn((prev) => (prev === turnOrder ? null : prev))
      }, 1800)
    } catch {
      // Clipboard API may be unavailable in restricted contexts
    }
  }

  return (
    <div
      className="fixed inset-0 z-[60] flex items-center justify-center p-3 sm:p-6 bg-on-surface/50 backdrop-blur-[1px]"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={tr('Phân tích chi tiết từng câu hỏi', 'Detailed Question Breakdown')}
        className="w-full max-w-4xl max-h-[88vh] bg-surface rounded-2xl border border-border-warm shadow-card flex flex-col overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="px-5 py-3.5 border-b border-border-warm flex flex-wrap items-center justify-between gap-3 shrink-0 bg-surface">
          <div className="flex items-center gap-2.5 min-w-0">
            <span className="w-8 h-8 rounded-lg bg-primary-tint text-primary inline-flex items-center justify-center shrink-0">
              <Icon name="forum" className="text-[18px]" />
            </span>
            <div className="min-w-0">
              <h3 className="font-headline text-headline-sm text-on-surface truncate">
                {tr('Phân tích chi tiết từng câu hỏi', 'Detailed Question Breakdown')}
              </h3>
              <p className="text-[12px] text-on-surface-muted">
                {tr(
                  `${counts.all} câu hỏi • ${counts.weak} câu cần cải thiện (< 5.0)`,
                  `${counts.all} questions • ${counts.weak} need improvement (< 5.0)`,
                )}
              </p>
            </div>
          </div>

          <button
            type="button"
            aria-label={tr('Đóng', 'Close')}
            onClick={onClose}
            className="w-8 h-8 rounded-lg border border-border-hairline text-on-surface-muted hover:bg-surface-subtle inline-flex items-center justify-center shrink-0"
          >
            <Icon name="close" className="text-[18px]" />
          </button>
        </div>

        {/* Filter Bar */}
        <div className="px-5 py-2.5 border-b border-border-hairline bg-surface-canvas flex flex-wrap items-center gap-2 shrink-0">
          {(
            [
              { id: 'all', label: tr(`Tất cả (${counts.all})`, `All (${counts.all})`) },
              { id: 'weak', label: tr(`Cần cải thiện (${counts.weak})`, `Needs work (${counts.weak})`) },
              { id: 'good', label: tr(`Đạt trở lên (${counts.good})`, `Passing (${counts.good})`) },
            ] as const
          ).map((item) => {
            const active = filter === item.id
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  setFilter(item.id)
                  const nextList =
                    item.id === 'weak'
                      ? turnBreakdowns.filter((t) => t.score < 5)
                      : item.id === 'good'
                        ? turnBreakdowns.filter((t) => t.score >= 5)
                        : turnBreakdowns
                  if (nextList.length > 0 && !nextList.some((t) => t.turnOrder === selectedTurnOrder)) {
                    setSelectedTurnOrder(nextList[0].turnOrder)
                  }
                }}
                className={`px-3 py-1 rounded-full text-[12px] font-label border transition-colors ${
                  active
                    ? 'bg-primary text-white border-primary'
                    : 'bg-surface text-on-surface-secondary border-border-hairline hover:bg-surface-subtle'
                }`}
              >
                {item.label}
              </button>
            )
          })}
        </div>

        {/* Body: 2-column split on desktop, pill-nav + detail on mobile */}
        {filteredTurns.length === 0 || !activeTurn ? (
          <div className="p-8 text-center text-body-sm text-on-surface-muted">
            {tr('Không có câu hỏi nào thuộc nhóm lọc này.', 'No questions match this filter.')}
          </div>
        ) : (
          <div className="flex-1 min-h-0 flex flex-col md:flex-row overflow-hidden">
            {/* Mobile quick question pills */}
            <div className="md:hidden px-4 py-2.5 border-b border-border-hairline flex items-center gap-1.5 overflow-x-auto shrink-0 bg-surface">
              {filteredTurns.map((tb) => {
                const isSelected = tb.turnOrder === activeTurn.turnOrder
                const tone = getScoreTone(tb.score)
                return (
                  <button
                    key={tb.turnOrder}
                    type="button"
                    onClick={() => setSelectedTurnOrder(tb.turnOrder)}
                    className={`px-2.5 py-1 rounded-lg border text-[12px] font-label shrink-0 inline-flex items-center gap-1.5 ${
                      isSelected
                        ? 'border-primary bg-primary-tint text-primary'
                        : 'border-border-hairline bg-surface-canvas text-on-surface-secondary'
                    }`}
                  >
                    <span>{tr('Câu', 'Q')} {tb.turnOrder}</span>
                    <span className={`px-1.5 py-0.2 rounded text-[11px] tabular-nums ${tone.badge}`}>
                      {tb.score.toFixed(1)}
                    </span>
                  </button>
                )
              })}
            </div>

            {/* Desktop left sidebar */}
            <aside className="hidden md:flex md:w-72 border-r border-border-hairline bg-surface-canvas flex-col overflow-y-auto shrink-0 p-2.5 gap-1.5">
              {filteredTurns.map((tb) => {
                const isSelected = tb.turnOrder === activeTurn.turnOrder
                const tone = getScoreTone(tb.score)
                return (
                  <button
                    key={tb.turnOrder}
                    type="button"
                    onClick={() => setSelectedTurnOrder(tb.turnOrder)}
                    className={`w-full text-left p-2.5 rounded-xl border transition-colors flex flex-col gap-1.5 ${
                      isSelected
                        ? 'bg-surface border-primary shadow-sm'
                        : 'bg-transparent border-transparent hover:bg-surface hover:border-border-hairline'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className={`font-label text-[12px] ${isSelected ? 'text-primary' : 'text-on-surface'}`}>
                        {tr('Câu', 'Question')} {tb.turnOrder}
                      </span>
                      <span className={`px-2 py-0.5 rounded-full border text-[11px] font-label tabular-nums ${tone.badge}`}>
                        {tb.score.toFixed(1)}/10
                      </span>
                    </div>
                    <p className="text-[12px] text-on-surface-secondary line-clamp-2 leading-snug">
                      {tb.question}
                    </p>
                  </button>
                )
              })}
            </aside>

            {/* Right detail pane */}
            <section className="flex-1 overflow-y-auto p-4 sm:p-5 flex flex-col gap-4 bg-surface">
              {/* Turn header + Prev/Next */}
              <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-border-hairline">
                <div className="flex items-center gap-2">
                  <span className="font-headline text-base text-on-surface">
                    {tr('Câu', 'Question')} {activeTurn.turnOrder}
                  </span>
                  <span className={`px-2.5 py-0.5 rounded-full border text-[12px] font-label tabular-nums ${getScoreTone(activeTurn.score).badge}`}>
                    {activeTurn.score.toFixed(1)} / 10
                  </span>
                </div>

                <div className="flex items-center gap-1.5">
                  <Button
                    size="sm"
                    variant="secondary"
                    disabled={activeIndex <= 0}
                    onClick={() => setSelectedTurnOrder(filteredTurns[activeIndex - 1].turnOrder)}
                  >
                    {tr('← Trước', '← Prev')}
                  </Button>
                  <Button
                    size="sm"
                    variant="secondary"
                    disabled={activeIndex < 0 || activeIndex >= filteredTurns.length - 1}
                    onClick={() => setSelectedTurnOrder(filteredTurns[activeIndex + 1].turnOrder)}
                  >
                    {tr('Sau →', 'Next →')}
                  </Button>
                </div>
              </div>

              {/* AI Question */}
              <div className="rounded-xl bg-surface-canvas border border-border-hairline p-3.5">
                <span className="font-label text-[11px] uppercase tracking-wide text-on-surface-muted block mb-1">
                  {tr('Câu hỏi phỏng vấn', 'Interview Question')}
                </span>
                <p className="text-body-sm text-on-surface font-medium leading-relaxed">
                  {activeTurn.question}
                </p>
              </div>

              {/* Student Answer */}
              <div className="rounded-xl bg-surface border border-border-hairline p-3.5">
                <span className="font-label text-[11px] uppercase tracking-wide text-on-surface-muted block mb-1">
                  {tr('Bạn đã trả lời', 'Your Answer')}
                </span>
                <p className="text-body-sm text-on-surface-secondary leading-relaxed">
                  {activeTurn.studentAnswer || tr('(Chưa ghi nhận)', '(No transcript recorded)')}
                </p>
              </div>

              {/* AI Feedback */}
              <div className="rounded-xl bg-primary-tint/40 border border-primary-border/60 p-3.5">
                <span className="font-label text-[11px] uppercase tracking-wide text-primary block mb-1">
                  {tr('Nhận xét của AI', 'AI Feedback')}
                </span>
                <p className="text-body-sm text-on-surface leading-relaxed">
                  {activeTurn.feedback}
                </p>
              </div>

              {/* Suggested Stronger Answer */}
              {activeTurn.suggestedAnswer && (
                <div className="rounded-xl bg-emerald-50/70 border border-emerald-200 p-3.5">
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className="font-label text-[11px] uppercase tracking-wide text-emerald-700">
                      {tr('Gợi ý trả lời rành mạch hơn', 'Suggested Stronger Answer')}
                    </span>
                    <button
                      type="button"
                      onClick={() => handleCopySuggested(activeTurn.turnOrder, activeTurn.suggestedAnswer)}
                      className="text-[11px] font-label text-emerald-700 hover:underline inline-flex items-center gap-1"
                    >
                      <Icon name={copiedTurn === activeTurn.turnOrder ? 'check' : 'content_copy'} className="text-[14px]" />
                      {copiedTurn === activeTurn.turnOrder
                        ? tr('Đã sao chép', 'Copied')
                        : tr('Sao chép', 'Copy')}
                    </button>
                  </div>
                  <p className="text-body-sm text-on-surface-secondary leading-relaxed">
                    {activeTurn.suggestedAnswer}
                  </p>
                </div>
              )}
            </section>
          </div>
        )}
      </div>
    </div>
  )
}
