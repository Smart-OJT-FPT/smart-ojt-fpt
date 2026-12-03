import { useCallback, useEffect, useRef, useState } from 'react'

/** Downsample decoded Float32 AudioBuffer to 16kHz Int16 PCM for Simli WebRTC lip-sync. */
function toPcm16k(buffer: AudioBuffer): Uint8Array {
  const targetRate = 16000
  const channel = buffer.getChannelData(0)
  const ratio = buffer.sampleRate / targetRate
  const newLength = Math.floor(channel.length / ratio)
  const pcm = new Int16Array(newLength)
  for (let i = 0; i < newLength; i++) {
    const srcIdx = Math.min(channel.length - 1, Math.floor(i * ratio))
    const s = Math.max(-1, Math.min(1, channel[srcIdx]))
    pcm[i] = s < 0 ? s * 0x8000 : s * 0x7fff
  }
  return new Uint8Array(pcm.buffer)
}

export function useAudioPlayer(onPcmReady?: (pcm16k: Uint8Array) => void) {
  const [isAiSpeaking, setIsAiSpeaking] = useState(false)
  const amplitudeRef = useRef<number>(0)
  const ctxRef = useRef<AudioContext | null>(null)
  const sourceRef = useRef<AudioBufferSourceNode | null>(null)
  const rafRef = useRef<number | null>(null)
  const onPcmRef = useRef(onPcmReady)
  onPcmRef.current = onPcmReady

  const stop = useCallback(() => {
    if (rafRef.current) cancelAnimationFrame(rafRef.current)
    rafRef.current = null
    try {
      sourceRef.current?.stop()
    } catch {
      // ignore already stopped
    }
    try {
      window.speechSynthesis?.cancel()
    } catch {
      // ignore
    }
    sourceRef.current = null
    amplitudeRef.current = 0
    setIsAiSpeaking(false)
  }, [])

  useEffect(() => () => {
    stop()
    ctxRef.current?.close().catch(() => {})
  }, [stop])

  const speakWithBrowserFallback = useCallback((text: string, locale: 'vi' | 'en' = 'vi') => {
    if (!text.trim() || typeof window === 'undefined' || !('speechSynthesis' in window)) return
    try {
      window.speechSynthesis.cancel()
      const utt = new SpeechSynthesisUtterance(text)
      utt.lang = locale === 'vi' ? 'vi-VN' : 'en-US'
      utt.rate = 1.08
      const voices = window.speechSynthesis.getVoices()
      const preferred = voices.find((v) => v.lang.toLowerCase().startsWith(locale === 'vi' ? 'vi' : 'en'))
      if (preferred) utt.voice = preferred

      let t = 0
      const anim = () => {
        t += 0.25
        amplitudeRef.current = 0.25 + Math.abs(Math.sin(t)) * 0.55
        rafRef.current = requestAnimationFrame(anim)
      }
      utt.onstart = () => {
        setIsAiSpeaking(true)
        rafRef.current = requestAnimationFrame(anim)
      }
      utt.onend = () => {
        if (rafRef.current) cancelAnimationFrame(rafRef.current)
        rafRef.current = null
        amplitudeRef.current = 0
        setIsAiSpeaking(false)
      }
      utt.onerror = () => {
        if (rafRef.current) cancelAnimationFrame(rafRef.current)
        rafRef.current = null
        amplitudeRef.current = 0
        setIsAiSpeaking(false)
      }
      window.speechSynthesis.speak(utt)
    } catch {
      setIsAiSpeaking(false)
    }
  }, [])

  const playBase64 = useCallback(async (audioBase64: string | null, fallbackText?: string, locale: 'vi' | 'en' = 'vi') => {
    stop()
    if (!audioBase64) {
      if (fallbackText) speakWithBrowserFallback(fallbackText, locale)
      return
    }

    try {
      if (!ctxRef.current || ctxRef.current.state === 'closed') {
        ctxRef.current = new AudioContext()
      }
      const ctx = ctxRef.current
      if (ctx.state === 'suspended') {
        await ctx.resume()
      }

      const bin = atob(audioBase64)
      const bytes = new Uint8Array(bin.length)
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i)

      const decoded = await ctx.decodeAudioData(bytes.buffer.slice(0))

      // If Simli WebRTC is active, stream PCM 16kHz to Simli instead of playing duplicate local audio
      if (onPcmRef.current) {
        onPcmRef.current(toPcm16k(decoded))
      }

      const src = ctx.createBufferSource()
      src.buffer = decoded
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 256
      src.connect(analyser)
      analyser.connect(ctx.destination)
      sourceRef.current = src

      const data = new Uint8Array(analyser.frequencyBinCount)
      const updateAmp = () => {
        analyser.getByteTimeDomainData(data)
        let sum = 0
        for (let i = 0; i < data.length; i++) {
          const v = (data[i] - 128) / 128
          sum += v * v
        }
        const rms = Math.sqrt(sum / data.length)
        amplitudeRef.current = Math.min(1, rms * 3.8)
        rafRef.current = requestAnimationFrame(updateAmp)
      }

      setIsAiSpeaking(true)
      rafRef.current = requestAnimationFrame(updateAmp)

      src.onended = () => {
        if (rafRef.current) cancelAnimationFrame(rafRef.current)
        rafRef.current = null
        amplitudeRef.current = 0
        setIsAiSpeaking(false)
      }
      src.start(0)
    } catch {
      amplitudeRef.current = 0
      setIsAiSpeaking(false)
    }
  }, [stop])

  return {
    isAiSpeaking,
    amplitudeRef,
    playBase64,
    stop,
  }
}
