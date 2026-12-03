import { createContext, ReactNode, useCallback, useContext, useState } from 'react'
import { get, post, session, SessionUser } from '../lib/api'

interface Ctx {
  user: SessionUser | null
  loginGoogle: (idToken: string) => Promise<{ user?: SessionUser; registrationRequired?: boolean }>
  loginFeid: (username: string, password: string) => Promise<SessionUser>
  devLogin: (email: string) => Promise<SessionUser>
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>
  logout: () => Promise<void>
}
const AuthCtx = createContext<Ctx>(null as never)
export const useAuth = () => useContext(AuthCtx)

interface LoginData { accessToken: string; refreshToken: string; user: SessionUser; registrationRequired?: boolean }

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<SessionUser | null>(session.user)
  const apply = useCallback((d: LoginData) => {
    session.set(d.accessToken, d.refreshToken, d.user); setUser(d.user); return d.user
  }, [])

  const value: Ctx = {
    user,
    async loginGoogle(idToken) {
      const d = await post<LoginData>('/auth/google', { idToken })
      if (d.registrationRequired || !d.accessToken) return { registrationRequired: true }
      return { user: apply({ ...d, user: { ...d.user, loginMethod: 'google' } }) }
    },
    async loginFeid(username, password) { const d = await post<LoginData>('/auth/feid/login', { username, password }); return apply({ ...d, user: { ...d.user, loginMethod: 'password' } }) },
    async devLogin(email) { return apply(await post<LoginData>('/auth/dev-login', { email })) },
    async changePassword(currentPassword, newPassword) {
      const d = await post<{ accessToken: string; refreshToken: string }>('/auth/change-password', { currentPassword, newPassword })
      session.set(d.accessToken, d.refreshToken)
      const me = await get<SessionUser>('/auth/me')
      const u = { ...(session.user as SessionUser), ...me, isPasswordChangeRequired: false }
      session.setUser(u); setUser(u)
    },
    async logout() {
      try { await post('/auth/logout', { refreshToken: session.refresh }) } catch { /* bỏ qua */ }
      session.clear(); setUser(null)
    },
  }
  return <AuthCtx.Provider value={value}>{children}</AuthCtx.Provider>
}
