type Kind = 'success' | 'error' | 'warning' | 'info'
export type ToastMsg = { id: number; kind: Kind; text: string }
type Listener = (t: ToastMsg) => void
const listeners = new Set<Listener>()
let seq = 1
export const toast = {
  on(l: Listener) { listeners.add(l); return () => { listeners.delete(l) } },
  show(kind: Kind, text: string) { const t = { id: seq++, kind, text }; listeners.forEach((l) => l(t)) },
  success: (t: string) => toast.show('success', t),
  error: (t: string) => toast.show('error', t),
  warning: (t: string) => toast.show('warning', t),
  info: (t: string) => toast.show('info', t),
}
