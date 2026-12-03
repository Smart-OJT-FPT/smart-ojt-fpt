import { useMemo, useState } from 'react'
import { Button, Icon } from '../../../components/ui'
import { useI18n } from '../../../lib/i18n'
import { MockEvaluationReport } from './api'
import { getScoreTone } from './QuestionBreakdownModal'

type RoadmapCategory = 'technical' | 'structure' | 'attitude'

interface EnrichedRoadmapStep {
  id: number
  text: string
  category: RoadmapCategory
  categoryLabel: string
  priority: 'high' | 'medium'
  estMinutes: number
}

function classifyRoadmapItem(
  text: string,
  index: number,
  subScores: MockEvaluationReport['subScores'],
  tr: (vi: string, en: string) => string,
): EnrichedRoadmapStep {
  const lower = text.toLowerCase()

  let category: RoadmapCategory = 'technical'
  if (/star|cấu trúc|hành vi|rành mạch|logic|trả lời/i.test(lower)) {
    category = 'structure'
  } else if (/thái độ|hợp tác|phụ thuộc|ai|tập trung|tự tin|giao tiếp/i.test(lower)) {
    category = 'attitude'
  }

  const categoryLabel =
    category === 'technical'
      ? tr('Kiến thức chuyên môn', 'Technical')
      : category === 'structure'
        ? tr('Cấu trúc trả lời', 'Answer Structure')
        : tr('Tác phong & Thực hành', 'Mindset & Practice')

  const isLowCategory =
    (category === 'technical' && subScores.technicalAccuracy < 5) ||
    (category === 'structure' && subScores.clarity < 5) ||
    (category === 'attitude' && subScores.cvConsistency < 5)

  const priority: 'high' | 'medium' = index < 2 || isLowCategory ? 'high' : 'medium'
  const estMinutes = category === 'technical' ? 45 : category === 'structure' ? 25 : 20

  return {
    id: index,
    text,
    category,
    categoryLabel,
    priority,
    estMinutes,
  }
}

export function LearningRoadmapSection({
  improvementPlan,
  subScores,
  skillUpdates,
  weakQuestionCount,
  onOpenWeakQuestions,
  onPracticeAgain,
}: {
  improvementPlan: string[]
  subScores: MockEvaluationReport['subScores']
  skillUpdates?: MockEvaluationReport['skillUpdates']
  weakQuestionCount: number
  onOpenWeakQuestions?: () => void
  onPracticeAgain?: () => void
}) {
  const { tr } = useI18n()
  const [completedIds, setCompletedIds] = useState<number[]>([])

  const steps = useMemo(
    () => improvementPlan.map((item, idx) => classifyRoadmapItem(item, idx, subScores, tr)),
    [improvementPlan, subScores, tr],
  )

  const totalMinutes = useMemo(
    () => steps.reduce((sum, s) => sum + s.estMinutes, 0),
    [steps],
  )

  if (steps.length === 0 && (!skillUpdates || skillUpdates.length === 0)) {
    return null
  }

  const toggleStep = (id: number) => {
    setCompletedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id],
    )
  }

  const completedCount = completedIds.length

  return (
    <section className="rounded-xl border border-border-warm bg-surface p-4 sm:p-5 flex flex-col gap-4">
      {/* Section Header */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex items-start gap-2.5">
          <span className="w-8 h-8 rounded-lg bg-primary-tint text-primary inline-flex items-center justify-center shrink-0 mt-0.5">
            <Icon name="route" className="text-[18px]" />
          </span>
          <div>
            <h4 className="font-label text-label-md text-on-surface">
              {tr('Lộ trình ôn tập trước buổi phỏng vấn thật', 'Pre-Interview Action Roadmap')}
            </h4>
            <p className="text-[12px] text-on-surface-muted mt-0.5">
              {tr(
                `Ưu tiên theo điểm yếu của buổi phỏng vấn • Ước tính ~${totalMinutes} phút ôn tập`,
                `Prioritized by interview gaps • Est. ~${totalMinutes} min prep`,
              )}
            </p>
          </div>
        </div>

        {steps.length > 0 && (
          <div className="px-3 py-1 rounded-full bg-surface-canvas border border-border-hairline text-[12px] font-label text-on-surface-secondary tabular-nums">
            {completedCount}/{steps.length} {tr('đã hoàn thành', 'completed')}
          </div>
        )}
      </div>

      {/* Actionable Checklist Steps */}
      {steps.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {steps.map((step, idx) => {
            const done = completedIds.includes(step.id)
            return (
              <button
                key={step.id}
                type="button"
                onClick={() => toggleStep(step.id)}
                className={`text-left rounded-xl border p-3.5 transition-all flex items-start gap-3 ${
                  done
                    ? 'bg-emerald-50/40 border-emerald-200 opacity-80'
                    : 'bg-surface-canvas border-border-hairline hover:border-primary/40 hover:bg-surface'
                }`}
              >
                <span
                  className={`w-5 h-5 rounded-md border flex items-center justify-center shrink-0 mt-0.5 transition-colors ${
                    done
                      ? 'bg-emerald-600 border-emerald-600 text-white'
                      : 'bg-surface border-border-warm text-transparent'
                  }`}
                >
                  <Icon name="check" className="text-[14px]" />
                </span>

                <div className="min-w-0 flex-1 flex flex-col gap-1.5">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="text-[11px] font-label text-on-surface-muted">
                      {tr(`Bước ${idx + 1}`, `Step ${idx + 1}`)}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-label border ${
                        step.priority === 'high'
                          ? 'bg-rose-50 text-rose-700 border-rose-200'
                          : 'bg-sky-50 text-sky-700 border-sky-200'
                      }`}
                    >
                      {step.priority === 'high'
                        ? tr('Ưu tiên cao', 'High Priority')
                        : tr('Củng cố', 'Reinforce')}
                    </span>
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-label bg-surface border border-border-hairline text-on-surface-secondary">
                      {step.categoryLabel}
                    </span>
                    <span className="text-[11px] text-on-surface-muted ml-auto tabular-nums">
                      ~{step.estMinutes}p
                    </span>
                  </div>

                  <p
                    className={`text-body-sm leading-snug ${
                      done ? 'line-through text-on-surface-muted' : 'text-on-surface'
                    }`}
                  >
                    {step.text}
                  </p>
                </div>
              </button>
            )
          })}
        </div>
      )}

      {/* Skill Mastery Updates (if provided by backend) */}
      {skillUpdates && skillUpdates.length > 0 && (
        <div className="pt-2 border-t border-border-hairline flex flex-col gap-2.5">
          <span className="font-label text-[11px] uppercase tracking-wide text-on-surface-muted">
            {tr('Cập nhật mức độ thành thạo kỹ năng', 'Updated Skill Mastery')}
          </span>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
            {skillUpdates.map((sk) => {
              const pct = Math.max(0, Math.min(100, Math.round(sk.newMasteryLevel * 10)))
              const tone = getScoreTone(sk.newMasteryLevel)
              return (
                <div
                  key={sk.skillName}
                  className="rounded-lg bg-surface-canvas border border-border-hairline p-2.5 flex flex-col gap-1.5"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-label text-[12px] text-on-surface truncate">
                      {sk.skillName}
                    </span>
                    <span className={`text-[11px] font-label tabular-nums ${tone.text}`}>
                      {sk.newMasteryLevel.toFixed(1)}/10
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-surface-subtle overflow-hidden">
                    <div className={`h-full rounded-full ${tone.bar}`} style={{ width: `${pct}%` }} />
                  </div>
                  {sk.feedback && (
                    <p className="text-[11px] text-on-surface-secondary line-clamp-2">
                      {sk.feedback}
                    </p>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Contextual Actions */}
      {(weakQuestionCount > 0 || onPracticeAgain) && (
        <div className="pt-2 border-t border-border-hairline flex flex-wrap items-center justify-between gap-2">
          <span className="text-[12px] text-on-surface-muted">
            {tr(
              'Mẹo: Xem lại câu trả lời mẫu cho các câu điểm thấp trước khi luyện lượt mới.',
              'Tip: Review suggested answers for low-scoring turns before starting a new session.',
            )}
          </span>
          <div className="flex flex-wrap items-center gap-2">
            {weakQuestionCount > 0 && onOpenWeakQuestions && (
              <Button size="sm" variant="secondary" icon="fact_check" onClick={onOpenWeakQuestions}>
                {tr(`Ôn ${weakQuestionCount} câu điểm thấp`, `Review ${weakQuestionCount} weak turns`)}
              </Button>
            )}
            {onPracticeAgain && (
              <Button size="sm" icon="replay" onClick={onPracticeAgain}>
                {tr('Luyện lại ngay', 'Practice Now')}
              </Button>
            )}
          </div>
        </div>
      )}
    </section>
  )
}
