import { useMemo, useState } from 'react'
import { Button, Chip, Icon } from '../../../components/ui'
import { useI18n } from '../../../lib/i18n'
import { MockEvaluationReport } from './api'
import { LearningRoadmapSection } from './LearningRoadmapSection'
import { getScoreTone, QuestionBreakdownModal, QuestionFilter } from './QuestionBreakdownModal'

function getReadinessLabel(score: number, tr: (vi: string, en: string) => string) {
  if (score >= 8) return tr('Sẵn sàng phỏng vấn', 'Interview Ready')
  if (score >= 6.5) return tr('Khá — Gần đạt chuẩn', 'Good — Almost Ready')
  if (score >= 5) return tr('Trung bình — Cần ôn thêm', 'Fair — Needs Prep')
  return tr('Cần cải thiện nhiều', 'Needs Major Improvement')
}

function getWpmHint(wpm: number, tr: (vi: string, en: string) => string) {
  if (wpm <= 0) return tr('Chưa có dữ liệu', 'No data')
  if (wpm < 110) return tr('Hơi chậm (chuẩn 120–150)', 'Slightly slow (120–150)')
  if (wpm > 165) return tr('Hơi nhanh (chuẩn 120–150)', 'Slightly fast (120–150)')
  return tr('Tốc độ ổn định', 'Optimal pace')
}

export function EvaluationReportView({
  report,
  postingTitle,
  onPracticeAgain,
  onClose,
}: {
  report: MockEvaluationReport
  postingTitle: string
  onPracticeAgain: () => void
  onClose: () => void
}) {
  const { tr } = useI18n()
  const [detailModalOpen, setDetailModalOpen] = useState(false)
  const [selectedTurnOrder, setSelectedTurnOrder] = useState<number | null>(null)
  const [modalFilter, setModalFilter] = useState<QuestionFilter>('all')

  const overallTone = getScoreTone(report.overallScore)

  const pillars = [
    {
      label: tr('Độ trôi chảy diễn đạt', 'Expressive Fluency'),
      score: report.subScores.fluency,
      weight: '25%',
    },
    {
      label: tr('Độ rành mạch & Cấu trúc', 'Clarity & Structure'),
      score: report.subScores.clarity,
      weight: '25%',
    },
    {
      label: tr('Kiến thức chuyên môn', 'Technical Knowledge'),
      score: report.subScores.technicalAccuracy,
      weight: '30%',
    },
    {
      label: tr('Mức độ khớp CV', 'CV Alignment'),
      score: report.subScores.cvConsistency,
      weight: '20%',
    },
  ]

  const turnStats = useMemo(() => {
    const weak = report.turnBreakdowns.filter((t) => t.score < 5).length
    const good = report.turnBreakdowns.filter((t) => t.score >= 7).length
    return {
      total: report.turnBreakdowns.length,
      weak,
      good,
    }
  }, [report.turnBreakdowns])

  const openDetails = (turnOrder?: number, filter: QuestionFilter = 'all') => {
    setModalFilter(filter)
    setSelectedTurnOrder(turnOrder ?? null)
    setDetailModalOpen(true)
  }

  return (
    <div className="flex flex-col gap-4 pb-2">
      {/* Header Summary Card */}
      <div className="rounded-xl border border-border-warm bg-surface p-4 sm:p-5 flex flex-wrap items-center justify-between gap-4">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2 mb-1.5">
            <Chip>{tr('Báo cáo đánh giá phỏng vấn', 'Interview Evaluation Report')}</Chip>
            <span className={`px-2.5 py-0.5 rounded-full border text-[11px] font-label ${overallTone.badge}`}>
              {getReadinessLabel(report.overallScore, tr)}
            </span>
          </div>
          <h3 className="font-headline text-headline-sm text-on-surface">{postingTitle}</h3>
          <p className="text-body-sm text-on-surface-secondary mt-1 leading-relaxed">{report.summaryFeedback}</p>
        </div>

        <div className={`px-5 py-3 rounded-xl border text-center shrink-0 ${overallTone.badge}`}>
          <span className="block text-[11px] font-label uppercase opacity-80">
            {tr('Điểm tổng hợp', 'Overall Score')}
          </span>
          <div className="mt-0.5">
            <span className="font-headline text-3xl tabular-nums">{report.overallScore.toFixed(1)}</span>
            <span className="text-label-sm opacity-75"> / 10</span>
          </div>
        </div>
      </div>

      {/* 4 Pillars + Acoustic Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7 rounded-xl border border-border-warm bg-surface p-4 sm:p-5 flex flex-col gap-3">
          <div className="flex items-center justify-between gap-2">
            <h4 className="font-label text-label-md text-on-surface">
              {tr('Chi tiết 4 trụ cột đánh giá', '4 Evaluation Pillars')}
            </h4>
            <span className="text-[11px] text-on-surface-muted">
              {tr('Đỏ < 5.0 • Vàng 5–6.9 • Xanh ≥ 7.0', 'Red < 5 • Amber 5–6.9 • Green ≥ 7')}
            </span>
          </div>
          {pillars.map((p) => {
            const tone = getScoreTone(p.score)
            return (
              <div key={p.label} className="flex flex-col gap-1">
                <div className="flex items-center justify-between text-body-sm">
                  <span className="text-on-surface">
                    {p.label} <span className="text-on-surface-muted text-[11px]">({p.weight})</span>
                  </span>
                  <span className={`font-headline tabular-nums ${tone.text}`}>{p.score.toFixed(1)}/10</span>
                </div>
                <div className="h-2 rounded-full bg-surface-subtle overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all ${tone.bar}`}
                    style={{ width: `${Math.min(100, p.score * 10)}%` }}
                  />
                </div>
              </div>
            )
          })}
        </div>

        <div className="lg:col-span-5 rounded-xl border border-border-warm bg-surface p-4 sm:p-5 flex flex-col justify-between gap-3">
          <h4 className="font-label text-label-md text-on-surface">
            {tr('Phân tích giọng nói', 'Speech Analysis')}
          </h4>
          <div className="grid grid-cols-2 gap-2.5">
            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Tốc độ nói TB', 'Avg Speed')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">
                {report.acousticSummary.avgWpm}{' '}
                <span className="text-[11px] font-normal">{tr('từ/phút', 'wpm')}</span>
              </p>
              <span className="text-[10px] text-on-surface-muted block mt-0.5">
                {getWpmHint(report.acousticSummary.avgWpm, tr)}
              </span>
            </div>

            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Độ mượt phát âm', 'Acoustic Fluency')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">
                {report.acousticSummary.avgAcousticFluency}/10
              </p>
              <span className="text-[10px] text-on-surface-muted block mt-0.5">
                {tr('Đo từ nhịp điệu âm thanh', 'Measured from audio')}
              </span>
            </div>

            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Ngắt quãng dài (>1.5s)', 'Long Pauses')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">
                {report.acousticSummary.totalLongPauses}
              </p>
              <span className="text-[10px] text-on-surface-muted block mt-0.5">
                {report.acousticSummary.totalLongPauses <= 2
                  ? tr('Kiểm soát tốt', 'Well controlled')
                  : tr('Cần giảm ngập ngừng', 'Reduce long gaps')}
              </span>
            </div>

            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Từ ngập ngừng', 'Filler Words')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">
                {report.acousticSummary.totalFillerWords}
              </p>
              <span className="text-[10px] text-on-surface-muted block mt-0.5">
                {report.acousticSummary.totalFillerWords <= 3
                  ? tr('Rất ít từ thừa', 'Minimal fillers')
                  : tr('Hạn chế "à, ờ, thì"', 'Watch filler words')}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Compact Question-by-Question Summary Card (opens Modal on click) */}
      <div className="rounded-xl border border-border-warm bg-surface p-4 sm:p-5 flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h4 className="font-label text-label-md text-on-surface">
              {tr('Phân tích từng câu hỏi', 'Question-by-Question Breakdown')}
            </h4>
            <p className="text-[12px] text-on-surface-muted mt-0.5">
              {tr(
                `${turnStats.total} câu hỏi • ${turnStats.good} câu tốt (≥ 7.0) • ${turnStats.weak} câu cần cải thiện (< 5.0)`,
                `${turnStats.total} questions • ${turnStats.good} strong (≥ 7.0) • ${turnStats.weak} need work (< 5.0)`,
              )}
            </p>
          </div>

          <Button
            size="sm"
            variant="secondary"
            icon="open_in_new"
            onClick={() => openDetails(report.turnBreakdowns[0]?.turnOrder, 'all')}
          >
            {tr(`Xem chi tiết (${turnStats.total} câu)`, `View Details (${turnStats.total})`)}
          </Button>
        </div>

        {/* Quick Question Pills */}
        <div className="flex flex-wrap gap-2">
          {report.turnBreakdowns.map((tb) => {
            const tone = getScoreTone(tb.score)
            return (
              <button
                key={tb.turnOrder}
                type="button"
                onClick={() => openDetails(tb.turnOrder, 'all')}
                title={tb.question}
                className="group px-3 py-1.5 rounded-lg border border-border-hairline bg-surface-canvas hover:border-primary/50 hover:bg-surface transition-colors inline-flex items-center gap-2"
              >
                <span className="text-[12px] font-label text-on-surface group-hover:text-primary">
                  {tr('Câu', 'Q')} {tb.turnOrder}
                </span>
                <span className={`px-1.5 py-0.5 rounded text-[11px] font-label border tabular-nums ${tone.badge}`}>
                  {tb.score.toFixed(1)}
                </span>
              </button>
            )
          })}
        </div>
      </div>

      {/* Upgraded Learning Roadmap */}
      <LearningRoadmapSection
        improvementPlan={report.improvementPlan}
        subScores={report.subScores}
        skillUpdates={report.skillUpdates}
        weakQuestionCount={turnStats.weak}
        onOpenWeakQuestions={() => openDetails(undefined, 'weak')}
        onPracticeAgain={onPracticeAgain}
      />

      {/* Sticky Bottom Actions */}
      <div className="sticky bottom-0 z-10 -mx-1 px-1 py-3 bg-surface-canvas/95 backdrop-blur-sm border-t border-border-hairline flex flex-wrap items-center justify-end gap-2">
        <Button variant="secondary" onClick={onClose}>
          {tr('Đóng', 'Close')}
        </Button>
        <Button icon="replay" onClick={onPracticeAgain}>
          {tr('Luyện buổi mới', 'Practice Again')}
        </Button>
      </div>

      {/* Detail Modal for Question-by-Question Breakdown */}
      <QuestionBreakdownModal
        open={detailModalOpen}
        onClose={() => setDetailModalOpen(false)}
        turnBreakdowns={report.turnBreakdowns}
        initialTurnOrder={selectedTurnOrder}
        initialFilter={modalFilter}
      />
    </div>
  )
}
