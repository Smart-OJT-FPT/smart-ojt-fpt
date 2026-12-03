import { MutableRefObject, useEffect, useRef, useState } from 'react'
import { InterviewGender } from './api'
import { AvatarState, Interviewer3DStage } from './Interviewer3DStage'

/**
 * Unified Interviewer Stage:
 * - Uses Simli WebRTC Photorealistic Avatar when VITE_SIMLI_API_KEY is configured and connects cleanly.
 * - Automatically falls back to the zero-latency WebGL 3D Interviewer Stage (Three.js) otherwise.
 */
export function InterviewerAvatarStage({
  state,
  gender = 'female',
  amplitudeRef,
  onRegisterSimliSender,
}: {
  state: AvatarState
  gender?: InterviewGender
  amplitudeRef: MutableRefObject<number>
  onRegisterSimliSender?: (sender: ((pcm16k: Uint8Array) => void) | null) => void
}) {
  const simliKey = import.meta.env.VITE_SIMLI_API_KEY as string | undefined
  const simliFaceId = (import.meta.env.VITE_SIMLI_FACE_ID as string | undefined) || 'tmp9i8bbq7c'
  const [simliReady, setSimliReady] = useState(false)
  const [simliFailed, setSimliFailed] = useState(false)
  const [videoFailed, setVideoFailed] = useState(false)
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)
  const noiVideoRef = useRef<HTMLVideoElement | null>(null)
  const ngheVideoRef = useRef<HTMLVideoElement | null>(null)

  const isSpeaking = state === 'speaking'
  const useCharacterVideo = !videoFailed && (!simliKey || simliFailed)
  const videoSources =
    gender === 'male'
      ? { noi: '/videos/hr-hoang-nam-noi.mp4', nghe: '/videos/hr-hoang-nam-nghe.mp4' }
      : { noi: '/videos/hr-minh-anh-noi.mp4', nghe: '/videos/hr-minh-anh-nghe.mp4' }

  useEffect(() => {
    setVideoFailed(false)
  }, [gender])

  useEffect(() => {
    if (!useCharacterVideo) return
    const noi = noiVideoRef.current
    const nghe = ngheVideoRef.current
    if (!noi || !nghe) return

    if (isSpeaking) {
      nghe.pause()
      if (noi.paused) {
        noi.currentTime = 0
      }
      noi.play().catch(() => {})
    } else {
      noi.pause()
      noi.currentTime = 0
      nghe.play().catch(() => {})
    }
  }, [isSpeaking, useCharacterVideo, gender])

  useEffect(() => {
    if (!simliKey || simliFailed) {
      onRegisterSimliSender?.(null)
      return
    }

    let cancelled = false
    let client: { close?: () => void; sendAudioData?: (pcm: Uint8Array) => void } | null = null

    async function initSimli() {
      try {
        const mod = (await import('simli-client')) as any
        const SimliClient = mod.SimliClient ?? mod.default
        if (!SimliClient || !videoRef.current || !audioRef.current) {
          throw new Error('SimliClient unavailable')
        }
        client = new SimliClient()
        ;(client as any).Initialize({
          apiKey: simliKey,
          faceID: simliFaceId,
          handleSilence: true,
          videoRef: videoRef.current,
          audioRef: audioRef.current,
        })
        await (client as any).start()
        if (cancelled) {
          client?.close?.()
          return
        }
        setSimliReady(true)
        onRegisterSimliSender?.((pcm) => {
          try {
            client?.sendAudioData?.(pcm)
          } catch {
            // ignore transient send error
          }
        })
      } catch {
        if (!cancelled) {
          setSimliFailed(true)
          onRegisterSimliSender?.(null)
        }
      }
    }

    initSimli()
    return () => {
      cancelled = true
      onRegisterSimliSender?.(null)
      try {
        client?.close?.()
      } catch {
        // ignore
      }
    }
  }, [simliKey, simliFaceId, simliFailed, onRegisterSimliSender])

  if (simliKey && !simliFailed) {
    return (
      <div className="relative w-full h-full min-h-[340px] rounded-xl overflow-hidden bg-slate-900">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          className={`w-full h-full object-cover transition-opacity duration-300 ${simliReady ? 'opacity-100' : 'opacity-0'}`}
        />
        <audio ref={audioRef} autoPlay />
        {!simliReady && (
          <div className="absolute inset-0">
            <Interviewer3DStage state={state} gender={gender} amplitudeRef={amplitudeRef} />
          </div>
        )}
      </div>
    )
  }

  if (useCharacterVideo) {
    const ringClass =
      state === 'speaking'
        ? 'ring-2 ring-orange-500/80'
        : state === 'listening'
          ? 'ring-2 ring-sky-400/80'
          : state === 'thinking'
            ? 'ring-2 ring-amber-400/70'
            : ''

    const handleLoopFallback = (e: React.SyntheticEvent<HTMLVideoElement>) => {
      const v = e.currentTarget
      v.currentTime = 0
      v.play().catch(() => {})
    }

    return (
      <div
        key={gender}
        className={`relative w-full h-full min-h-[340px] rounded-xl overflow-hidden bg-slate-900 transition-shadow duration-300 ${ringClass}`}
      >
        <video
          ref={ngheVideoRef}
          src={videoSources.nghe}
          autoPlay={!isSpeaking}
          loop
          muted
          playsInline
          preload="auto"
          onEnded={handleLoopFallback}
          onError={() => setVideoFailed(true)}
          className={`absolute inset-0 w-full h-full object-cover transition-opacity duration-300 ${
            isSpeaking ? 'opacity-0 pointer-events-none' : 'opacity-100'
          }`}
        />
        <video
          ref={noiVideoRef}
          src={videoSources.noi}
          autoPlay={isSpeaking}
          loop
          muted
          playsInline
          preload="auto"
          onEnded={handleLoopFallback}
          onError={() => setVideoFailed(true)}
          className={`absolute inset-0 w-full h-full object-cover transition-opacity duration-300 ${
            isSpeaking ? 'opacity-100' : 'opacity-0 pointer-events-none'
          }`}
        />
      </div>
    )
  }

  return <Interviewer3DStage state={state} gender={gender} amplitudeRef={amplitudeRef} />
}
