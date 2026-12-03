import { MutableRefObject, useEffect, useRef } from 'react'
import * as THREE from 'three'
import { InterviewGender } from './api'

export type AvatarState = 'idle' | 'speaking' | 'listening' | 'thinking'

const VERTEX_SHADER = `
  varying vec2 vUv;
  uniform float uTime;
  uniform float uMouthOpen;
  uniform float uStateMode; // 0=idle, 1=speaking, 2=listening, 3=thinking

  void main() {
    vUv = uv;
    vec3 pos = position;

    // Subtle 3D breathing & speaking depth wave on upper body/head area
    float headWeight = smoothstep(0.15, 0.75, uv.y);
    float breath = sin(uTime * 1.8) * 0.012 * headWeight;
    float speakPush = uMouthOpen * 0.018 * headWeight;
    pos.z += breath + speakPush;

    gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
  }
`

const FRAGMENT_SHADER = `
  uniform sampler2D uTexture;
  uniform float uMouthOpen;
  uniform float uBlink;
  uniform vec2 uMouthCenter;
  uniform vec2 uLeftEye;
  uniform vec2 uRightEye;
  varying vec2 vUv;

  void main() {
    vec2 uv = vUv;

    // Calibrated coordinates per avatar (WebGL UV: y=0 bottom, y=1 top)
    vec2 mouthCenter = uMouthCenter;
    vec2 mouthRadius = vec2(0.036, 0.024);

    vec2 dMouth = (uv - mouthCenter) / mouthRadius;
    float mouthDist = length(dMouth);

    // Pull lower lip & chin downward smoothly when speaking
    if (uv.y < mouthCenter.y + 0.005) {
      float lowerInfluence = exp(-dot(dMouth * vec2(1.0, 0.75), dMouth * vec2(1.0, 0.75)) * 1.9);
      uv.y += uMouthOpen * 0.014 * lowerInfluence;
    }

    // Subtle upper lip lift
    if (uv.y >= mouthCenter.y) {
      float upperInfluence = exp(-dot(dMouth * vec2(1.1, 1.4), dMouth * vec2(1.1, 1.4)) * 2.6);
      uv.y -= uMouthOpen * 0.003 * upperInfluence;
    }

    // Natural eye blink around both eyes
    vec2 leftEye = uLeftEye;
    vec2 rightEye = uRightEye;
    vec2 eyeRad = vec2(0.022, 0.012);
    float lDist = length((uv - leftEye) / eyeRad);
    float rDist = length((uv - rightEye) / eyeRad);
    if (uBlink > 0.01) {
      if (lDist < 1.3) {
        uv.y += (uv.y - leftEye.y) * uBlink * 0.55 * (1.0 - lDist / 1.3);
      }
      if (rDist < 1.3) {
        uv.y += (uv.y - rightEye.y) * uBlink * 0.55 * (1.0 - rDist / 1.3);
      }
    }

    vec4 texColor = texture2D(uTexture, clamp(uv, 0.001, 0.999));

    // Subtle inner mouth cavity shadow when mouth opens
    float cavityMask = exp(-dot(dMouth * vec2(1.25, 2.2), dMouth * vec2(1.25, 2.2)) * 2.4);
    float shadowStrength = clamp(uMouthOpen * 0.55 * cavityMask, 0.0, 0.5);
    texColor.rgb = mix(texColor.rgb, texColor.rgb * vec3(0.32, 0.16, 0.16), shadowStrength);

    gl_FragColor = texColor;
  }
`

export function Interviewer3DStage({
  state,
  gender = 'female',
  amplitudeRef,
}: {
  state: AvatarState
  gender?: InterviewGender
  amplitudeRef: MutableRefObject<number>
}) {
  const containerRef = useRef<HTMLDivElement | null>(null)
  const stateRef = useRef<AvatarState>(state)
  stateRef.current = state

  useEffect(() => {
    const el = containerRef.current
    if (!el) return

    const width = el.clientWidth || 640
    const height = el.clientHeight || 400

    const scene = new THREE.Scene()
    scene.background = new THREE.Color('#0f172a')

    const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 20)
    camera.position.set(0, 0, 2.35)

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
    renderer.setSize(width, height)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
    el.appendChild(renderer.domElement)

    const isMale = gender === 'male'
    const texture = new THREE.TextureLoader().load(isMale ? '/interviewer-male.jpg' : '/interviewer-fpt.jpg')
    texture.colorSpace = THREE.SRGBColorSpace
    texture.minFilter = THREE.LinearFilter
    texture.magFilter = THREE.LinearFilter

    const uniforms = {
      uTexture: { value: texture },
      uTime: { value: 0 },
      uMouthOpen: { value: 0 },
      uBlink: { value: 0 },
      uStateMode: { value: 0 },
      uMouthCenter: { value: isMale ? new THREE.Vector2(0.562, 0.588) : new THREE.Vector2(0.528, 0.536) },
      uLeftEye: { value: isMale ? new THREE.Vector2(0.532, 0.675) : new THREE.Vector2(0.492, 0.625) },
      uRightEye: { value: isMale ? new THREE.Vector2(0.592, 0.675) : new THREE.Vector2(0.558, 0.625) },
    }

    // 4:3 aspect plane matching /interviewer-fpt.jpg
    const planeGeo = new THREE.PlaneGeometry(2.05, 1.54, 32, 32)
    const planeMat = new THREE.ShaderMaterial({
      uniforms,
      vertexShader: VERTEX_SHADER,
      fragmentShader: FRAGMENT_SHADER,
    })
    const stageMesh = new THREE.Mesh(planeGeo, planeMat)
    scene.add(stageMesh)

    // Mouse parallax for 3D depth feel
    let targetMouseX = 0
    let targetMouseY = 0
    const onPointerMove = (e: PointerEvent) => {
      const rect = el.getBoundingClientRect()
      const nx = ((e.clientX - rect.left) / Math.max(1, rect.width)) * 2 - 1
      const ny = ((e.clientY - rect.top) / Math.max(1, rect.height)) * 2 - 1
      targetMouseX = nx * 0.06
      targetMouseY = -ny * 0.04
    }
    el.addEventListener('pointermove', onPointerMove)

    const onResize = () => {
      if (!el) return
      const w = el.clientWidth || 640
      const h = el.clientHeight || 400
      camera.aspect = w / h
      camera.updateProjectionMatrix()
      renderer.setSize(w, h)
    }
    const ro = new ResizeObserver(onResize)
    ro.observe(el)

    let rafId = 0
    let smoothAmp = 0
    let smoothRotX = 0
    let smoothRotY = 0
    const clock = new THREE.Clock()

    const animate = () => {
      rafId = requestAnimationFrame(animate)
      const t = clock.getElapsedTime()
      const curState = stateRef.current

      uniforms.uTime.value = t

      // Real-time lip-sync from TTS AudioContext AnalyserNode
      const targetAmp = curState === 'speaking' ? amplitudeRef.current : 0
      smoothAmp += (targetAmp - smoothAmp) * 0.42
      uniforms.uMouthOpen.value = Math.min(1, smoothAmp * 1.35)

      // Natural eye blink every ~3.8s
      const blinkCycle = t % 3.8
      uniforms.uBlink.value = blinkCycle > 3.66 ? Math.sin(((blinkCycle - 3.66) / 0.14) * Math.PI) : 0

      // 3D Camera / Stage motion by conversation state
      let desiredRotX = targetMouseY
      let desiredRotY = targetMouseX
      let desiredZ = 2.35

      if (curState === 'speaking') {
        uniforms.uStateMode.value = 1
        desiredRotX += Math.sin(t * 2.8) * 0.018
        desiredRotY += Math.sin(t * 1.3) * 0.025
        desiredZ = 2.27 // subtle zoom in when interviewer asks
      } else if (curState === 'listening') {
        uniforms.uStateMode.value = 2
        desiredRotX += 0.015 + Math.sin(t * 2.0) * 0.012 // attentive nod
        desiredRotY += 0.02
        desiredZ = 2.34
      } else if (curState === 'thinking') {
        uniforms.uStateMode.value = 3
        desiredRotY += Math.sin(t * 1.4) * 0.03
        desiredZ = 2.36
      } else {
        uniforms.uStateMode.value = 0
        desiredRotX += Math.sin(t * 1.1) * 0.008
        desiredRotY += Math.sin(t * 0.7) * 0.012
      }

      smoothRotX += (desiredRotX - smoothRotX) * 0.08
      smoothRotY += (desiredRotY - smoothRotY) * 0.08
      stageMesh.rotation.x = smoothRotX
      stageMesh.rotation.y = smoothRotY
      camera.position.z += (desiredZ - camera.position.z) * 0.06

      renderer.render(scene, camera)
    }
    animate()

    return () => {
      cancelAnimationFrame(rafId)
      el.removeEventListener('pointermove', onPointerMove)
      ro.disconnect()
      planeGeo.dispose()
      planeMat.dispose()
      texture.dispose()
      renderer.dispose()
      if (renderer.domElement.parentNode === el) {
        el.removeChild(renderer.domElement)
      }
    }
  }, [amplitudeRef, gender])

  const ringClass =
    state === 'speaking'
      ? 'ring-2 ring-orange-500/80'
      : state === 'listening'
        ? 'ring-2 ring-sky-400/80'
        : state === 'thinking'
          ? 'ring-2 ring-purple-400/70'
          : 'ring-1 ring-white/10'

  return (
    <div
      ref={containerRef}
      className={`w-full h-full min-h-[360px] rounded-xl overflow-hidden bg-slate-900 transition-shadow duration-300 ${ringClass}`}
    />
  )
}
