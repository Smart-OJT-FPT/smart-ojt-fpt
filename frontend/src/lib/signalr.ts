import { useEffect, useState } from 'react'
import { HubConnection, HubConnectionBuilder, HubConnectionState, LogLevel } from '@microsoft/signalr'
import { useQueryClient } from '@tanstack/react-query'
import { session } from './api'
import { toast } from './toast'

const HUB_URL = `${(import.meta.env.VITE_API_URL ?? '/api/v1').replace(/\/$/, '')}/hubs/notifications`
// Tên sự kiện server có thể đẩy (FN-NOTI-03); mọi sự kiện đều làm mới danh sách thông báo.
const EVENTS = ['notification', 'Notification', 'ReceiveNotification', 'notificationCreated']

/**
 * Nối SignalR cho chuông thông báo (FN-NOTI-03). Token đi qua query access_token.
 * Trả về `connected`; khi false, UI tự quay về polling.
 */
export function useNotificationHub(enabled: boolean) {
  const qc = useQueryClient()
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    if (!enabled || !session.access) return
    let stopped = false
    const conn: HubConnection = new HubConnectionBuilder()
      .withUrl(HUB_URL, { accessTokenFactory: () => session.access ?? '' })
      .withAutomaticReconnect([0, 2000, 5000, 15000, 30000])
      .configureLogging(LogLevel.None)
      .build()

    const refresh = () => { qc.invalidateQueries({ queryKey: ['notif-count'] }); qc.invalidateQueries({ queryKey: ['notifs'] }) }
    EVENTS.forEach((ev) => conn.on(ev, (p?: { titleText?: string }) => { refresh(); if (p?.titleText) toast.info(p.titleText) }))
    conn.onreconnecting(() => setConnected(false))
    conn.onreconnected(() => { setConnected(true); refresh() })
    conn.onclose(() => setConnected(false))

    conn.start().then(() => { if (!stopped) setConnected(conn.state === HubConnectionState.Connected) }).catch(() => setConnected(false))
    return () => { stopped = true; setConnected(false); conn.stop().catch(() => undefined) }
  }, [enabled, qc])

  return connected
}
