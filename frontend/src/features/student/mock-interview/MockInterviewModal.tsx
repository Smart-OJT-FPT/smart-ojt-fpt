import { useCallback, useEffect, useRef, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Button, Chip, Field, Icon, Input, Modal, Select } from '../../../components/ui'
import { Brand } from '../../../components/layout/Shells'
import { useI18n } from '../../../lib/i18n'
import { toast } from '../../../lib/toast'
import { apiError } from '../../../lib/api'
import { fmtDateTime } from '../../../lib/format'
import {
  InterviewStage,
  MockEvaluationReport,
  mockInterviewApi,
} from './api'
import { EvaluationReportView } from './EvaluationReportView'
import { useAudioPlayer } from './useAudioPlayer'
import { useVoiceRecorder } from './useVoiceRecorder'
import { TranscriptEntry, VoiceRoomView } from './VoiceRoomView'

export interface InterviewTargetOption {
  interviewId: number
  postingTitle: string
  organizationName?: string
}

type ModalScreen = 'preflight' | 'room' | 'report' | 'history'

export function MockInterviewModal({
  open,
  onClose,
  interviews,
  initialInterviewId,
}: {
  open: boolean
  onClose: () => void
  interviews: InterviewTargetOption[]
  initialInterviewId?: number | null
}) {
  const { tr } = useI18n()
  const qc = useQueryClient()

  const [screen, setScreen] = useState<ModalScreen>('preflight')
  const [selectedInterviewId, setSelectedInterviewId] = useState<number | null>(initialInterviewId ?? null)
  const [customRole, setCustomRole] = useState('Backend Developer Intern')
  const [locale, setLocale] = useState<'vi' | 'en'>('vi')

  // Active session state
  const [sessionId, setSessionId] = useState<number | null>(null)
  const [postingTitle, setPostingTitle] = useState('')
  const [currentStage, setCurrentStage] = useState<InterviewStage>('GREETING_WARMUP')
  const [turnCount, setTurnCount] = useState(1)
  const [transcript, setTranscript] = useState<TranscriptEntry[]>([])
  const [ttsFallback, setTtsFallback] = useState(false)
  const [report, setReport] = useState<MockEvaluationReport | null>(null)

  const [isStarting, setIsStarting] = useState(false)
  const [isProcessingTurn, setIsProcessingTurn] = useState(false)
  const [isEvaluating, setIsEvaluating] = useState(false)
  const [autoListen, setAutoListen] = useState(true)
  const prevSpeakingRef = useRef(false)

  // Mic preflight test
  const [micTestedOk, setMicTestedOk] = useState(false)
  const [testingMic, setTestingMic] = useState(false)
  const [testLevel, setTestLevel] = useState(0)

  const simliSenderRef = useRef<((pcm16k: Uint8Array) => void) | null>(null)
  const handleRegisterSimli = useCallback((sender: ((pcm16k: Uint8Array) => void) | null) => {
    simliSenderRef.current = sender
  }, [])

  const player = useAudioPlayer((pcm) => {
    simliSenderRef.current?.(pcm)
  })

  const sessionsQ = useQuery({
    queryKey: ['mock-interview-sessions'],
    queryFn: () => mockInterviewApi.listSessions(),
    enabled: open,
  })

  useEffect(() => {
    if (open) {
      setSelectedInterviewId(initialInterviewId ?? interviews[0]?.interviewId ?? null)
    } else {
      player.stop()
    }
  }, [open, initialInterviewId, interviews, player])

  const submitAudioBlob = useCallback(async (blob: Blob) => {
    if (!sessionId) return
    setIsProcessingTurn(true)
    try {
      const res = await mockInterviewApi.submitTurn(sessionId, blob)
      setTranscript((prev) => [
        ...prev,
        {
          id: `st-${Date.now()}`,
          speaker: 'student',
          text: res.studentTranscript,
          metrics: res.acousticMetrics,
        },
        {
          id: `ai-${Date.now() + 1}`,
          speaker: 'ai',
          text: res.aiText,
        },
      ])
      setCurrentStage(res.currentStage)
      setTurnCount(res.turnCount)
      setTtsFallback(res.ttsFallback)
      if (res.audioBase64 || res.aiText) {
        await player.playBase64(res.audioBase64, res.aiText, locale)
      }
      if (res.isEnded) {
        setIsEvaluating(true)
        const evalRes = await mockInterviewApi.completeSession(sessionId)
        setReport(evalRes)
        setScreen('report')
        qc.invalidateQueries({ queryKey: ['mock-interview-sessions'] })
      }
    } catch (e) {
      toast.error(apiError(e).message)
    } finally {
      setIsProcessingTurn(false)
      setIsEvaluating(false)
    }
  }, [sessionId, player, qc])

  const recorder = useVoiceRecorder((autoBlob) => {
    submitAudioBlob(autoBlob)
  })

  // Auto-open mic right after AI finishes speaking for hands-free back-and-forth conversation
  useEffect(() => {
    const wasSpeaking = prevSpeakingRef.current
    prevSpeakingRef.current = player.isAiSpeaking
    if (
      wasSpeaking &&
      !player.isAiSpeaking &&
      autoListen &&
      screen === 'room' &&
      !isProcessingTurn &&
      !isEvaluating &&
      !recorder.isRecording
    ) {
      recorder.startRecording()
    }
  }, [player.isAiSpeaking, autoListen, screen, isProcessingTurn, isEvaluating, recorder])

  const handleTestMic = async () => {
    setTestingMic(true)
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const ctx = new AudioContext()
      const src = ctx.createMediaStreamSource(stream)
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 64
      src.connect(analyser)
      const data = new Uint8Array(analyser.frequencyBinCount)
      let ticks = 0
      const iv = window.setInterval(() => {
        analyser.getByteFrequencyData(data)
        const avg = data.reduce((a, b) => a + b, 0) / data.length
        setTestLevel(Math.min(100, Math.round((avg / 128) * 100)))
        ticks++
        if (ticks >= 18) {
          window.clearInterval(iv)
          stream.getTracks().forEach((t) => t.stop())
          ctx.close().catch(() => {})
          setTestingMic(false)
          setMicTestedOk(true)
          setTestLevel(0)
        }
      }, 100)
    } catch {
      setTestingMic(false)
      toast.error(tr('Không thể truy cập Micro. Vui lòng cấp quyền trên trình duyệt.', 'Cannot access Microphone. Please grant permission.'))
    }
  }

  const handleStartSession = async () => {
    setIsStarting(true)
    try {
      const res = await mockInterviewApi.startSession({
        interviewId: selectedInterviewId,
        customRole: selectedInterviewId ? undefined : customRole,
        locale,
      })
      setSessionId(res.sessionId)
      setPostingTitle(res.postingTitle)
      setCurrentStage(res.currentStage)
      setTurnCount(1)
      setTtsFallback(res.ttsFallback)
      setTranscript([{ id: 'ai-1', speaker: 'ai', text: res.greetingText }])
      setReport(null)
      setScreen('room')
      if (res.audioBase64 || res.greetingText) {
        await player.playBase64(res.audioBase64, res.greetingText, locale)
      }
    } catch (e) {
      toast.error(apiError(e).message)
    } finally {
      setIsStarting(false)
    }
  }

  const handleToggleMic = async () => {
    if (recorder.isRecording) {
      const blob = await recorder.stopRecording()
      if (blob) await submitAudioBlob(blob)
    } else {
      await recorder.startRecording()
    }
  }

  const handleComplete = async () => {
    if (!sessionId) return
    player.stop()
    setIsEvaluating(true)
    try {
      const res = await mockInterviewApi.completeSession(sessionId)
      setReport(res)
      setScreen('report')
      qc.invalidateQueries({ queryKey: ['mock-interview-sessions'] })
    } catch (e) {
      toast.error(apiError(e).message)
    } finally {
      setIsEvaluating(false)
    }
  }

  const handleOpenHistoryDetail = async (id: number) => {
    try {
      const detail = await mockInterviewApi.getSessionDetail(id)
      if (detail.evaluation) {
        setPostingTitle(detail.postingTitle)
        setReport(detail.evaluation)
        setScreen('report')
      } else {
        toast.info(tr('Phiên này chưa hoàn tất đánh giá.', 'This session has not been evaluated yet.'))
      }
    } catch (e) {
      toast.error(apiError(e).message)
    }
  }

  const handleSafeClose = () => {
    if (screen === 'room' && transcript.some((t) => t.speaker === 'student') && !report) {
      if (!window.confirm(tr('Bạn đang phỏng vấn dở. Thoát ra sẽ không chấm điểm phiên này. Tiếp tục?', 'Interview in progress. Exit without evaluating?'))) {
        return
      }
    }
    player.stop()
    setScreen('preflight')
    onClose()
  }

  if (!open) return null

  if (screen === 'room' || screen === 'report') {
    return (
      <div className="fixed inset-0 z-50 bg-surface-canvas flex flex-col">
        {/* Fullscreen Header */}
        <header className="px-6 py-3 bg-surface border-b border-border-warm flex items-center justify-between gap-4 shrink-0">
          <div className="flex items-center gap-3 min-w-0">
            <Brand height="h-7 sm:h-8" />
            <span className="w-px h-5 bg-border-hairline hidden sm:inline-block" aria-hidden />
            <h2 className="font-headline text-headline-sm text-on-surface truncate">
              {tr('Phòng Phỏng vấn AI 3D', '3D AI Interview Room')}
            </h2>
          </div>

          <div className="flex items-center gap-3">
            {screen === 'room' && (
              <button
                type="button"
                onClick={() => setAutoListen((v) => !v)}
                className={`px-3 py-1 rounded-full text-[11px] font-label border inline-flex items-center gap-1.5 ${
                  autoListen
                    ? 'bg-primary-tint border-primary-border text-primary'
                    : 'bg-surface border-border-hairline text-on-surface-muted'
                }`}
              >
                <Icon name="hearing" className="text-[14px]" />
                {autoListen ? tr('Tự động nghe & hỏi tiếp: BẬT', 'Hands-free Auto-Listen: ON') : tr('Tự động nghe: TẮT', 'Auto-Listen: OFF')}
              </button>
            )}
            <button
              type="button"
              onClick={handleSafeClose}
              aria-label={tr('Đóng', 'Close')}
              className="w-9 h-9 rounded-lg border border-border-hairline hover:bg-surface-subtle inline-flex items-center justify-center text-on-surface-secondary"
            >
              <Icon name="close" className="text-[20px]" />
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 md:p-6 max-w-[1440px] w-full mx-auto flex flex-col min-h-0">
          {screen === 'room' && (
            <VoiceRoomView
              postingTitle={postingTitle}
              currentStage={currentStage}
              turnCount={turnCount}
              transcript={transcript}
              isAiSpeaking={player.isAiSpeaking}
              isRecording={recorder.isRecording}
              isProcessingTurn={isProcessingTurn}
              isEvaluating={isEvaluating}
              elapsedSec={recorder.elapsedSec}
              levels={recorder.levels}
              micError={recorder.micError}
              ttsFallback={ttsFallback}
              amplitudeRef={player.amplitudeRef}
              onRegisterSimliSender={handleRegisterSimli}
              onToggleMic={handleToggleMic}
              onSkipSpeech={player.stop}
              onComplete={handleComplete}
            />
          )}

          {screen === 'report' && report && (
            <EvaluationReportView
              report={report}
              postingTitle={postingTitle}
              onPracticeAgain={() => { setReport(null); setScreen('preflight') }}
              onClose={handleSafeClose}
            />
          )}
        </main>
      </div>
    )
  }

  return (
    <Modal
      open={open}
      onClose={handleSafeClose}
      title={tr('Phòng Phỏng vấn AI 3D', '3D AI Interview Room')}
      maxWidth={1120}
    >
      <div className="flex flex-col gap-4">
        {/* Top Mode Switcher */}
        <div className="flex items-center justify-between gap-2 pb-2 border-b border-border-hairline">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setScreen('preflight')}
              className={`px-3 py-1.5 rounded-full text-label-sm font-label border ${
                screen === 'preflight' ? 'bg-primary-tint border-primary-border text-primary' : 'border-transparent text-on-surface-muted hover:text-on-surface'
              }`}
            >
              {tr('Phỏng vấn mới', 'New Session')}
            </button>
            <button
              type="button"
              onClick={() => setScreen('history')}
              className={`px-3 py-1.5 rounded-full text-label-sm font-label border ${
                screen === 'history' ? 'bg-primary-tint border-primary-border text-primary' : 'border-transparent text-on-surface-muted hover:text-on-surface'
              }`}
            >
              {tr('Lịch sử luyện tập', 'Practice History')} ({sessionsQ.data?.length ?? 0})
            </button>
          </div>
          <Chip>{tr('Phỏng vấn thử 1-1 bằng giọng nói', '1-on-1 Voice Mock Interview')}</Chip>
        </div>

        {/* SCREEN 1: PRE-FLIGHT SETUP */}
        {screen === 'preflight' && (
          <div className="grid grid-cols-1 md:grid-cols-12 gap-4 items-start">
            <div className="md:col-span-7 flex flex-col gap-3">
              <Field label={tr('Chọn lịch phỏng vấn (tự động nạp CV & JD)', 'Select interview (auto-loads CV & JD)')}>
                <Select
                  value={selectedInterviewId ? String(selectedInterviewId) : 'custom'}
                  onChange={(e) => setSelectedInterviewId(e.target.value === 'custom' ? null : Number(e.target.value))}
                >
                  {interviews.map((iv) => (
                    <option key={iv.interviewId} value={String(iv.interviewId)}>
                      {iv.postingTitle} {iv.organizationName ? `— ${iv.organizationName}` : ''}
                    </option>
                  ))}
                  <option value="custom">{tr('Nhập vị trí luyện tập tự do...', 'Custom target role...')}</option>
                </Select>
              </Field>

              {!selectedInterviewId && (
                <Field label={tr('Vị trí muốn luyện tập', 'Target role')}>
                  <Input value={customRole} onChange={(e) => setCustomRole(e.target.value)} />
                </Field>
              )}

              <Field label={tr('Ngôn ngữ phỏng vấn', 'Interview language')}>
                <Select value={locale} onChange={(e) => setLocale(e.target.value as 'vi' | 'en')}>
                  <option value="vi">{tr('Tiếng Việt (kèm thuật ngữ IT)', 'Vietnamese (with IT terms)')}</option>
                  <option value="en">English</option>
                </Select>
              </Field>
            </div>

            <div className="md:col-span-5 rounded-xl border border-border-warm bg-surface-canvas p-4 flex flex-col gap-3">
              <h4 className="font-label text-label-md text-on-surface inline-flex items-center gap-1.5">
                <Icon name="mic" className="text-[18px] text-primary" />
                {tr('Kiểm tra Micro & Âm thanh', 'Microphone & Audio Check')}
              </h4>
              <p className="text-body-sm text-on-surface-secondary">
                {tr(
                  'AI Interviewer sẽ hỏi bằng giọng nói trên màn hình 3D và lắng nghe câu trả lời trực tiếp của bạn.',
                  'The AI Interviewer will speak on the 3D stage and listen to your voice answers directly.',
                )}
              </p>

              <div className="flex items-center gap-2">
                <Button variant="secondary" size="sm" icon="graphic_eq" loading={testingMic} onClick={handleTestMic}>
                  {micTestedOk ? tr('Micro sẵn sàng ✓', 'Mic Ready ✓') : tr('Thử Micro', 'Test Mic')}
                </Button>
                {testingMic && (
                  <div className="flex-1 h-2.5 rounded-full bg-surface-subtle overflow-hidden">
                    <div className="h-full bg-primary transition-all duration-75" style={{ width: `${testLevel}%` }} />
                  </div>
                )}
              </div>

              <Button full icon="play_arrow" loading={isStarting} onClick={handleStartSession}>
                {tr('Vào phòng phỏng vấn 3D', 'Enter 3D Interview Room')}
              </Button>
            </div>
          </div>
        )}

        {/* HISTORY LIST */}
        {screen === 'history' && (
          <div className="flex flex-col gap-2 max-h-[420px] overflow-y-auto">
            {!sessionsQ.data?.length ? (
              <p className="text-body-sm text-on-surface-muted py-6 text-center">
                {tr('Bạn chưa có buổi luyện phỏng vấn AI nào.', 'No mock interview sessions yet.')}
              </p>
            ) : (
              sessionsQ.data.map((s) => (
                <div
                  key={s.sessionId}
                  className="rounded-lg border border-border-hairline bg-surface-canvas px-3.5 py-2.5 flex items-center justify-between gap-3"
                >
                  <div className="min-w-0">
                    <p className="font-label text-label-md text-on-surface truncate">{s.postingTitle}</p>
                    <p className="text-[11px] text-on-surface-muted">
                      {fmtDateTime(s.startedAt)} · {s.turnCount} {tr('lượt', 'turns')} · {s.status}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {s.overallScore != null && (
                      <span className="px-2.5 py-0.5 rounded-full bg-primary-tint text-primary font-headline text-label-sm tabular-nums">
                        {s.overallScore.toFixed(1)}/10
                      </span>
                    )}
                    <Button size="sm" variant="secondary" onClick={() => handleOpenHistoryDetail(s.sessionId)}>
                      {tr('Xem báo cáo', 'View Report')}
                    </Button>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </Modal>
  )
}
