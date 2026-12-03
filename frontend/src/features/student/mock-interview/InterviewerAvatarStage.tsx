import { MutableRefObject, useEffect, useRef, useState } from 'react'
import { AvatarState, Interviewer3DStage } from './Interviewer3DStage'

/**
 * Unified Interviewer Stage:
 * - Uses Simli WebRTC Photorealistic Avatar when VITE_SIMLI_API_KEY is configured and connects cleanly.
 * - Automatically falls back to the zero-latency WebGL 3D Interviewer Stage (Three.js) otherwise.
 */
export function InterviewerAvatarStage({
  state,
  amplitudeRef,
  onRegisterSimliSender,
}: {
  state: AvatarState
  amplitudeRef: MutableRefObject<number>
  onRegisterSimliSender?: (sender: ((pcm16k: Uint8Array) => void) | null) => void
}) {
  const simliKey = import.meta.env.VITE_SIMLI_API_KEY as string | undefined
  const simliFaceId = (import.meta.env.VITE_SIMLI_FACE_ID as string | undefined) || 'tmp9i8bbq7c'
  const [simliReady, setSimliReady] = useState(false)
  const [simliFailed, setSimliFailed] = useState(false)
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)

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
            <Interviewer3DStage state={state} amplitudeRef={amplitudeRef} />
          </div>
        )}
      </div>
    )
  }

  return <Interviewer3DStage state={state} amplitudeRef={amplitudeRef} />
}
