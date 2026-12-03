import { useCallback, useEffect, useRef, useState } from 'react'

export const MAX_RECORD_SECONDS = 90
const MIN_RECORD_MS = 1200
const SILENCE_AUTO_STOP_MS = 1800
const SPEECH_THRESHOLD = 14
const SILENCE_THRESHOLD = 9

export function useVoiceRecorder(onAutoStop?: (blob: Blob) => void) {
  const [isRecording, setIsRecording] = useState(false)
  const [elapsedSec, setElapsedSec] = useState(0)
  const [levels, setLevels] = useState<number[]>(() => new Array(16).fill(8))
  const [micError, setMicError] = useState<string | null>(null)

  const mediaRecRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const startedAtRef = useRef<number>(0)
  const rafRef = useRef<number | null>(null)
  const timerRef = useRef<number | null>(null)
  const audioCtxRef = useRef<AudioContext | null>(null)
  const onAutoStopRef = useRef(onAutoStop)
  onAutoStopRef.current = onAutoStop

  const cleanup = useCallback(() => {
    if (rafRef.current) cancelAnimationFrame(rafRef.current)
    if (timerRef.current) window.clearInterval(timerRef.current)
    rafRef.current = null
    timerRef.current = null
    streamRef.current?.getTracks().forEach((t) => t.stop())
    streamRef.current = null
    audioCtxRef.current?.close().catch(() => {})
    audioCtxRef.current = null
    setLevels(new Array(16).fill(8))
  }, [])

  useEffect(() => () => cleanup(), [cleanup])

  const startRecording = useCallback(async () => {
    setMicError(null)
    if (!navigator.mediaDevices?.getUserMedia) {
      setMicError('Trình duyệt không hỗ trợ thu âm Microphone.')
      return false
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      })
      streamRef.current = stream

      const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
        ? 'audio/webm;codecs=opus'
        : MediaRecorder.isTypeSupported('audio/webm')
          ? 'audio/webm'
          : 'audio/mp4'

      const rec = new MediaRecorder(stream, { mimeType })
      mediaRecRef.current = rec
      chunksRef.current = []
      startedAtRef.current = Date.now()
      setElapsedSec(0)

      rec.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunksRef.current.push(e.data)
      }

      // Live waveform analyser
      const ctx = new AudioContext()
      audioCtxRef.current = ctx
      const src = ctx.createMediaStreamSource(stream)
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 64
      src.connect(analyser)
      const buf = new Uint8Array(analyser.frequencyBinCount)
      let hasSpoken = false
      let silenceSince: number | null = null

      const tickWave = () => {
        analyser.getByteFrequencyData(buf)
        const bars = Array.from({ length: 16 }, (_, idx) => {
          const v = buf[idx % buf.length] ?? 0
          return Math.max(8, Math.min(100, Math.round((v / 255) * 100)))
        })
        setLevels(bars)

        // Auto-VAD: detect end of speech after user has spoken
        const avg = bars.reduce((a, b) => a + b, 0) / bars.length
        const now = Date.now()
        if (avg >= SPEECH_THRESHOLD) {
          hasSpoken = true
          silenceSince = null
        } else if (hasSpoken && avg <= SILENCE_THRESHOLD && now - startedAtRef.current >= MIN_RECORD_MS) {
          if (silenceSince === null) {
            silenceSince = now
          } else if (now - silenceSince >= SILENCE_AUTO_STOP_MS && mediaRecRef.current?.state === 'recording') {
            mediaRecRef.current.stop()
            return
          }
        }

        rafRef.current = requestAnimationFrame(tickWave)
      }
      rafRef.current = requestAnimationFrame(tickWave)

      timerRef.current = window.setInterval(() => {
        const sec = Math.floor((Date.now() - startedAtRef.current) / 1000)
        setElapsedSec(sec)
        if (sec >= MAX_RECORD_SECONDS && mediaRecRef.current?.state === 'recording') {
          mediaRecRef.current.stop()
        }
      }, 250)

      rec.onstop = () => {
        const elapsed = Date.now() - startedAtRef.current
        const blob = new Blob(chunksRef.current, { type: rec.mimeType || 'audio/webm' })
        setIsRecording(false)
        cleanup()
        if (elapsed >= MIN_RECORD_MS && blob.size > 0) {
          onAutoStopRef.current?.(blob)
        }
      }

      rec.start(250)
      setIsRecording(true)
      return true
    } catch {
      setMicError('Không thể truy cập Microphone. Vui lòng cấp quyền Micro trên trình duyệt.')
      cleanup()
      return false
    }
  }, [cleanup])

  const stopRecording = useCallback((): Promise<Blob | null> => {
    return new Promise((resolve) => {
      const rec = mediaRecRef.current
      if (!rec || rec.state !== 'recording') {
        resolve(null)
        return
      }
      const elapsed = Date.now() - startedAtRef.current
      rec.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: rec.mimeType || 'audio/webm' })
        setIsRecording(false)
        cleanup()
        if (elapsed < MIN_RECORD_MS || blob.size === 0) {
          setMicError('Câu trả lời quá ngắn (tối thiểu 1.5 giây).')
          resolve(null)
          return
        }
        resolve(blob)
      }
      rec.stop()
    })
  }, [cleanup])

  return {
    isRecording,
    elapsedSec,
    levels,
    micError,
    setMicError,
    startRecording,
    stopRecording,
  }
}
