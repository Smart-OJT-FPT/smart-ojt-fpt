import { useEffect, useRef } from 'react'
import { Button, Chip, Icon } from '../../../components/ui'
import { useI18n } from '../../../lib/i18n'
import { AcousticMetrics, InterviewStage } from './api'
import { AvatarState } from './Interviewer3DStage'
import { InterviewerAvatarStage } from './InterviewerAvatarStage'
import { MAX_RECORD_SECONDS } from './useVoiceRecorder'

export interface TranscriptEntry {
  id: string
  speaker: 'ai' | 'student'
  text: string
  metrics?: AcousticMetrics
}

const STAGES: { id: InterviewStage; vi: string; en: string }[] = [
  { id: 'GREETING_WARMUP', vi: 'Chào hỏi', en: 'Warmup' },
  { id: 'CV_DEEP_DIVE', vi: 'Hỏi CV', en: 'CV Deep-Dive' },
  { id: 'JD_TECHNICAL', vi: 'Chuyên môn JD', en: 'Technical' },
  { id: 'BEHAVIORAL_STAR', vi: 'Tình huống STAR', en: 'Behavioral' },
  { id: 'CLOSING', vi: 'Tổng kết', en: 'Closing' },
]

export function VoiceRoomView({
  postingTitle,
  currentStage,
  turnCount,
  transcript,
  isAiSpeaking,
  isRecording,
  isProcessingTurn,
  isEvaluating,
  elapsedSec,
  levels,
  micError,
  ttsFallback,
  amplitudeRef,
  onRegisterSimliSender,
  onToggleMic,
  onSkipSpeech,
  onComplete,
}: {
  postingTitle: string
  currentStage: InterviewStage
  turnCount: number
  transcript: TranscriptEntry[]
  isAiSpeaking: boolean
  isRecording: boolean
  isProcessingTurn: boolean
  isEvaluating: boolean
  elapsedSec: number
  levels: number[]
  micError: string | null
  ttsFallback: boolean
  amplitudeRef: React.MutableRefObject<number>
  onRegisterSimliSender: (sender: ((pcm16k: Uint8Array) => void) | null) => void
  onToggleMic: () => void
  onSkipSpeech: () => void
  onComplete: () => void
}) {
  const { tr } = useI18n()
  const scrollRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [transcript.length, isProcessingTurn])

  const avatarState: AvatarState = isProcessingTurn
    ? 'thinking'
    : isAiSpeaking
      ? 'speaking'
      : isRecording
        ? 'listening'
        : 'idle'

  const stageIdx = Math.max(0, STAGES.findIndex((s) => s.id === currentStage))
  const latestAi = [...transcript].reverse().find((t) => t.speaker === 'ai')?.text ?? ''

  const statusLabel = isProcessingTurn
    ? tr('AI đang phân tích giọng nói & suy nghĩ...', 'AI is analyzing speech & thinking...')
    : isAiSpeaking
      ? tr('AI Interviewer đang nói...', 'AI Interviewer is speaking...')
      : isRecording
        ? tr(`Đang ghi âm câu trả lời (${elapsedSec}s / ${MAX_RECORD_SECONDS}s)...`, `Recording answer (${elapsedSec}s / ${MAX_RECORD_SECONDS}s)...`)
        : tr('Đến lượt bạn — Bấm Micro để trả lời', 'Your turn — Click Mic to answer')

  return (
    <div className="flex flex-col gap-4 h-full">
      {/* 5-Stage Progress Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-1">
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
          {STAGES.map((s, idx) => {
            const active = idx === stageIdx
            const done = idx < stageIdx
            return (
              <div
                key={s.id}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-label whitespace-nowrap border ${
                  active
                    ? 'bg-primary-tint border-primary-border text-primary'
                    : done
                      ? 'bg-success/10 border-success/30 text-success'
                      : 'bg-surface-canvas border-border-hairline text-on-surface-muted'
                }`}
              >
                <span className="w-4 h-4 rounded-full bg-current/15 inline-flex items-center justify-center text-[10px]">
                  {done ? '✓' : idx + 1}
                </span>
                {tr(s.vi, s.en)}
              </div>
            )
          })}
        </div>
        <div className="flex items-center gap-2">
          <Chip>{tr(`Câu ${turnCount}/5`, `Question ${turnCount}/5`)}</Chip>
          <Button
            variant="secondary"
            size="sm"
            icon="assignment_turned_in"
            loading={isEvaluating}
            disabled={isProcessingTurn || transcript.filter((t) => t.speaker === 'student').length === 0}
            onClick={onComplete}
          >
            {tr('Kết thúc & Chấm điểm', 'Finish & Evaluate')}
          </Button>
        </div>
      </div>

      {/* Main Split: 3D Facing-the-Interviewer Stage + Live Transcript */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 flex-1 min-h-0">
        {/* Left: 3D Interviewer Room */}
        <div className="lg:col-span-7 flex flex-col gap-3">
          <div className="relative flex-1 min-h-[360px] rounded-xl overflow-hidden border border-border-warm shadow-md bg-slate-900">
            <InterviewerAvatarStage
              state={avatarState}
              amplitudeRef={amplitudeRef}
              onRegisterSimliSender={onRegisterSimliSender}
            />

            {/* Top HUD */}
            <div className="absolute top-3 left-3 right-3 flex items-center justify-between gap-2 pointer-events-none">
              <span className="px-2.5 py-1 rounded-full bg-black/55 backdrop-blur-sm text-white text-[11px] font-label inline-flex items-center gap-1.5">
                <span className={`w-2 h-2 rounded-full ${isAiSpeaking ? 'bg-orange-400 animate-pulse' : isRecording ? 'bg-sky-400 animate-pulse' : 'bg-emerald-400'}`} />
                {postingTitle}
              </span>
              {isAiSpeaking && (
                <button
                  type="button"
                  onClick={onSkipSpeech}
                  className="pointer-events-auto px-2.5 py-1 rounded-full bg-white/15 hover:bg-white/25 backdrop-blur-sm text-white text-[11px] font-label inline-flex items-center gap-1"
                >
                  <Icon name="skip_next" className="text-[14px]" />
                  {tr('Bỏ qua nghe', 'Skip')}
                </button>
              )}
            </div>

            {/* Bottom Live Subtitle Overlay */}
            {latestAi && (
              <div className="absolute bottom-3 left-3 right-3 pointer-events-none">
                <div className="rounded-lg bg-black/65 backdrop-blur-md px-3.5 py-2.5 border border-white/10">
                  <p className="text-[11px] font-label uppercase text-orange-300 mb-0.5">
                    {tr('AI Interviewer', 'AI Interviewer')}
                  </p>
                  <p className="text-[13px] text-white leading-snug">{latestAi}</p>
                </div>
              </div>
            )}
          </div>

          {/* Mic Controls Bar */}
          <div className="rounded-xl border border-border-warm bg-surface p-3 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <button
                type="button"
                disabled={isAiSpeaking || isProcessingTurn || isEvaluating}
                onClick={onToggleMic}
                className={`w-12 h-12 rounded-full inline-flex items-center justify-center text-white shadow-sm transition-all shrink-0 ${
                  isRecording
                    ? 'bg-red-600 hover:bg-red-700 ring-4 ring-red-200 animate-pulse'
                    : isAiSpeaking || isProcessingTurn || isEvaluating
                      ? 'bg-on-surface-muted/40 cursor-not-allowed'
                      : 'bg-primary hover:opacity-90'
                }`}
                aria-label={isRecording ? tr('Dừng và gửi', 'Stop & Send') : tr('Bắt đầu nói', 'Start speaking')}
              >
                <Icon name={isRecording ? 'stop' : 'mic'} className="text-[22px]" />
              </button>
              <div className="min-w-0">
                <p className="font-label text-label-md text-on-surface truncate">{statusLabel}</p>
                <p className="text-[11px] text-on-surface-muted">
                  {micError ? (
                    <span className="text-danger">{micError}</span>
                  ) : ttsFallback ? (
                    tr('Chế độ phụ đề văn bản', 'Subtitle mode')
                  ) : (
                    tr('Nói tự nhiên như phỏng vấn trực tiếp, tối đa 90 giây/lượt', 'Speak naturally, up to 90s per turn')
                  )}
                </p>
              </div>
            </div>

            {/* Live Waveform */}
            <div className="flex items-center gap-1 h-8 px-2">
              {levels.map((lv, i) => (
                <span
                  key={i}
                  className={`w-1 rounded-full transition-all duration-75 ${isRecording ? 'bg-primary' : 'bg-border-steel'}`}
                  style={{ height: `${Math.max(18, lv)}%` }}
                />
              ))}
            </div>
          </div>
        </div>

        {/* Right: Live Transcript Panel */}
        <div className="lg:col-span-5 rounded-xl border border-border-warm bg-surface-canvas flex flex-col min-h-[340px] max-h-[500px]">
          <div className="px-3.5 py-2.5 border-b border-border-hairline flex items-center justify-between">
            <span className="font-label text-label-sm text-on-surface inline-flex items-center gap-1.5">
              <Icon name="subtitles" className="text-[16px] text-primary" />
              {tr('Nội dung hội thoại', 'Conversation')}
            </span>
            <span className="text-[11px] text-on-surface-muted tabular-nums">
              {transcript.length} {tr('lượt', 'messages')}
            </span>
          </div>

          <div ref={scrollRef} className="flex-1 overflow-y-auto p-3 flex flex-col gap-2.5">
            {transcript.map((item) => (
              <div
                key={item.id}
                className={`rounded-lg p-2.5 text-body-sm ${
                  item.speaker === 'ai'
                    ? 'bg-surface border border-border-hairline mr-4'
                    : 'bg-primary-peach/35 border border-primary-border/50 ml-4'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-label text-[11px] uppercase text-on-surface-muted">
                    {item.speaker === 'ai' ? 'AI Interviewer' : tr('Bạn', 'You')}
                  </span>
                  {item.metrics && (
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-surface border border-border-hairline text-on-surface-secondary tabular-nums">
                      {item.metrics.wpm} {tr('từ/phút', 'wpm')} · {tr('Trôi chảy', 'Fluency')} {item.metrics.acousticFluencyScore}/10
                    </span>
                  )}
                </div>
                <p className="text-on-surface leading-relaxed">{item.text}</p>
              </div>
            ))}
            {isProcessingTurn && (
              <div className="rounded-lg p-2.5 bg-surface border border-dashed border-primary-border mr-4 text-body-sm text-on-surface-muted flex items-center gap-2">
                <Icon name="hourglass_top" className="text-[16px] animate-spin text-primary" />
                {tr('Đang chuyển giọng nói sang văn bản & tạo phản hồi...', 'Transcribing speech & generating response...')}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
