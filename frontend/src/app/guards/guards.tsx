import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../auth'
import { homeOf, Role } from '../../lib/api'

/** /login, /register-organization: đã đăng nhập thì về trang chủ theo vai trò. */
export function PublicOnly() {
  const { user } = useAuth()
  if (user) return <Navigate to={user.isPasswordChangeRequired ? '/change-password' : homeOf(user.role)} replace />
  return <Outlet />
}

/** Mọi tài khoản đã đăng nhập; isPasswordChangeRequired → ép /change-password (BR-AUTH-012). */
export function RequireAuth() {
  const { user } = useAuth(); const loc = useLocation()
  if (!user) return <Navigate to="/login" replace state={{ from: loc.pathname }} />
  if (user.isPasswordChangeRequired && loc.pathname !== '/change-password') return <Navigate to="/change-password" replace />
  return <Outlet />
}

export function RequireRole({ roles }: { roles: Role[] }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (!roles.includes(user.role)) return <Navigate to={homeOf(user.role)} replace />
  return <Outlet />
}
