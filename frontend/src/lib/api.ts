import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { toast } from './toast'
import { trStatic } from './i18n'

const BASE = import.meta.env.VITE_API_URL ?? '/api/v1'
const K = { access: 'smartojt.access', refresh: 'smartojt.refresh', user: 'smartojt.user' }

export type Role = 'STUDENT' | 'RECRUITER' | 'ADMIN'
export interface SessionUser {
  accountId: number; email: string; displayName: string; role: Role; status?: string
  organizationId?: number | null; isPasswordChangeRequired: boolean
  loginMethod?: 'password' | 'google'
}
export interface ApiError { statusCode: number; errorCode?: string; message: string; details?: { field?: string; message?: string }[]; correlationId?: string }

export const session = {
  get access() { return localStorage.getItem(K.access) },
  get refresh() { return localStorage.getItem(K.refresh) },
  get user(): SessionUser | null { const s = localStorage.getItem(K.user); return s ? JSON.parse(s) : null },
  set(access: string, refresh: string, user?: SessionUser) {
    localStorage.setItem(K.access, access); localStorage.setItem(K.refresh, refresh)
    if (user) localStorage.setItem(K.user, JSON.stringify(user))
  },
  setUser(user: SessionUser) { localStorage.setItem(K.user, JSON.stringify(user)) },
  clear() { Object.values(K).forEach((k) => localStorage.removeItem(k)) },
}

export const http = axios.create({ baseURL: BASE, timeout: 60000 })

http.interceptors.request.use((cfg) => {
  if (session.access) cfg.headers.Authorization = `Bearer ${session.access}`
  return cfg
})

let refreshing: Promise<string | null> | null = null
async function doRefresh(): Promise<string | null> {
  const rt = session.refresh
  if (!rt) return null
  try {
    const r = await axios.post(`${BASE}/auth/refresh`, { refreshToken: rt })
    const d = r.data.data
    session.set(d.accessToken, d.refreshToken)
    return d.accessToken
  } catch { return null }
}

function goto(path: string) { if (location.pathname !== path) location.assign(path) }

http.interceptors.response.use(
  (r) => r,
  async (err: AxiosError<ApiError>) => {
    const cfg = err.config as (InternalAxiosRequestConfig & { _retried?: boolean }) | undefined
    const status = err.response?.status
    const code = err.response?.data?.errorCode
    const isAuthCall = cfg?.url?.includes('/auth/')

    // 401: refresh đúng 1 lần, vẫn lỗi thì xóa phiên → /login
    if (status === 401 && cfg && !cfg._retried && !isAuthCall) {
      cfg._retried = true
      refreshing ??= doRefresh().finally(() => { refreshing = null })
      const token = await refreshing
      if (token) { cfg.headers.Authorization = `Bearer ${token}`; return http(cfg) }
      session.clear(); goto('/login')
    }
    // 403 ERR_AUTH_PASSWORD_CHANGE_REQUIRED → ép đổi mật khẩu
    if (status === 403 && code === 'ERR_AUTH_PASSWORD_CHANGE_REQUIRED') {
      const u = session.user; if (u) session.setUser({ ...u, isPasswordChangeRequired: true })
      goto('/change-password')
    }
    return Promise.reject(err)
  },
)

export function apiError(e: unknown): ApiError {
  const ae = e as AxiosError<ApiError>
  if (ae?.response?.data?.message) return { ...ae.response.data, statusCode: ae.response.status }
  if (ae?.response) return { statusCode: ae.response.status, message: trStatic('Lỗi hệ thống, vui lòng thử lại', 'System error, please try again') }
  return { statusCode: 0, message: trStatic('Không kết nối được máy chủ', 'Unable to connect to server') }
}

/** Hành vi chuẩn theo mã lỗi (docs/09 §1.1) cho các lỗi không có UI riêng. */
export function handleError(e: unknown) {
  const er = apiError(e)
  const s = er.statusCode
  if (s === 400 || s === 422 && er.errorCode === 'ERR_VALIDATION') return er // form tự hiển thị details[]
  if (s === 401 || er.errorCode === 'ERR_AUTH_PASSWORD_CHANGE_REQUIRED') return er
  if (s === 429) toast.warning(er.message || trStatic('Bạn thao tác quá nhanh', 'Too many requests'))
  else if (s === 0 || s >= 500) { toast.error(s === 503 || s === 502 ? trStatic('Dịch vụ tạm gián đoạn', 'Service temporarily unavailable') : trStatic('Lỗi hệ thống, vui lòng thử lại', 'System error, please try again')); if (er.correlationId) console.error('correlationId', er.correlationId) }
  else if (s === 404) toast.error(trStatic('Không tìm thấy', 'Not found'))
  else toast.error(er.message)
  return er
}

/** Bóc envelope { statusCode, message, data }. */
export async function get<T>(url: string, params?: Record<string, unknown>): Promise<T> {
  const r = await http.get(url, { params }); return r.data.data as T
}
export async function post<T>(url: string, body?: unknown): Promise<T> { const r = await http.post(url, body); return r.data.data as T }
export async function put<T>(url: string, body?: unknown): Promise<T> { const r = await http.put(url, body); return r.data.data as T }
export async function patch<T>(url: string, body?: unknown): Promise<T> { const r = await http.patch(url, body); return r.data.data as T }
export async function del<T>(url: string): Promise<T> { const r = await http.delete(url); return r.data.data as T }

export interface Paged<T> { items: T[]; page: number; pageSize: number; totalItems: number; totalPages: number }
/** Một số endpoint trả mảng trần, một số trả Paged. */
export function itemsOf<T>(d: Paged<T> | T[] | undefined): T[] { return !d ? [] : Array.isArray(d) ? d : d.items ?? [] }

export const homeOf = (role: Role) => (role === 'STUDENT' ? '/student' : role === 'RECRUITER' ? '/recruiter/postings' : '/admin')
