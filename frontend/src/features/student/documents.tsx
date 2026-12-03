import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Banner, Button, Empty, Icon, Input, Modal, PageHeader, Pagination, PdfViewer, Pill, Select, Table, Td } from '../../components/ui'
import { Async } from '../../lib/hooks'
import { get, http, Paged } from '../../lib/api'
import { fmtDate } from '../../lib/format'
import { toast } from '../../lib/toast'
import { useI18n } from '../../lib/i18n'

interface OjtDocItem {
  documentId: number
  documentTitle: string
  sourceName: string
  documentType: string
  applicableTermCode?: string | null
  effectiveFromAt: string
  effectiveToAt?: string | null
  confidenceLevel?: string
  isIndexed?: boolean
  isActive?: boolean
  isMandatory?: boolean
}

interface OjtDocPreview {
  documentId: number
  documentTitle: string
  sourceName: string
  documentType: string
  applicableTermCode?: string | null
  viewType: 'pdf' | 'image' | 'excel' | 'text'
  fileName?: string | null
  hasFile: boolean
  tableRows?: string[][] | null
  contentText?: string | null
  blobUrl?: string | null
}

const DOC_TYPES: Record<string, { vi: string; en: string }> = {
  REGULATION: { vi: 'Quy chế', en: 'Regulation' },
  FAQ: { vi: 'FAQ', en: 'FAQ' },
  ANNOUNCEMENT: { vi: 'Thông báo', en: 'Announcement' },
  ORGANIZATION: { vi: 'Doanh Nghiệp', en: 'Enterprise' },
}

export function OjtDocumentsPage() {
  const { tr } = useI18n()
  const [page, setPage] = useState(1)
  const [type, setType] = useState('REGULATION')
  const [termCode, setTermCode] = useState('')
  const [kw, setKw] = useState('')
  const [mandatoryOnly, setMandatoryOnly] = useState(false)
  const [previewDoc, setPreviewDoc] = useState<OjtDocPreview | null>(null)
  const [loadingDocId, setLoadingDocId] = useState<number | null>(null)
  const blobUrlRef = useRef<string | null>(null)

  const q = useQuery({
    queryKey: ['student-ojt-docs', page, type, termCode, kw, mandatoryOnly],
    queryFn: () =>
      get<Paged<OjtDocItem>>('/chat/knowledge-documents', {
        page,
        pageSize: 20,
        documentType: type || undefined,
        applicableTermCode: termCode.trim() || undefined,
        keyword: kw.trim() || undefined,
        isMandatory: mandatoryOnly ? true : undefined,
      }),
  })

  useEffect(() => {
    return () => {
      if (blobUrlRef.current) {
        URL.revokeObjectURL(blobUrlRef.current)
        blobUrlRef.current = null
      }
    }
  }, [])

  const closePreview = () => {
    if (blobUrlRef.current) {
      URL.revokeObjectURL(blobUrlRef.current)
      blobUrlRef.current = null
    }
    setPreviewDoc(null)
  }

  const triggerDownload = (blob: Blob, fileName: string) => {
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = fileName
    document.body.appendChild(a)
    a.click()
    a.remove()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  const downloadDocFile = async (docId: number, fileName?: string | null) => {
    try {
      const fileRes = await http.get(`/chat/knowledge-documents/${docId}/file`, { responseType: 'blob' })
      triggerDownload(fileRes.data, fileName || 'ojt-document')
      toast.success(tr(`Đã tải xuống ${fileName || 'tài liệu'}`, `Downloaded ${fileName || 'document'}`))
    } catch {
      toast.error(tr('Không tải được tệp', 'Unable to download file'))
    }
  }

  const openDocPreview = async (item: OjtDocItem) => {
    setLoadingDocId(item.documentId)
    try {
      const res = await get<OjtDocPreview>(`/chat/knowledge-documents/${item.documentId}`)
      let blobUrl: string | null = null
      if (res?.hasFile && res?.viewType !== 'excel') {
        try {
          const fileRes = await http.get(`/chat/knowledge-documents/${item.documentId}/file`, { responseType: 'blob' })
          const mime = res.viewType === 'pdf' ? 'application/pdf' : (fileRes.data?.type || undefined)
          const blob = mime ? new Blob([fileRes.data], { type: mime }) : fileRes.data
          blobUrl = URL.createObjectURL(blob)
          if (blobUrlRef.current) URL.revokeObjectURL(blobUrlRef.current)
          blobUrlRef.current = blobUrl
        } catch {
          blobUrl = null
        }
      }
      setPreviewDoc({ ...res, blobUrl })
    } catch {
      toast.error(tr('Không mở được tài liệu', 'Unable to open document'))
    } finally {
      setLoadingDocId(null)
    }
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title={tr('Tài liệu OJT', 'OJT Documents')}
        subtitle={tr(
          'Quy chế, hướng dẫn và các tài liệu thực tập chính thức do nhà trường ban hành.',
          'Official OJT regulations, guidelines, and documents published by the university.'
        )}
      />

      <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
        <div className="flex flex-wrap items-center gap-gutter-sm">
          <div className="w-60">
            <Input
              placeholder={tr('Tìm theo tiêu đề, nguồn…', 'Search title or source…')}
              value={kw}
              onChange={(e) => { setKw(e.target.value); setPage(1) }}
            />
          </div>
          <div className="w-44">
            <Select
              value={type}
              onChange={(e) => { setType(e.target.value); setPage(1) }}
            >
              <option value="">{tr('Mọi loại tài liệu', 'All document types')}</option>
              {Object.entries(DOC_TYPES).map(([k, v]) => (
                <option key={k} value={k}>{tr(v.vi, v.en)}</option>
              ))}
            </Select>
          </div>
          <div className="w-40">
            <Input
              placeholder={tr('Mã kỳ (VD SP26)', 'Term (e.g. SP26)')}
              value={termCode}
              onChange={(e) => { setTermCode(e.target.value.toUpperCase()); setPage(1) }}
            />
          </div>
        </div>

        <button
          type="button"
          onClick={() => { setMandatoryOnly(!mandatoryOnly); setPage(1) }}
          className={`inline-flex items-center gap-1.5 px-3.5 h-10 rounded-full border font-label text-label-md transition-colors ${
            mandatoryOnly
              ? 'bg-primary-tint border-primary-border text-on-primary-tint'
              : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'
          }`}
        >
          <Icon name={mandatoryOnly ? 'check_circle' : 'bookmark_border'} className="text-[18px]" />
          {tr('Chỉ tài liệu bắt buộc đọc', 'Mandatory reading only')}
        </button>
      </div>

      <Async q={q}>
        {(d) =>
          d.items.length === 0 ? (
            <Empty
              icon="menu_book"
              text={tr('Chưa có tài liệu OJT nào phù hợp.', 'No matching OJT documents found.')}
            />
          ) : (
            <>
              <Table head={[tr('Tài liệu', 'Document'), tr('Phân loại & Kỳ', 'Type & Term'), tr('Thời gian hiệu lực', 'Effective Period'), '']}>
                {d.items.map((x) => (
                  <tr
                    key={x.documentId}
                    onClick={() => openDocPreview(x)}
                    className="cursor-pointer hover:bg-surface-subtle transition-colors"
                  >
                    <Td>
                      <div className="font-label flex items-center gap-1.5 flex-wrap text-on-surface hover:text-primary">
                        <span>{x.documentTitle}</span>
                        {x.isMandatory && <Pill tone="warning">{tr('Bắt buộc đọc', 'Mandatory')}</Pill>}
                      </div>
                      <div className="text-label-sm text-on-surface-muted font-normal normal-case mt-0.5">
                        {x.sourceName}
                      </div>
                    </Td>
                    <Td>
                      <div className="flex flex-wrap gap-1">
                        <Pill>
                          {DOC_TYPES[x.documentType]
                            ? tr(DOC_TYPES[x.documentType].vi, DOC_TYPES[x.documentType].en)
                            : x.documentType}
                        </Pill>
                        {x.applicableTermCode && <Pill>{x.applicableTermCode}</Pill>}
                      </div>
                    </Td>
                    <Td className="text-label-md whitespace-nowrap">
                      {fmtDate(x.effectiveFromAt)} – {x.effectiveToAt ? fmtDate(x.effectiveToAt) : tr('Không giới hạn', 'No end date')}
                    </Td>
                    <Td>
                      <div className="flex justify-end">
                        <Button
                          size="sm"
                          variant="secondary"
                          icon="visibility"
                          loading={loadingDocId === x.documentId}
                          onClick={(e) => {
                            e.stopPropagation()
                            openDocPreview(x)
                          }}
                        >
                          {tr('Xem tài liệu', 'View')}
                        </Button>
                      </div>
                    </Td>
                  </tr>
                ))}
              </Table>
              <Pagination page={d.page} totalPages={d.totalPages} onChange={setPage} />
            </>
          )
        }
      </Async>

      <Modal
        open={!!previewDoc}
        maxWidth={860}
        title={previewDoc?.documentTitle ?? tr('Xem tài liệu OJT', 'View OJT Document')}
        onClose={closePreview}
        footer={
          previewDoc ? (
            <>
              {previewDoc.blobUrl ? (
                <a href={previewDoc.blobUrl} download={previewDoc.fileName || 'ojt-document'} target="_blank" rel="noreferrer">
                  <Button variant="secondary" icon="download">{tr('Tải tệp', 'Download')}</Button>
                </a>
              ) : previewDoc.hasFile ? (
                <Button variant="secondary" icon="download" onClick={() => downloadDocFile(previewDoc.documentId, previewDoc.fileName)}>
                  {tr('Tải tệp', 'Download')}
                </Button>
              ) : null}
              <Button onClick={closePreview}>{tr('Đóng', 'Close')}</Button>
            </>
          ) : undefined
        }
      >
        {previewDoc && (
          previewDoc.viewType === 'excel' && previewDoc.tableRows?.length ? (
            <div className="max-h-[65vh] overflow-auto border border-border-hairline rounded">
              <table className="w-full text-left text-body-md border-collapse">
                <tbody>
                  {previewDoc.tableRows.map((row, rIdx) => (
                    <tr key={rIdx} className={rIdx === 0 ? 'bg-surface-subtle font-label sticky top-0' : 'border-t border-border-hairline'}>
                      {row.map((cell, cIdx) => (
                        <td key={cIdx} className="px-3 py-2 align-top whitespace-pre-wrap">{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : previewDoc.blobUrl && previewDoc.viewType === 'image' ? (
            <div className="flex justify-center max-h-[65vh] overflow-auto">
              <img src={previewDoc.blobUrl} alt={previewDoc.documentTitle} className="max-w-full rounded border border-border-hairline" />
            </div>
          ) : previewDoc.blobUrl ? (
            <PdfViewer url={previewDoc.blobUrl} />
          ) : previewDoc.contentText ? (
            <div className="max-h-[65vh] overflow-y-auto bg-surface-subtle rounded p-gutter-md text-body-md whitespace-pre-wrap">
              {previewDoc.contentText}
            </div>
          ) : (
            <div className="flex flex-col gap-gutter-sm bg-surface-subtle rounded p-gutter-md text-body-md">
              <div><span className="text-label-sm text-on-surface-muted">{tr('Nguồn:', 'Source:')}</span> <b>{previewDoc.sourceName}</b></div>
              <Banner tone="info">{tr('Tài liệu này chưa có tệp đính kèm trực tiếp trên hệ thống.', 'This document does not have a direct file attachment on the system.')}</Banner>
            </div>
          )
        )}
      </Modal>
    </div>
  )
}
