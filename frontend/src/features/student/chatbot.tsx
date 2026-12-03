import { useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { z } from 'zod'
import { Banner, Button, Icon, Modal, Pill, Skeleton } from '../../components/ui'
import { apiError, get, http, post } from '../../lib/api'
import { toast } from '../../lib/toast'
import { fmtDateTime } from '../../lib/format'
import { useI18n } from '../../lib/i18n'

/* ================= SCR-12 Chatbot OJT (FN-AI-04..07) ================= */
interface Citation { citationOrder: number; knowledgeDocumentId: number; documentTitle: string; sourceName: string; relevanceScore?: number }
interface Msg { messageId: number; senderRole: string; messageText: string; sentAt: string; citations?: Citation[]; feedbackRating?: string | null; isEscalated?: boolean; handlingStatus?: string | null }
interface History { items: Msg[]; totalPages: number }
interface SavedSession { sessionId: number; title: string; pinned: boolean; updatedAt: number }
interface KnowledgeDocDetail {
  documentId: number
  documentTitle: string
  sourceName: string
  documentType: string
  applicableTermCode?: string | null
  viewType: 'pdf' | 'excel' | 'image' | 'text'
  fileName?: string
  hasFile?: boolean
  tableRows?: string[][] | null
  contentText: string
}

const SESSION_KEY = 'smartojt.chatSession'
const SESSIONS_KEY = 'smartojt.chatSessions'

function loadSessions(): SavedSession[] {
  try {
    const raw = localStorage.getItem(SESSIONS_KEY)
    const parsed = raw ? JSON.parse(raw) : []
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}
const PROMPTS = [
  { tag: { vi: 'Thời lượng OJT', en: 'OJT Duration' }, icon: 'timer', color: 'text-on-surface-secondary', title: { vi: 'Thời gian thực tập', en: 'Internship duration' }, q: { vi: 'Kỳ OJT diễn ra trong bao lâu?', en: 'How long does the OJT term last?' } },
  { tag: { vi: 'Đăng ký OJT', en: 'OJT Registration' }, icon: 'calendar_month', color: 'text-on-surface-secondary', title: { vi: 'Mốc đăng ký doanh nghiệp', en: 'Company registration window' }, q: { vi: 'Khi nào sẽ được bắt đầu đăng ký Doanh nghiệp OJT?', en: 'When does OJT company registration open?' } },
  { tag: { vi: 'Điều kiện OJT', en: 'OJT Eligibility' }, icon: 'checklist', color: 'text-on-surface-secondary', title: { vi: 'Điều kiện tham gia thực tập OJT', en: 'OJT eligibility requirements' }, q: { vi: 'Điều kiện tham gia thực tập OJT là gì?', en: 'What are the eligibility requirements to join OJT?' } },
  { tag: { vi: 'Đánh giá & Điểm', en: 'Grading' }, icon: 'verified', color: 'text-on-surface-secondary', title: { vi: 'Cách tính điểm OJT', en: 'OJT grading & GPA' }, q: { vi: 'Điểm OJT có tính vào GPA không?', en: 'Does the OJT grade count toward GPA?' } },
]

export function ChatbotPage() {
  const { tr } = useI18n()
  const qc = useQueryClient()
  const [searchParams, setSearchParams] = useSearchParams()
  const messageSchema = z.string().trim().min(1, tr('Nhập câu hỏi', 'Enter a question')).max(1000, tr('Tối đa 1000 ký tự', 'Maximum 1000 characters'))
  const [sessionId, setSessionId] = useState<number | null>(() => {
    const paramId = Number(searchParams.get('sessionId'))
    return paramId > 0 ? paramId : (Number(localStorage.getItem(SESSION_KEY)) || null)
  })
  const [text, setText] = useState('')
  const [fieldErr, setFieldErr] = useState('')
  const [pending, setPending] = useState<string | null>(null)
  const [banner, setBanner] = useState(false)
  const [cooldown, setCooldown] = useState(0)
  const [collapsed, setCollapsed] = useState(false)
  const [sessions, setSessions] = useState<SavedSession[]>(loadSessions)
  const [viewingSource, setViewingSource] = useState<{ citation: Citation; answerText: string } | null>(null)
  const viewingCitation = viewingSource?.citation ?? null
  const endRef = useRef<HTMLDivElement>(null)
  const matchedRowRef = useRef<HTMLTableRowElement | null>(null)
  const matchedBlockRef = useRef<HTMLDivElement | null>(null)

  const docDetail = useQuery({
    queryKey: ['knowledge-doc-detail', viewingCitation?.knowledgeDocumentId],
    enabled: !!viewingCitation,
    queryFn: () => get<KnowledgeDocDetail>(`/chat/knowledge-documents/${viewingCitation!.knowledgeDocumentId}`),
  })
  const [fileBlobUrl, setFileBlobUrl] = useState<string | null>(null)
  const [fileLoading, setFileLoading] = useState(false)
  const [highlightMeta, setHighlightMeta] = useState<{ page?: number; count?: number } | null>(null)
  const [qhdnOpen, setQhdnOpen] = useState(false)
  const [qhdnText, setQhdnText] = useState('')
  const [qhdnErr, setQhdnErr] = useState('')

  useEffect(() => {
    const doc = docDetail.data
    if (!viewingCitation || !doc?.hasFile || (doc.viewType !== 'pdf' && doc.viewType !== 'image' && doc.viewType !== 'excel')) {
      setFileBlobUrl(null)
      setHighlightMeta(null)
      return
    }
    let revoked = false
    let objectUrl: string | null = null
    setFileLoading(true)
    setHighlightMeta(null)
    const params = doc.viewType === 'pdf' && viewingSource?.answerText
      ? { q: viewingSource.answerText.slice(0, 600) }
      : undefined
    http.get(`/chat/knowledge-documents/${doc.documentId}/file`, { params, responseType: 'blob' })
      .then((res) => {
        if (revoked) return
        objectUrl = URL.createObjectURL(res.data)
        setFileBlobUrl(objectUrl)
        const p = Number(res.headers?.['x-highlight-page'])
        const c = Number(res.headers?.['x-highlight-count'])
        if (p > 0) setHighlightMeta({ page: p, count: c > 0 ? c : undefined })
      })
      .catch(() => { if (!revoked) setFileBlobUrl(null) })
      .finally(() => { if (!revoked) setFileLoading(false) })
    return () => {
      revoked = true
      if (objectUrl) URL.revokeObjectURL(objectUrl)
    }
  }, [viewingCitation, viewingSource?.answerText, docDetail.data?.documentId, docDetail.data?.hasFile, docDetail.data?.viewType])

  useEffect(() => {
    if (!viewingSource || !docDetail.data) return
    const timer = setTimeout(() => {
      matchedRowRef.current?.scrollIntoView({ block: 'center', behavior: 'smooth' })
      matchedBlockRef.current?.scrollIntoView({ block: 'center', behavior: 'smooth' })
    }, 80)
    return () => clearTimeout(timer)
  }, [viewingSource, docDetail.data])

  const persistSessions = (next: SavedSession[] | ((prev: SavedSession[]) => SavedSession[])) => {
    setSessions((prev) => {
      const resolved = typeof next === 'function' ? next(prev) : next
      localStorage.setItem(SESSIONS_KEY, JSON.stringify(resolved))
      return resolved
    })
  }

  const createSession = useMutation({
    mutationFn: () => post<{ sessionId: number }>('/chat/sessions'),
    onSuccess: (d) => { localStorage.setItem(SESSION_KEY, String(d.sessionId)); setSessionId(d.sessionId) },
    onError: (e) => { if (apiError(e).statusCode >= 500) setBanner(true) },
  })
  useEffect(() => {
    const paramId = Number(searchParams.get('sessionId'))
    if (paramId > 0) {
      localStorage.setItem(SESSION_KEY, String(paramId))
      setSessionId(paramId)
      setSearchParams({}, { replace: true })
    }
  }, [searchParams, setSearchParams])
  useEffect(() => { if (!sessionId && !createSession.isPending && !createSession.isError) createSession.mutate() }, [sessionId]) // eslint-disable-line

  const hist = useQuery({
    queryKey: ['chat-history', sessionId], enabled: !!sessionId, retry: false,
    queryFn: () => get<History>(`/chat/sessions/${sessionId}/messages`, { pageSize: 100 }),
  })
  // Phiên không còn dùng được (404 / 403 chéo tenant / 409 đã đóng) → tạo phiên mới
  useEffect(() => {
    if (!hist.isError) return
    const s = apiError(hist.error).statusCode
    if ([403, 404, 409].includes(s)) { localStorage.removeItem(SESSION_KEY); setSessionId(null) }
  }, [hist.isError]) // eslint-disable-line
  useEffect(() => { endRef.current?.scrollIntoView({ block: 'end' }) }, [hist.data, pending])
  useEffect(() => { if (cooldown <= 0) return; const id = setTimeout(() => setCooldown(cooldown - 1), 1000); return () => clearTimeout(id) }, [cooldown])

  const send = useMutation({
    mutationFn: (message: string) => post(`/chat/sessions/${sessionId}/messages`, { message }),
    onSuccess: () => { setBanner(false); qc.invalidateQueries({ queryKey: ['chat-history', sessionId] }) },
    onError: (e, message) => {
      const er = apiError(e)
      setText(message) // giữ nguyên nội dung đã nhập
      if (er.statusCode === 429) { toast.warning(er.message || tr('Bạn đã hết lượt hỏi AI trong ngày', 'Daily AI question limit reached')); setCooldown(30) }
      else if (er.statusCode === 503) setBanner(true)
      else if (er.statusCode === 409) { toast.warning(er.message || tr('Phiên chat đã đóng, đang mở phiên mới', 'Chat session closed, starting a new session')); localStorage.removeItem(SESSION_KEY); setSessionId(null) }
      else if (er.statusCode === 400) setFieldErr(er.details?.[0]?.message ?? er.message)
      else toast.error(er.message)
      qc.invalidateQueries({ queryKey: ['chat-history', sessionId] })
    },
    onSettled: () => setPending(null),
  })

  const escalateDirect = useMutation({
    mutationFn: (message: string) => post(`/chat/sessions/${sessionId}/escalate`, { message }),
    onSuccess: () => {
      setQhdnOpen(false)
      setQhdnText('')
      setQhdnErr('')
      toast.success(tr('Đã gửi câu hỏi trực tiếp tới Phòng QHDN thành công.', 'Your question has been sent to Industry Relations.'))
    },
    onError: (e) => {
      const er = apiError(e)
      setQhdnErr(er.details?.[0]?.message ?? er.message)
    },
  })

  const submitQhdn = () => {
    const r = messageSchema.safeParse(qhdnText)
    if (!r.success) { setQhdnErr(r.error.issues[0].message); return }
    setQhdnErr('')
    escalateDirect.mutate(r.data)
  }

  const submit = (raw: string) => {
    const r = messageSchema.safeParse(raw)
    if (!r.success) { setFieldErr(r.error.issues[0].message); return }
    if (sessionId) {
      persistSessions((prev) => {
        const exists = prev.find((s) => s.sessionId === sessionId)
        if (exists) return prev.map((s) => (s.sessionId === sessionId ? { ...s, updatedAt: Date.now() } : s))
        return [{ sessionId, title: r.data, pinned: false, updatedAt: Date.now() }, ...prev]
      })
    }
    setFieldErr(''); setPending(r.data); setText(''); send.mutate(r.data)
  }
  const busy = send.isPending
  const items = hist.data?.items ?? []

  // Đồng bộ phiên đang mở có tin nhắn vào danh sách lịch sử bên trái
  useEffect(() => {
    if (!sessionId || items.length === 0) return
    const firstQ = items.find((m) => m.senderRole === 'STUDENT')?.messageText
    if (!firstQ) return
    persistSessions((prev) => {
      if (prev.some((s) => s.sessionId === sessionId)) return prev
      return [{ sessionId, title: firstQ, pinned: false, updatedAt: Date.now() }, ...prev]
    })
  }, [sessionId, items.length]) // eslint-disable-line

  const selectSession = (id: number) => {
    localStorage.setItem(SESSION_KEY, String(id))
    setSessionId(id)
    setBanner(false)
    setFieldErr('')
  }
  const togglePin = (id: number) => {
    persistSessions((prev) => prev.map((s) => (s.sessionId === id ? { ...s, pinned: !s.pinned } : s)))
  }
  const deleteSession = (id: number) => {
    persistSessions((prev) => prev.filter((s) => s.sessionId !== id))
    if (sessionId === id) {
      localStorage.removeItem(SESSION_KEY)
      setSessionId(null)
      setBanner(false)
    }
  }

  const pinnedSessions = [...sessions].filter((s) => s.pinned).sort((a, b) => b.updatedAt - a.updatedAt)
  const recentSessions = [...sessions].filter((s) => !s.pinned).sort((a, b) => b.updatedAt - a.updatedAt)
  const resetSession = () => { localStorage.removeItem(SESSION_KEY); setSessionId(null); setBanner(false) }
  const showWelcome = items.length === 0 && !pending
  return (
    <div className="h-[calc(100vh-80px)] overflow-hidden flex">
      <aside aria-label={tr('Lịch sử trò chuyện và hỗ trợ', 'Chat history and support')} className={`hidden md:flex ${collapsed ? 'w-16 items-center px-2 py-gutter-md' : 'w-72 p-gutter-md'} h-full overflow-hidden shrink-0 bg-surface-app border-r border-border-hairline flex-col justify-between gap-gutter-md transition-[width] duration-state-change`}>
        <div className={`flex-1 min-h-0 flex flex-col gap-gutter-md ${collapsed ? 'items-center w-full' : ''}`}>
          <div className={`flex items-center ${collapsed ? 'justify-center' : 'justify-between px-1'}`}>
            {!collapsed && (
              <div className="flex items-center gap-gutter-sm min-w-0">
                <span className="inline-flex items-center justify-center w-8 h-8 rounded bg-fpt-blue text-on-primary shrink-0"><Icon name="auto_awesome" className="text-[18px]" /></span>
                <span className="font-headline text-headline-sm text-on-surface truncate">{tr('Trợ lý OJT', 'OJT Assistant')}</span>
              </div>
            )}
            <button
              type="button"
              onClick={() => setCollapsed((v) => !v)}
              aria-label={collapsed ? tr('Mở rộng thanh bên', 'Expand sidebar') : tr('Thu gọn thanh bên', 'Collapse sidebar')}
              title={collapsed ? tr('Mở rộng thanh bên', 'Expand sidebar') : tr('Thu gọn thanh bên', 'Collapse sidebar')}
              className="inline-flex items-center justify-center w-8 h-8 rounded text-on-surface-secondary hover:bg-surface-subtle hover:text-on-surface transition-colors duration-state-change shrink-0"
            >
              <Icon name={collapsed ? 'chevron_right' : 'chevron_left'} className="text-[20px]" />
            </button>
          </div>
          <button
            type="button"
            onClick={resetSession}
            title={tr('Cuộc trò chuyện mới', 'New conversation')}
            aria-label={tr('Cuộc trò chuyện mới', 'New conversation')}
            className={`${collapsed ? 'w-10 h-10 justify-center px-0' : 'w-full h-10 px-gutter-md gap-gutter-sm'} rounded bg-surface border border-border-steel hover:bg-surface-subtle flex items-center font-label text-label-md text-on-surface-body transition-colors duration-state-change`}
          >
            <Icon name="edit_square" className="text-[18px] text-on-surface-secondary shrink-0" />
            {!collapsed && <span>{tr('Cuộc trò chuyện mới', 'New conversation')}</span>}
          </button>
          {!collapsed && (pinnedSessions.length > 0 || recentSessions.length > 0) && (
            <div className="flex-1 min-h-0 flex flex-col gap-gutter-sm overflow-y-auto pr-0.5">
              {pinnedSessions.length > 0 && (
                <div>
                  <div className="px-1 pb-1"><span className="font-label text-label-sm font-bold text-on-surface uppercase">{tr('Đã ghim', 'Pinned')}</span></div>
                  <nav aria-label={tr('Cuộc trò chuyện đã ghim', 'Pinned conversations')} className="flex flex-col gap-1">
                    {pinnedSessions.map((s) => (
                      <SessionItem key={s.sessionId} s={s} active={s.sessionId === sessionId} onSelect={() => selectSession(s.sessionId)} onTogglePin={() => togglePin(s.sessionId)} onDelete={() => deleteSession(s.sessionId)} />
                    ))}
                  </nav>
                </div>
              )}
              {recentSessions.length > 0 && (
                <div>
                  <div className="px-1 pb-1 pt-gutter-xs"><span className="font-label text-label-sm font-bold text-on-surface uppercase">{tr('Gần đây', 'Recent')}</span></div>
                  <nav aria-label={tr('Lịch sử hội thoại', 'Conversation history')} className="flex flex-col gap-1">
                    {recentSessions.map((s) => (
                      <SessionItem key={s.sessionId} s={s} active={s.sessionId === sessionId} onSelect={() => selectSession(s.sessionId)} onTogglePin={() => togglePin(s.sessionId)} onDelete={() => deleteSession(s.sessionId)} />
                    ))}
                  </nav>
                </div>
              )}
            </div>
          )}
        </div>
        {!collapsed ? (
          <div className="pt-gutter-md border-t border-border-hairline">
            <div className="p-gutter-sm rounded bg-surface border border-border-hairline flex flex-col gap-gutter-xs">
              <div className="flex items-center gap-1.5 text-on-surface font-label text-label-md"><Icon name="support_agent" className="text-[16px] text-fpt-green" /><span>{tr('Cần hỗ trợ trực tiếp?', 'Need direct support?')}</span></div>
              <div className="pt-1.5 mt-0.5 border-t border-border-hairline flex flex-col gap-1 text-label-sm text-on-surface-secondary">
                <a href="tel:0934177713" className="inline-flex items-center gap-1.5 hover:text-primary transition-colors"><Icon name="call" className="text-[14px] text-on-surface-muted" /><span>Hotline: 0934 177 713</span></a>
                <a href="mailto:qhdn.fuhcm@fe.edu.vn" className="inline-flex items-center gap-1.5 hover:text-primary transition-colors truncate"><Icon name="mail" className="text-[14px] text-on-surface-muted shrink-0" /><span className="truncate">qhdn.fuhcm@fe.edu.vn</span></a>
              </div>
              <button
                type="button"
                disabled={!sessionId}
                onClick={() => { setQhdnErr(''); setQhdnOpen(true) }}
                className="w-full mt-1 h-8 px-2.5 rounded bg-success-bg border border-success-border text-fpt-green hover:bg-fpt-green hover:text-on-primary font-label text-label-sm flex items-center justify-center gap-1.5 disabled:opacity-50 transition-colors duration-state-change"
              >
                <Icon name="forward_to_inbox" className="text-[15px]" />
                <span>{tr('Gửi câu hỏi tới P. QHDN', 'Ask P. QHDN directly')}</span>
              </button>
            </div>
          </div>
        ) : (
          <div className="pt-gutter-md border-t border-border-hairline w-full flex justify-center">
            <button
              type="button"
              disabled={!sessionId}
              onClick={() => { setQhdnErr(''); setQhdnOpen(true) }}
              title={tr('Gửi câu hỏi trực tiếp tới P. QHDN · Hotline: 0934 177 713', 'Send question directly to P. QHDN · Hotline: 0934 177 713')}
              aria-label={tr('Gửi câu hỏi tới P. QHDN', 'Ask P. QHDN directly')}
              className="inline-flex items-center justify-center w-9 h-9 rounded bg-surface border border-border-hairline text-fpt-green hover:bg-fpt-green hover:text-on-primary transition-colors"
            >
              <Icon name="support_agent" className="text-[18px]" />
            </button>
          </div>
        )}
      </aside>
      <main className="flex-1 min-w-0 h-full flex flex-col overflow-hidden bg-surface-canvas">
        <div className="flex-1 min-h-0 overflow-y-auto px-page-margin pt-gutter-lg pb-gutter-sm">
          <div className="w-full max-w-[820px] mx-auto min-h-full flex flex-col">
          {banner && <div className="mb-gutter-md"><Banner tone="warning">{tr('Trợ lý AI tạm gián đoạn. Bạn xem Sổ tay OJT hoặc liên hệ P. QHDN.', 'AI Assistant is temporarily unavailable. Please check the OJT Handbook or contact Industry Relations.')}</Banner></div>}
          {(!sessionId || hist.isLoading) && !hist.isError ? <Skeleton rows={3} /> : showWelcome ? (
            <section aria-label={tr('Gợi ý câu hỏi', 'Suggested questions')} className="flex-1 flex flex-col justify-center gap-gutter-lg py-gutter-md">
              <div className="flex flex-col items-start gap-gutter-xs">
                <h1 className="font-headline text-display-lg text-on-surface tracking-tight">{tr('Bạn muốn tìm hiểu gì về kỳ OJT hôm nay?', 'What would you like to know about OJT today?')}</h1>
                <p className="font-body text-body-md text-on-surface-secondary">{tr('Chọn nhanh câu hỏi thường gặp hoặc nhập thắc mắc của bạn bên dưới.', 'Pick a frequently asked question or type your own below.')}</p>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
                {PROMPTS.map((c) => {
                  const title = tr(c.title.vi, c.title.en)
                  const q = tr(c.q.vi, c.q.en)
                  return (
                  <button key={c.title.vi} type="button" disabled={busy || !sessionId} onClick={() => submit(q)}
                    className="group text-left p-gutter-md rounded bg-primary-tint/70 border border-primary-border hover:bg-primary-tint hover:border-fpt-orange shadow-[0_4px_12px_-2px_rgba(16,24,40,0.08),0_2px_4px_-1px_rgba(16,24,40,0.04)] hover:shadow-[0_10px_24px_-6px_rgba(243,112,33,0.18),0_4px_8px_-2px_rgba(16,24,40,0.06)] hover:-translate-y-0.5 flex flex-col gap-gutter-sm disabled:opacity-60 transition-all duration-state-change">
                    <div className="flex items-center justify-between">
                      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-surface border border-primary-border font-label text-label-sm text-on-surface-secondary"><Icon name={c.icon} className={`text-[14px] ${c.color}`} /><span>{tr(c.tag.vi, c.tag.en)}</span></span>
                      <Icon name="north_east" className="text-[16px] text-on-surface-muted group-hover:text-fpt-orange transition-colors duration-state-change" />
                    </div>
                    <h2 className="font-headline text-headline-sm text-on-surface">{title}</h2>
                    <p className="font-body text-body-md text-on-surface-secondary text-pretty">{q}</p>
                  </button>)
                })}
              </div>
            </section>
          ) : (
            <section aria-label={tr('Hội thoại', 'Conversation')} className="flex-1 flex flex-col gap-gutter-md py-gutter-md">
              {items.map((m) => <Bubble key={m.messageId} m={m} onOpenCitation={(citation) => setViewingSource({ citation, answerText: m.messageText })} />)}
              {pending && <>
                <div className="flex justify-end"><div className="bg-fpt-blue text-on-primary rounded-lg px-gutter-md py-3 max-w-[78%] font-body text-body-md text-pretty">{pending}</div></div>
                <div className="flex items-center gap-gutter-sm text-on-surface-muted text-body-md"><Icon name="progress_activity" className="animate-spin" />{tr('Trợ lý đang trả lời…', 'Assistant is replying…')}</div>
              </>}
            </section>)}
            <div ref={endRef} />
          </div>
        </div>
        <div className="shrink-0 px-page-margin pb-gutter-md pt-gutter-sm bg-surface-canvas">
          <div className="w-full max-w-[820px] mx-auto flex flex-col gap-gutter-xs">
            <form className="bg-surface border border-border-steel rounded-xl px-gutter-md py-2 flex items-center gap-gutter-sm shadow-[0_1px_2px_rgba(16,24,40,0.04)] focus-within:border-fpt-orange transition-colors duration-state-change" onSubmit={(e) => { e.preventDefault(); if (!busy && cooldown === 0) submit(text) }}>
              <input type="text" className="flex-1 bg-transparent border-0 p-1.5 font-body text-body-md text-on-surface placeholder:text-on-surface-muted focus:outline-none focus:ring-0" placeholder={tr('Nhập câu hỏi của bạn về quy chế OJT, điều kiện FAP, lịch trình...', 'Ask about OJT policies, FAP eligibility, schedules...')} value={text} disabled={busy || !sessionId} maxLength={1100}
                onChange={(e) => { setText(e.target.value); setFieldErr('') }} />
              <button type="submit" aria-label={tr('Gửi câu hỏi', 'Send question')} disabled={!sessionId || busy || cooldown > 0} className="inline-flex items-center justify-center min-w-9 h-9 px-1 rounded bg-surface-subtle border border-border-hairline text-on-surface-secondary hover:bg-fpt-orange hover:text-on-primary hover:border-fpt-orange disabled:opacity-50 transition-colors duration-state-change">
                {busy ? <Icon name="progress_activity" className="animate-spin text-[18px]" /> : cooldown > 0 ? <span className="text-label-sm px-1.5">{cooldown}s</span> : <Icon name="send" className="text-[18px]" />}
              </button>
            </form>
            {fieldErr && <span role="alert" className="text-body-md text-error">{fieldErr}</span>}
          </div>
        </div>
      </main>
      <Modal
        open={!!viewingCitation}
        title={docDetail.data?.documentTitle ?? viewingCitation?.documentTitle ?? tr('Tài liệu nguồn', 'Source document')}
        onClose={() => setViewingSource(null)}
        maxWidth={960}
        footer={
          <div className="flex items-center gap-gutter-sm">
            {fileBlobUrl && docDetail.data?.fileName && (
              <a
                href={fileBlobUrl}
                download={docDetail.data.fileName}
                className="inline-flex items-center gap-1.5 h-9 px-3 rounded bg-surface border border-border-steel hover:bg-surface-subtle font-label text-label-md text-on-surface-body transition-colors"
              >
                <Icon name="download" className="text-[16px]" />
                <span>{tr('Tải tệp gốc', 'Download file')}</span>
              </a>
            )}
            <Button variant="secondary" size="sm" onClick={() => setViewingSource(null)}>{tr('Đóng', 'Close')}</Button>
          </div>
        }
      >
        <div className="flex flex-col gap-gutter-sm">
          {(() => {
            const srcName = docDetail.data?.sourceName ?? viewingCitation?.sourceName ?? ''
            const fName = docDetail.data?.fileName
            return (
              <div className="flex flex-col gap-0.5 text-label-sm text-on-surface-secondary">
                <div>
                  <span>{tr('Nguồn:', 'Source:')} {srcName}</span>
                  {fName && fName !== srcName && <span className="text-on-surface-muted"> · {fName}</span>}
                </div>
                {docDetail.data?.viewType === 'pdf' && highlightMeta?.page && (
                  <p className="text-on-primary-tint font-label">
                    {highlightMeta.count
                      ? tr(`AI đã khoanh vùng ${highlightMeta.count} đoạn liên quan tại Trang ${highlightMeta.page}.`, `AI highlighted ${highlightMeta.count} relevant sections on Page ${highlightMeta.page}.`)
                      : tr(`AI đang mở tại Trang ${highlightMeta.page}.`, `AI opened at Page ${highlightMeta.page}.`)}
                  </p>
                )}
              </div>
            )
          })()}
          {(() => {
            const faqNum = extractFaqNumber(docDetail.data?.documentTitle ?? viewingCitation?.documentTitle ?? '')
            const keywords = extractHighlightKeywords(viewingSource?.answerText ?? '')
            matchedRowRef.current = null
            matchedBlockRef.current = null
            let firstRowAssigned = false
            let firstBlockAssigned = false

            if (docDetail.isLoading || (fileLoading && !fileBlobUrl && (docDetail.data?.viewType === 'pdf' || docDetail.data?.viewType === 'image'))) {
              return <Skeleton rows={5} />
            }
            if (docDetail.isError) {
              return <Banner tone="warning">{tr('Không thể tải nội dung chi tiết tài liệu lúc này.', 'Unable to load document content right now.')}</Banner>
            }
            if (docDetail.data?.viewType === 'pdf' && fileBlobUrl) {
              const pdfSrc = highlightMeta?.page ? `${fileBlobUrl}#page=${highlightMeta.page}` : fileBlobUrl
              return (
                <iframe
                  key={pdfSrc}
                  src={pdfSrc}
                  title={docDetail.data.documentTitle}
                  className="w-full h-[68vh] rounded border border-border-hairline bg-white"
                />
              )
            }
            if (docDetail.data?.viewType === 'image' && fileBlobUrl) {
              return (
                <div className="max-h-[70vh] overflow-auto rounded border border-border-hairline bg-surface-subtle p-2 flex justify-center">
                  <img src={fileBlobUrl} alt={docDetail.data.documentTitle} className="max-h-[66vh] w-auto object-contain rounded" />
                </div>
              )
            }
            if (docDetail.data?.viewType === 'excel' && docDetail.data.tableRows?.length) {
              return (
                <div className="max-h-[65vh] overflow-auto rounded border border-border-hairline bg-white">
                  <table className="w-full border-collapse text-left text-body-md">
                    <tbody>
                      {docDetail.data.tableRows.map((row, rIdx) => {
                        const isHeader = rIdx === 0 || (row[0] === 'STT' && rIdx <= 3)
                        const firstCell = (row[0] ?? '').trim()
                        const isMatched = !isHeader && (
                          faqNum !== null
                            ? /^\d+(?:\.0+)?$/.test(firstCell) && parseInt(firstCell, 10) === faqNum
                            : keywords.length > 0 && keywords.some((kw) => row.join(' ').toLowerCase().includes(kw))
                        )
                        const assignRef = isMatched && !firstRowAssigned ? ((el: HTMLTableRowElement | null) => { matchedRowRef.current = el }) : undefined
                        if (isMatched && !firstRowAssigned) firstRowAssigned = true
                        return (
                          <tr
                            key={rIdx}
                            ref={assignRef}
                            className={
                              isHeader
                                ? 'bg-surface-subtle font-semibold sticky top-0 z-10'
                                : isMatched
                                  ? 'bg-primary-tint outline outline-2 -outline-offset-2 outline-fpt-orange relative z-[1]'
                                  : rIdx % 2 === 0 ? 'bg-white' : 'bg-surface-app/40'
                            }
                          >
                            {row.map((cell, cIdx) => (
                              <td key={cIdx} className="border border-border-hairline px-3 py-2 align-top whitespace-pre-wrap text-on-surface">
                                {isMatched && cIdx === 0 && (
                                  <div className="mb-1">
                                    <span className="inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded bg-fpt-orange text-on-primary font-label text-[10px] leading-none uppercase">
                                      {tr('Trích dẫn', 'Cited')}
                                    </span>
                                  </div>
                                )}
                                {cell}
                              </td>
                            ))}
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              )
            }
            if (docDetail.data?.contentText) {
              const sections = docDetail.data.contentText.split(/\n{2,}/)
              return (
                <div className="max-h-[65vh] overflow-y-auto rounded border border-border-hairline bg-surface-subtle p-gutter-md flex flex-col gap-gutter-sm">
                  {sections.map((sec, sIdx) => {
                    const isMatched = keywords.length > 0 && keywords.some((kw) => sec.toLowerCase().includes(kw))
                    const assignRef = isMatched && !firstBlockAssigned ? ((el: HTMLDivElement | null) => { matchedBlockRef.current = el }) : undefined
                    if (isMatched && !firstBlockAssigned) firstBlockAssigned = true
                    return (
                      <div
                        key={sIdx}
                        ref={assignRef}
                        className={isMatched ? 'rounded-md border-2 border-fpt-orange bg-primary-tint/70 p-gutter-sm' : ''}
                      >
                        {isMatched && (
                          <div className="mb-1">
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-fpt-orange text-on-primary font-label text-[11px] uppercase">
                              {tr('Vùng dữ liệu trích dẫn', 'Cited excerpt')}
                            </span>
                          </div>
                        )}
                        <FormattedMessage text={sec} />
                      </div>
                    )
                  })}
                </div>
              )
            }
            return <p className="text-body-md text-on-surface-muted">{tr('Không có nội dung hiển thị cho tài liệu này.', 'No preview available for this document.')}</p>
          })()}
        </div>
      </Modal>
      <Modal
        open={qhdnOpen}
        title={tr('Gửi câu hỏi trực tiếp tới Phòng QHDN', 'Send question directly to Industry Relations')}
        onClose={() => setQhdnOpen(false)}
        maxWidth={560}
        footer={
          <div className="flex items-center gap-gutter-sm">
            <Button variant="secondary" size="sm" onClick={() => setQhdnOpen(false)}>{tr('Hủy', 'Cancel')}</Button>
            <Button size="sm" icon="send" disabled={escalateDirect.isPending || !sessionId} onClick={submitQhdn}>
              {escalateDirect.isPending ? tr('Đang gửi…', 'Sending…') : tr('Gửi tới P. QHDN', 'Send to P. QHDN')}
            </Button>
          </div>
        }
      >
        <div className="flex flex-col gap-gutter-sm">
          <p className="font-body text-body-md text-on-surface-secondary">
            {tr('Câu hỏi sẽ được chuyển thẳng lên tài khoản cán bộ Phòng QHDN để giải đáp. Phản hồi sẽ hiển thị ngay trong khung chat này.', 'Your question will be sent directly to Industry Relations staff. Their reply will appear right in this chat.')}
          </p>
          <textarea
            rows={4}
            maxLength={1000}
            value={qhdnText}
            onChange={(e) => { setQhdnText(e.target.value); setQhdnErr('') }}
            placeholder={tr('Nhập nội dung cần Phòng QHDN hỗ trợ (vd: xin đổi doanh nghiệp, thắc mắc hợp đồng, trường hợp đặc thù)...', 'Enter your question for Industry Relations...')}
            className="w-full rounded-md border border-border-steel bg-surface p-3 font-body text-body-md text-on-surface placeholder:text-on-surface-muted focus:border-fpt-green focus:outline-none"
          />
          {qhdnErr && <span role="alert" className="text-body-md text-error">{qhdnErr}</span>}
        </div>
      </Modal>
    </div>
  )
}

function SessionItem({
  s,
  active,
  onSelect,
  onTogglePin,
  onDelete,
}: {
  s: SavedSession
  active: boolean
  onSelect: () => void
  onTogglePin: () => void
  onDelete: () => void
}) {
  const { tr } = useI18n()
  const [hoverPos, setHoverPos] = useState<{ top: number; left: number } | null>(null)
  return (
    <div
      onMouseEnter={(e) => {
        const r = e.currentTarget.getBoundingClientRect()
        setHoverPos({ top: r.top + r.height / 2, left: r.right + 10 })
      }}
      onMouseLeave={() => setHoverPos(null)}
      className={`group flex items-center gap-1 rounded px-2 py-1.5 border transition-all duration-150 ease-out hover:-translate-y-0.5 hover:shadow-[0_4px_12px_-2px_rgba(16,24,40,0.08)] ${active ? 'bg-primary-tint/80 border-primary-border/70 text-on-surface' : 'border-transparent text-on-surface-secondary hover:bg-surface hover:border-primary-border/70 hover:text-on-surface'}`}
    >
      <button
        type="button"
        onClick={onSelect}
        className="flex-1 min-w-0 text-left text-body-md truncate transition-transform duration-150 group-hover:translate-x-0.5"
      >
        {s.title}
      </button>
      {hoverPos && (
        <div
          style={{ top: hoverPos.top, left: hoverPos.left }}
          className="fixed z-50 -translate-y-1/2 pointer-events-none max-w-[320px] rounded bg-surface border border-primary-border px-3 py-2 shadow-[0_10px_25px_-5px_rgba(16,24,40,0.12),0_4px_10px_-4px_rgba(243,112,33,0.16)] text-body-md font-medium text-on-surface leading-snug"
        >
          {s.title}
        </div>
      )}
      <div className={`flex items-center gap-0.5 shrink-0 ${s.pinned || active ? 'opacity-100' : 'opacity-0 group-hover:opacity-100 focus-within:opacity-100'} transition-opacity`}>
        <button
          type="button"
          onClick={(e) => { e.stopPropagation(); onTogglePin() }}
          aria-label={s.pinned ? tr('Bỏ ghim cuộc trò chuyện', 'Unpin conversation') : tr('Ghim cuộc trò chuyện', 'Pin conversation')}
          title={s.pinned ? tr('Bỏ ghim', 'Unpin') : tr('Ghim', 'Pin')}
          className={`inline-flex items-center justify-center w-6 h-6 rounded hover:bg-surface ${s.pinned ? 'text-fpt-orange' : 'text-on-surface-muted hover:text-on-surface'}`}
        >
          <Icon name="push_pin" className="text-[15px]" />
        </button>
        <button
          type="button"
          onClick={(e) => { e.stopPropagation(); onDelete() }}
          aria-label={tr('Xóa cuộc trò chuyện', 'Delete conversation')}
          title={tr('Xóa', 'Delete')}
          className="inline-flex items-center justify-center w-6 h-6 rounded text-on-surface-muted hover:text-error hover:bg-surface"
        >
          <Icon name="delete" className="text-[15px]" />
        </button>
      </div>
    </div>
  )
}

function extractFaqNumber(title: string): number | null {
  const m = title.match(/FAQ\s*#?\s*(\d+)/i)
  return m ? parseInt(m[1], 10) : null
}

function extractHighlightKeywords(answerText: string): string[] {
  const kws: string[] = []
  const boldRe = /\*\*([^*]+)\*\*/g
  let m: RegExpExecArray | null
  while ((m = boldRe.exec(answerText)) !== null) {
    const k = m[1].trim().toLowerCase()
    if (k.length >= 2) kws.push(k)
  }
  const numRe = /\b(\d+%|\d+\s*(?:tuần|giờ|ngày|lần)|[A-Z]{2,4}\d{3})\b/g
  while ((m = numRe.exec(answerText)) !== null) {
    const k = m[1].trim().toLowerCase()
    if (!kws.includes(k)) kws.push(k)
  }
  return kws.slice(0, 8)
}

function renderInline(text: string): (string | JSX.Element)[] {
  const nodes: (string | JSX.Element)[] = []
  const re = /(\*\*[^*]+\*\*|\*[^*\n]+\*|`[^`\n]+`)/g
  let last = 0
  let match: RegExpExecArray | null
  let key = 0
  while ((match = re.exec(text)) !== null) {
    if (match.index > last) nodes.push(text.slice(last, match.index))
    const token = match[0]
    if (token.startsWith('**')) {
      nodes.push(<strong key={key++} className="font-semibold text-on-surface">{token.slice(2, -2)}</strong>)
    } else if (token.startsWith('*')) {
      nodes.push(<em key={key++} className="italic text-on-surface-secondary">{token.slice(1, -1)}</em>)
    } else if (token.startsWith('`')) {
      nodes.push(<code key={key++} className="px-1.5 py-0.5 rounded bg-surface-subtle border border-border-hairline text-label-sm font-mono text-on-surface">{token.slice(1, -1)}</code>)
    }
    last = re.lastIndex
  }
  if (last < text.length) nodes.push(text.slice(last))
  return nodes
}

function FormattedMessage({ text }: { text: string }) {
  const lines = text.replace(/\r\n/g, '\n').split('\n')
  const blocks: JSX.Element[] = []
  let i = 0
  let key = 0

  while (i < lines.length) {
    const line = lines[i].trimEnd()
    if (!line.trim()) { i++; continue }

    if (/^#{1,3}\s+/.test(line)) {
      blocks.push(<h3 key={key++} className="font-headline text-label-md font-semibold text-on-surface pt-1">{renderInline(line.replace(/^#{1,3}\s+/, ''))}</h3>)
      i++
      continue
    }

    if (/^[-*•]\s+/.test(line)) {
      const items: string[] = []
      while (i < lines.length && /^[-*•]\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^[-*•]\s+/, ''))
        i++
      }
      blocks.push(
        <ul key={key++} className="list-disc pl-5 space-y-1.5 font-body text-body-md text-on-surface leading-relaxed">
          {items.map((it, idx) => <li key={idx} className="text-pretty">{renderInline(it)}</li>)}
        </ul>
      )
      continue
    }

    if (/^\d+[.)]\s+/.test(line)) {
      const items: string[] = []
      while (i < lines.length && /^\d+[.)]\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^\d+[.)]\s+/, ''))
        i++
      }
      blocks.push(
        <ol key={key++} className="list-decimal pl-5 space-y-1.5 font-body text-body-md text-on-surface leading-relaxed">
          {items.map((it, idx) => <li key={idx} className="text-pretty">{renderInline(it)}</li>)}
        </ol>
      )
      continue
    }

    const para: string[] = [line]
    i++
    while (
      i < lines.length &&
      lines[i].trim() &&
      !/^#{1,3}\s+/.test(lines[i].trim()) &&
      !/^[-*•]\s+/.test(lines[i].trim()) &&
      !/^\d+[.)]\s+/.test(lines[i].trim())
    ) {
      para.push(lines[i].trim())
      i++
    }
    blocks.push(
      <p key={key++} className="font-body text-body-md text-on-surface leading-relaxed text-pretty">
        {para.map((p, idx) => <span key={idx}>{idx > 0 && <br />}{renderInline(p)}</span>)}
      </p>
    )
  }

  return <div className="flex flex-col gap-2">{blocks}</div>
}

function Bubble({ m, onOpenCitation }: { m: Msg; onOpenCitation: (c: Citation) => void }) {
  const { tr } = useI18n()
  const [showSources, setShowSources] = useState(false)
  const mine = m.senderRole === 'STUDENT'
  if (mine) {
    return (
      <div className="flex flex-col items-end gap-1">
        <div className="bg-fpt-blue text-on-primary rounded-lg px-gutter-md py-3 max-w-[78%] font-body text-body-md text-pretty whitespace-pre-wrap">{m.messageText}</div>
        <span className="text-label-sm text-on-surface-muted px-1">{fmtDateTime(m.sentAt)}</span>
      </div>
    )
  }
  const sys = m.senderRole === 'QHDN' || m.senderRole === 'ADMIN'
  return (
    <div className="flex items-start gap-gutter-sm max-w-[85%]">
      <span className={`inline-flex items-center justify-center w-8 h-8 rounded-full border shrink-0 mt-0.5 ${sys ? 'bg-success-bg border-success-border text-fpt-green' : 'bg-info-bg border-info-border text-fpt-blue'}`}><Icon name={sys ? 'support_agent' : 'auto_awesome'} className="text-[18px]" /></span>
      <div className="bg-surface border border-border-warm rounded-lg p-gutter-md shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-sm min-w-0">
        {sys && <div><Pill tone="info">{tr('P. QHDN trả lời', 'Industry Relations reply')}</Pill></div>}
        <FormattedMessage text={m.messageText} />
        {m.isEscalated && <div><Pill tone="warning">{tr('Đã chuyển P. QHDN xử lý', 'Escalated to Industry Relations')}</Pill></div>}
        {!!m.citations?.length && (
          <div className="pt-gutter-xs border-t border-border-hairline flex flex-col gap-gutter-xs" aria-label={tr('Nguồn trích dẫn', 'Citations')}>
            <div>
              <button
                type="button"
                onClick={() => setShowSources((v) => !v)}
                aria-expanded={showSources}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-surface-subtle border border-border-hairline hover:border-fpt-orange/60 text-on-surface-secondary hover:text-primary font-label text-label-sm transition-colors duration-state-change"
              >
                <Icon name="menu_book" className="text-[14px]" />
                <span>{showSources ? tr('Ẩn nguồn', 'Hide sources') : tr(`Xem nguồn (${m.citations.length})`, `Show sources (${m.citations.length})`)}</span>
                <Icon name={showSources ? 'expand_less' : 'expand_more'} className="text-[16px]" />
              </button>
            </div>
            {showSources && (
              <div className="flex flex-wrap items-center gap-gutter-xs">
                {m.citations.map((c) => (
                  <button
                    key={c.citationOrder}
                    type="button"
                    onClick={() => onOpenCitation(c)}
                    title={tr('Bấm để xem nội dung tài liệu', 'Click to view document content')}
                    className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-surface-subtle border border-border-hairline hover:border-fpt-orange hover:text-primary text-on-surface-secondary font-label text-label-sm transition-colors duration-state-change text-left"
                  >
                    <Icon name="description" className="text-[14px] shrink-0" />
                    <span>{c.documentTitle}</span>
                  </button>
                ))}
              </div>
            )}
          </div>)}
        <div className="flex items-center gap-gutter-sm text-on-surface-muted">
          <span className="text-label-sm">{fmtDateTime(m.sentAt)}</span>
        </div>
      </div>
    </div>
  )
}
