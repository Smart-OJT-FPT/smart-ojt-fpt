import { useState } from 'react'
import { Button, Chip, Icon } from '../../../components/ui'
import { useI18n } from '../../../lib/i18n'
import { MockEvaluationReport } from './api'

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
  const [openTurn, setOpenTurn] = useState<number | null>(report.turnBreakdowns[0]?.turnOrder ?? null)

  const pillars = [
    { label: tr('Độ trôi chảy', 'Fluency'), score: report.subScores.fluency, weight: '25%', color: 'bg-sky-500' },
    { label: tr('Độ rành mạch', 'Clarity & Structure'), score: report.subScores.clarity, weight: '25%', color: 'bg-indigo-500' },
    { label: tr('Kiến thức chuyên môn', 'Technical Knowledge'), score: report.subScores.technicalAccuracy, weight: '30%', color: 'bg-primary' },
    { label: tr('Mức độ khớp CV', 'CV Alignment'), score: report.subScores.cvConsistency, weight: '20%', color: 'bg-emerald-500' },
  ]

  return (
    <div className="flex flex-col gap-4">
      {/* Header Summary Card */}
      <div className="rounded-xl border border-border-warm bg-surface p-4 flex flex-wrap items-center justify-between gap-4">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 mb-1">
            <Chip>{tr('Báo cáo đánh giá phỏng vấn', 'Interview Evaluation Report')}</Chip>
          </div>
          <h3 className="font-headline text-headline-sm text-on-surface">{postingTitle}</h3>
          <p className="text-body-sm text-on-surface-secondary mt-1">{report.summaryFeedback}</p>
        </div>

        <div className="px-5 py-3 rounded-xl bg-primary-tint border border-primary-border text-center shrink-0">
          <span className="block text-[11px] font-label uppercase text-primary">{tr('Điểm tổng hợp', 'Overall Score')}</span>
          <span className="font-headline text-3xl text-primary tabular-nums">{report.overallScore.toFixed(1)}</span>
          <span className="text-label-sm text-on-surface-muted"> / 10</span>
        </div>
      </div>

      {/* 4 Pillars + Acoustic Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7 rounded-xl border border-border-warm bg-surface p-4 flex flex-col gap-3">
          <h4 className="font-label text-label-md text-on-surface">{tr('Chi tiết 4 trụ cột đánh giá', '4 Evaluation Pillars')}</h4>
          {pillars.map((p) => (
            <div key={p.label} className="flex flex-col gap-1">
              <div className="flex items-center justify-between text-body-sm">
                <span className="text-on-surface">{p.label} <span className="text-on-surface-muted text-[11px]">({p.weight})</span></span>
                <span className="font-headline text-on-surface tabular-nums">{p.score.toFixed(1)}/10</span>
              </div>
              <div className="h-2 rounded-full bg-surface-subtle overflow-hidden">
                <div className={`h-full rounded-full ${p.color}`} style={{ width: `${Math.min(100, p.score * 10)}%` }} />
              </div>
            </div>
          ))}
        </div>

        <div className="lg:col-span-5 rounded-xl border border-border-warm bg-surface p-4 flex flex-col justify-between gap-3">
          <h4 className="font-label text-label-md text-on-surface">{tr('Phân tích giọng nói', 'Speech Analysis')}</h4>
          <div className="grid grid-cols-2 gap-2.5">
            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Tốc độ nói TB', 'Avg Speed')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">{report.acousticSummary.avgWpm} <span className="text-[11px] font-normal">{tr('từ/phút', 'wpm')}</span></p>
            </div>
            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Độ trôi chảy', 'Fluency')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">{report.acousticSummary.avgAcousticFluency}/10</p>
            </div>
            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Ngắt quãng dài (>1.5s)', 'Long Pauses')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">{report.acousticSummary.totalLongPauses}</p>
            </div>
            <div className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5">
              <span className="text-[11px] text-on-surface-muted">{tr('Từ ngập ngừng', 'Filler Words')}</span>
              <p className="font-headline text-headline-sm text-on-surface tabular-nums">{report.acousticSummary.totalFillerWords}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Question-by-Question Breakdown */}
      <div className="rounded-xl border border-border-warm bg-surface p-4 flex flex-col gap-2.5">
        <h4 className="font-label text-label-md text-on-surface">{tr('Phân tích từng câu hỏi', 'Question-by-Question Breakdown')}</h4>
        {report.turnBreakdowns.map((tb) => {
          const isOpen = openTurn === tb.turnOrder
          return (
            <div key={tb.turnOrder} className="rounded-lg border border-border-hairline bg-surface-canvas overflow-hidden">
              <button
                type="button"
                onClick={() => setOpenTurn(isOpen ? null : tb.turnOrder)}
                className="w-full px-3.5 py-2.5 flex items-center justify-between gap-2 text-left hover:bg-surface-subtle/50"
              >
                <span className="font-label text-label-sm text-on-surface truncate">
                  {tr('Câu', 'Q')} {tb.turnOrder}: {tb.question}
                </span>
                <span className="inline-flex items-center gap-2 shrink-0">
                  <span className="px-2 py-0.5 rounded-full bg-primary-tint text-primary font-label text-[11px] tabular-nums">
                    {tb.score.toFixed(1)}/10
                  </span>
                  <Icon name={isOpen ? 'expand_less' : 'expand_more'} className="text-[18px] text-on-surface-muted" />
                </span>
              </button>
              {isOpen && (
                <div className="px-3.5 pb-3 pt-1 border-t border-border-hairline flex flex-col gap-2 text-body-sm">
                  <div>
                    <span className="font-label text-[11px] uppercase text-on-surface-muted">{tr('Bạn đã trả lời', 'Your answer')}</span>
                    <p className="text-on-surface-secondary mt-0.5">{tb.studentAnswer || tr('(Chưa ghi nhận)', '(No transcript)')}</p>
                  </div>
                  <div>
                    <span className="font-label text-[11px] uppercase text-primary">{tr('Nhận xét của AI', 'AI Feedback')}</span>
                    <p className="text-on-surface mt-0.5">{tb.feedback}</p>
                  </div>
                  {tb.suggestedAnswer && (
                    <div className="rounded-md bg-surface border border-border-hairline p-2.5">
                      <span className="font-label text-[11px] uppercase text-success">{tr('Gợi ý trả lời rành mạch hơn', 'Suggested stronger answer')}</span>
                      <p className="text-on-surface-secondary mt-0.5">{tb.suggestedAnswer}</p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Action Plan */}
      {report.improvementPlan.length > 0 && (
        <div className="rounded-xl border border-border-warm bg-surface p-4">
          <h4 className="font-label text-label-md text-on-surface mb-2">{tr('Lộ trình ôn tập trước buổi phỏng vấn thật', 'Pre-Interview Action Plan')}</h4>
          <ul className="list-disc pl-5 space-y-1 text-body-sm text-on-surface-secondary">
            {report.improvementPlan.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-end gap-2 pt-1">
        <Button variant="secondary" onClick={onClose}>{tr('Đóng', 'Close')}</Button>
        <Button icon="replay" onClick={onPracticeAgain}>{tr('Luyện buổi mới', 'Practice Again')}</Button>
      </div>
    </div>
  )
}
