import { ReactNode } from 'react'
import { useMutation, useQueryClient, UseQueryResult } from '@tanstack/react-query'
import { Skeleton, ErrorBox } from '../components/ui'
import { handleError } from './api'
import { toast } from './toast'

/** Hiển thị trạng thái tải / lỗi của một query; render children khi có data. */
export function Async<T>({ q, children, rows }: { q: UseQueryResult<T>; children: (d: T) => ReactNode; rows?: number }) {
  if (q.isLoading) return <Skeleton rows={rows} />
  if (q.isError) return <ErrorBox onRetry={() => q.refetch()} />
  return <>{children(q.data as T)}</>
}

/** Mutation + toast thành công + invalidate; lỗi theo bảng hành vi chuẩn. */
export function useAct<V = void, R = unknown>(fn: (v: V) => Promise<R>, opts: { ok?: string; invalidate?: string[][]; onDone?: (r: R) => void; onError?: (e: unknown) => void } = {}) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: fn,
    onSuccess: (r) => { if (opts.ok) toast.success(opts.ok); opts.invalidate?.forEach((k) => qc.invalidateQueries({ queryKey: k })); opts.onDone?.(r) },
    onError: (e) => { const er = handleError(e); opts.onError?.(e); if (er.statusCode === 400 || er.statusCode === 422) toast.error(er.message) },
  })
}
