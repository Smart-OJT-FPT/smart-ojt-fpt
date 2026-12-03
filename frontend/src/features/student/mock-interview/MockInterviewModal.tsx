import { useCallback, useEffect, useRef, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Button, Chip, Field, Icon, Input, Modal, Select } from '../../../components/ui'
import { Brand } from '../../../components/layout/Shells'
import { useI18n } from '../../../lib/i18n'
import { toast } from '../../../lib/toast'
import { apiError } from '../../../lib/api'
import { fmtDateTime } from '../../../lib/format'
import {
  InterviewDifficulty,
  InterviewGender,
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

const MAX_TURNS_BY_LEVEL: Record<InterviewDifficulty, number> = {
  basic: 5,
  standard: 8,
  deep: 11,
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
  const [dropdownOpen, setDropdownOpen] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)
  const wasOpenRef = useRef(false)
  const playerStopRef = useRef<() => void>(() => {})
  const [customRole, setCustomRole] = useState('Backend Developer Intern')
  const [locale, setLocale] = useState<'vi' | 'en'>('vi')
  const [difficultyLevel, setDifficultyLevel] = useState<InterviewDifficulty>('basic')
  const [gender, setGender] = useState<InterviewGender>('female')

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
  const autoListen = true
  const prevSpeakingRef = useRef(false)
  const sessionGenerationRef = useRef(0)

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
  playerStopRef.current = player.stop

  const sessionsQ = useQuery({
    queryKey: ['mock-interview-sessions'],
    queryFn: () => mockInterviewApi.listSessions(),
    enabled: open,
  })

  useEffect(() => {
    if (open && !wasOpenRef.current) {
      setSelectedInterviewId(initialInterviewId ?? interviews[0]?.interviewId ?? null)
      setDropdownOpen(false)
    } else if (!open && wasOpenRef.current) {
      sessionGenerationRef.current += 1
      setDropdownOpen(false)
      playerStopRef.current()
    }
    wasOpenRef.current = open
  }, [open, initialInterviewId, interviews])

  useEffect(() => {
    if (!dropdownOpen) return
    const onDocDown = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setDropdownOpen(false)
      }
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setDropdownOpen(false)
    }
    document.addEventListener('mousedown', onDocDown)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', onDocDown)
      document.removeEventListener('keydown', onKey)
    }
  }, [dropdownOpen])

  const submitAudioBlob = useCallback(async (blob: Blob) => {
    if (!sessionId) return
    const gen = sessionGenerationRef.current
    setIsProcessingTurn(true)
    try {
      const res = await mockInterviewApi.submitTurn(sessionId, blob)
      if (sessionGenerationRef.current !== gen) return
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
        if (sessionGenerationRef.current !== gen) return
        await player.playBase64(res.audioBase64, res.aiText, locale)
      }
      if (sessionGenerationRef.current !== gen) return
      if (res.isEnded) {
        setIsEvaluating(true)
        const evalRes = await mockInterviewApi.completeSession(sessionId)
        if (sessionGenerationRef.current !== gen) return
        setReport(evalRes)
        setScreen('report')
        qc.invalidateQueries({ queryKey: ['mock-interview-sessions'] })
      }
    } catch (e) {
      if (sessionGenerationRef.current === gen) {
        toast.error(apiError(e).message)
      }
    } finally {
      if (sessionGenerationRef.current === gen) {
        setIsProcessingTurn(false)
        setIsEvaluating(false)
      }
    }
  }, [sessionId, player, qc, locale])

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
    const gen = ++sessionGenerationRef.current
    setIsStarting(true)
    try {
      const res = await mockInterviewApi.startSession({
        interviewId: selectedInterviewId,
        customRole: selectedInterviewId ? undefined : customRole,
        locale,
        gender,
        difficultyLevel,
      })
      if (sessionGenerationRef.current !== gen) return
      setSessionId(res.sessionId)
      setPostingTitle(res.postingTitle)
      setCurrentStage(res.currentStage)
      setTurnCount(1)
      setTtsFallback(res.ttsFallback)
      setTranscript([{ id: 'ai-1', speaker: 'ai', text: res.greetingText }])
      setReport(null)
      setScreen('room')
      if (res.audioBase64 || res.greetingText) {
        if (sessionGenerationRef.current !== gen) return
        await player.playBase64(res.audioBase64, res.greetingText, locale)
      }
    } catch (e) {
      if (sessionGenerationRef.current === gen) {
        toast.error(apiError(e).message)
      }
    } finally {
      if (sessionGenerationRef.current === gen) {
        setIsStarting(false)
      }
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
    sessionGenerationRef.current += 1
    player.stop()
    if (recorder.isRecording) {
      recorder.stopRecording().catch(() => {})
    }
    setSessionId(null)
    setTranscript([])
    setReport(null)
    setIsProcessingTurn(false)
    setIsEvaluating(false)
    setIsStarting(false)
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
            <h2 className="font-headline text-lg sm:text-xl font-bold text-on-surface truncate">
              {tr('Phòng Phỏng vấn AI', 'AI Interview Room')}
            </h2>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={handleSafeClose}
              className="px-3.5 py-2 rounded-lg border border-error/30 bg-error-bg/70 hover:bg-error-bg text-error font-label text-label-sm inline-flex items-center gap-1.5 transition-colors"
            >
              <Icon name="call_end" className="text-[18px]" />
              {tr('Rời khỏi cuộc họp', 'Leave Meeting')}
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 md:p-6 max-w-[1440px] w-full mx-auto flex flex-col min-h-0">
          {screen === 'room' && (
            <VoiceRoomView
              postingTitle={postingTitle}
              currentStage={currentStage}
              turnCount={turnCount}
              maxTurns={MAX_TURNS_BY_LEVEL[difficultyLevel]}
              gender={gender}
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
      title={tr('Phòng Phỏng vấn AI', 'AI Interview Room')}
      titleClassName="!text-xl sm:!text-2xl font-bold"
      maxWidth={560}
    >
      <div className="flex flex-col gap-4">
        {/* Top Mode Switcher */}
        <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-border-hairline">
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
          <Chip>{tr('Phỏng vấn thử 1-1', '1-on-1 Voice Mock')}</Chip>
        </div>

        {/* SCREEN 1: PRE-FLIGHT SETUP (Vertical compact-width form) */}
        {screen === 'preflight' && (
          <div className="flex flex-col gap-3.5">
            <Field label={tr('Chọn lịch phỏng vấn (tự động nạp CV & JD)', 'Select interview (auto-loads CV & JD)')}>
              {(() => {
                const selectedOpt = interviews.find((iv) => iv.interviewId === selectedInterviewId)
                const selectedLabel = selectedOpt
                  ? `${selectedOpt.postingTitle}${selectedOpt.organizationName ? ` — ${selectedOpt.organizationName}` : ''}`
                  : tr('Nhập vị trí luyện tập tự do...', 'Custom target role...')
                return (
                  <div ref={dropdownRef} className="relative w-full">
                    <button
                      type="button"
                      onClick={() => setDropdownOpen((v) => !v)}
                      aria-haspopup="listbox"
                      aria-expanded={dropdownOpen}
                      className="w-full h-10 px-3 rounded bg-surface border border-border-steel text-left font-body text-body-md text-on-surface flex items-center justify-between gap-2 hover:border-primary focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary-peach"
                    >
                      <span className="min-w-0 flex-1 truncate" title={selectedLabel}>{selectedLabel}</span>
                      <Icon name={dropdownOpen ? 'expand_less' : 'expand_more'} className="text-[18px] text-on-surface-muted shrink-0" />
                    </button>
                    {dropdownOpen && (
                      <div
                        role="listbox"
                        className="absolute left-0 right-0 top-full mt-1 z-50 bg-surface border border-border-warm rounded-lg shadow-lg max-h-60 overflow-y-auto py-1"
                      >
                        {interviews.map((iv) => {
                          const label = `${iv.postingTitle}${iv.organizationName ? ` — ${iv.organizationName}` : ''}`
                          const active = iv.interviewId === selectedInterviewId
                          return (
                            <button
                              key={iv.interviewId}
                              type="button"
                              role="option"
                              aria-selected={active}
                              title={label}
                              onClick={() => { setSelectedInterviewId(iv.interviewId); setDropdownOpen(false) }}
                              className={`w-full px-3 py-2 text-left font-body text-body-md flex items-center gap-2 transition-colors ${active ? 'bg-primary-tint text-on-primary-tint font-medium' : 'text-on-surface hover:bg-surface-subtle'}`}
                            >
                              <Icon name="check" className={`text-[16px] shrink-0 ${active ? 'text-primary opacity-100' : 'opacity-0'}`} />
                              <span className="min-w-0 flex-1 truncate">{label}</span>
                            </button>
                          )
                        })}
                        <button
                          type="button"
                          role="option"
                          aria-selected={selectedInterviewId === null}
                          onClick={() => { setSelectedInterviewId(null); setDropdownOpen(false) }}
                          className={`w-full px-3 py-2 text-left font-body text-body-md flex items-center gap-2 border-t border-border-hairline transition-colors ${selectedInterviewId === null ? 'bg-primary-tint text-on-primary-tint font-medium' : 'text-on-surface-secondary hover:bg-surface-subtle'}`}
                        >
                          <Icon name="check" className={`text-[16px] shrink-0 ${selectedInterviewId === null ? 'text-primary opacity-100' : 'opacity-0'}`} />
                          <span className="min-w-0 flex-1 truncate">{tr('Nhập vị trí luyện tập tự do...', 'Custom target role...')}</span>
                        </button>
                      </div>
                    )}
                  </div>
                )
              })()}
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

            {/* 3 Interview Depth Levels */}
            <Field label={tr('Mức độ phỏng vấn', 'Interview depth')}>
              <div className="grid grid-cols-3 gap-2">
                {(
                  [
                    {
                      id: 'basic' as const,
                      title: tr('Cơ bản', 'Basic'),
                      total: tr('5 câu', '5 Qs'),
                    },
                    {
                      id: 'standard' as const,
                      title: tr('Tiêu chuẩn', 'Standard'),
                      total: tr('8 câu', '8 Qs'),
                    },
                    {
                      id: 'deep' as const,
                      title: tr('Chuyên sâu', 'Deep Dive'),
                      total: tr('11 câu', '11 Qs'),
                    },
                  ]
                ).map((lvl) => {
                  const active = difficultyLevel === lvl.id
                  return (
                    <button
                      key={lvl.id}
                      type="button"
                      onClick={() => setDifficultyLevel(lvl.id)}
                      className={`rounded-xl border px-3 py-2.5 text-left transition-all ${
                        active
                          ? 'bg-primary-tint border-primary text-primary shadow-sm'
                          : 'bg-surface border-border-hairline text-on-surface hover:border-primary-border'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-1.5">
                        <span className="font-label text-label-sm">{lvl.title}</span>
                        <span className="text-[11px] px-1.5 py-0.5 rounded-full bg-surface/80 border border-current/15 whitespace-nowrap">
                          {lvl.total}
                        </span>
                      </div>
                    </button>
                  )
                })}
              </div>
            </Field>

            {/* Male / Female Interviewer Character Selector */}
            <Field label={tr('Chọn nhân vật phỏng vấn 3D', 'Choose 3D interviewer')}>
              <div className="grid grid-cols-2 gap-2.5">
                {(
                  [
                    {
                      id: 'female' as const,
                      name: tr('Nữ · Chị Minh Anh', 'Female · Ms. Minh Anh'),
                      role: tr('HR / Tech Lead · Giọng nữ', 'HR / Tech Lead · Female voice'),
                      img: '/interviewer-fpt.jpg',
                    },
                    {
                      id: 'male' as const,
                      name: tr('Nam · Anh Hoàng Nam', 'Male · Mr. Hoang Nam'),
                      role: tr('Tech Lead · Giọng nam', 'Tech Lead · Male voice'),
                      img: '/interviewer-male.jpg',
                    },
                  ]
                ).map((ch) => {
                  const active = gender === ch.id
                  return (
                    <button
                      key={ch.id}
                      type="button"
                      onClick={() => setGender(ch.id)}
                      className={`rounded-xl border p-2 flex items-center gap-2.5 text-left transition-all ${
                        active
                          ? 'bg-primary-tint border-primary text-primary shadow-sm'
                          : 'bg-surface border-border-hairline text-on-surface hover:border-primary-border'
                      }`}
                    >
                      <img
                        src={ch.img}
                        alt={ch.name}
                        className="w-11 h-11 rounded-lg object-cover shrink-0 border border-border-hairline"
                      />
                      <div className="min-w-0">
                        <p className="font-label text-label-sm truncate">{ch.name}</p>
                        <p className="text-[11px] text-on-surface-muted truncate">{ch.role}</p>
                      </div>
                    </button>
                  )
                })}
              </div>
            </Field>

            {/* Mic Check & Start CTA */}
            <div className="rounded-xl border border-border-warm bg-surface-canvas p-3.5 flex flex-col gap-2.5">
              <div className="flex items-center justify-between gap-2">
                <h4 className="font-label text-label-md text-on-surface inline-flex items-center gap-1.5">
                  <Icon name="mic" className="text-[18px] text-primary" />
                  {tr('Kiểm tra Micro & Âm thanh', 'Microphone & Audio Check')}
                </h4>
                <Button variant="secondary" size="sm" icon="graphic_eq" loading={testingMic} onClick={handleTestMic}>
                  {micTestedOk ? tr('Micro sẵn sàng ✓', 'Mic Ready ✓') : tr('Thử Micro', 'Test Mic')}
                </Button>
              </div>
              {testingMic && (
                <div className="w-full h-2 rounded-full bg-surface-subtle overflow-hidden">
                  <div className="h-full bg-primary transition-all duration-75" style={{ width: `${testLevel}%` }} />
                </div>
              )}
              <Button full icon="play_arrow" loading={isStarting} onClick={handleStartSession}>
                {tr('Vào phòng phỏng vấn AI', 'Enter AI Interview Room')}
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
