import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Banner, Button, Empty, Field, Icon, Input, Modal, PageHeader, PdfViewer, Select, Skeleton, StatusBadge, Textarea } from '../../components/ui'
import { Async, useAct } from '../../lib/hooks'
import { get, http, post, put } from '../../lib/api'
import { fmtDate, fmtDateTime } from '../../lib/format'
import { toast } from '../../lib/toast'
import { useI18n } from '../../lib/i18n'

export interface ProposalDoc {
  proposalDocumentId: number
  documentType: 'PROPOSAL_FORM' | 'MOU' | 'EVIDENCE'
  originalFileName: string
  contentType: string
  fileSizeByte: number
  uploadedAt: string
}

export interface ProposalSummary {
  enterpriseProposalId: number
  termEnrollmentId: number
  termCode: string
  termName: string
  studentCode: string
  studentFullName: string
  majorName?: string | null
  companyName: string
  positionTitle: string
  conditionType: 'ACTIVE_PROJECT' | 'VNR500_OR_MNC'
  deferMou: boolean
  proposalStatus: string
  submittedAt?: string | null
  slaDeadlineAt?: string | null
  reviewedAt?: string | null
  hardcopyReceivedAt?: string | null
  documentCount: number
  updatedAt: string
}

export interface ProposalDetail extends ProposalSummary {
  termId: number
  studentPhone?: string | null
  studentEmail: string
  timeConditionConfirmed: boolean
  mouAgreementConfirmed: boolean
  studentCommitmentConfirmed: boolean
  jobDescription: string
  weeklyHours: number
  salaryText?: string | null
  companyAddress: string
  companyWebsite?: string | null
  companyNationality?: string | null
  companySize?: string | null
  industryField: string
  contactName: string
  contactTitle?: string | null
  contactPhone: string
  contactEmail: string
  reviewNote?: string | null
  createdAt: string
  documents: ProposalDoc[]
}

const cardCls = 'bg-surface border border-border-warm rounded-lg shadow-[0_1px_2px_rgba(16,24,40,0.04),0_8px_24px_-6px_rgba(16,24,40,0.06)]'
const ACTIVE_PROPOSAL_STATUSES = new Set(['DRAFT', 'SUBMITTED', 'NEED_SUPPLEMENT', 'APPROVED_PENDING_HARDCOPY', 'COMPLETED'])
const fmtSize = (b: number) => (b >= 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`)

const docTypeLabel = (t: string, tr: (v: string, e: string) => string) =>
  t === 'PROPOSAL_FORM' ? tr('Đơn đề xuất DN', 'Proposal Form') : t === 'MOU' ? tr('Biên bản MOU', 'MOU Agreement') : tr('Tài liệu minh chứng', 'Supporting Evidence')

const condLabel = (c: string, tr: (v: string, e: string) => string) =>
  c === 'VNR500_OR_MNC'
    ? tr('DN lớn thuộc VNR500 / Tập đoàn / Đa quốc gia', 'VNR500 / Corporation / Multinational Enterprise')
    : tr('Đang tham gia dự án thực tế tại DN phù hợp ngành', 'Active real-world project matching major')

/* ================= 1. Danh sách & Trung tâm Đề xuất OJT ================= */
export function ProposalsPage() {
  const { tr } = useI18n()
  const q = useQuery({ queryKey: ['my-proposals'], queryFn: () => get<ProposalSummary[]>('/students/me/proposals') })
  const prof = useQuery({ queryKey: ['profile'], queryFn: () => get<any>('/students/me/profile') })
  const [docPreview, setDocPreview] = useState<'guide' | 'proposal_docx' | 'mou_docx' | null>(null)

  const items = q.data ?? []
  const hasActive = items.some((p) => ACTIVE_PROPOSAL_STATUSES.has(p.proposalStatus))
  const canCreate = q.isSuccess && !hasActive && prof.data?.enrollment?.canApply !== false && prof.data?.enrollment?.enrollmentStatus !== 'PLACED'

  return (
    <div className="w-full max-w-[1080px] mx-auto flex flex-col gap-gutter-lg">
      <PageHeader
        title={tr('Đề xuất doanh nghiệp OJT', 'External OJT Enterprise Proposal')}
        subtitle={tr('Nộp hồ sơ đề xuất doanh nghiệp ngoài danh sách trường theo quy định Mục 5 Tài liệu hướng dẫn OJT.', 'Submit a self-sourced enterprise proposal outside the university list per Section 5 OJT Guidelines.')}
        action={canCreate ? (
          <Link to="/student/proposals/new">
            <Button icon="add_business">{tr('Tạo đề xuất mới', 'New Proposal')}</Button>
          </Link>
        ) : undefined}
      />

      <section aria-label={tr('Điều kiện và Biểu mẫu chuẩn', 'Conditions and Official Templates')} className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-md items-stretch">
        <article className={`lg:col-span-7 ${cardCls} p-gutter-lg flex flex-col justify-between gap-gutter-sm`}>
          <div className="flex flex-col gap-gutter-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-headline text-headline-sm text-on-surface flex items-center gap-2">
                <Icon name="verified" className="text-primary text-[20px]" />
                <span>{tr('3 Điều kiện bắt buộc (Mục 5.1)', '3 Mandatory Conditions (Section 5.1)')}</span>
              </h2>
              <button
                type="button"
                onClick={() => setDocPreview('guide')}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm hover:bg-primary-peach transition-colors"
              >
                <Icon name="picture_as_pdf" className="text-[15px]" />
                {tr('Xem chi tiết', 'View details')}
              </button>
            </div>
            <ol className="list-decimal pl-5 space-y-1.5 text-body-md text-on-surface-secondary">
              <li>
                <strong className="text-on-surface">{tr('Đối tượng DN:', 'Enterprise eligibility:')}</strong>{' '}
                {tr('SV đang tham gia dự án thực tế phù hợp ngành (có Hợp đồng / Xác nhận dự án / Thư giới thiệu GV), HOẶC đang làm việc tại DN thuộc VNR500 / tổ chức, tập đoàn, công ty đa quốc gia.', 'Participating in a major-relevant real project (contract / project confirmation / lecturer referral), OR working at a VNR500 / corporation / multinational enterprise.')}
              </li>
              <li>
                <strong className="text-on-surface">{tr('Thời gian:', 'Duration:')}</strong>{' '}
                {tr('Đảm bảo phù hợp thời gian theo yêu cầu của học kỳ OJT tương ứng, có minh chứng thể hiện thời gian làm việc/thực tập.', 'Matches the required schedule of the corresponding OJT term, with supporting duration proof.')}
              </li>
              <li>
                <strong className="text-on-surface">{tr('Đồng thuận hợp tác:', 'Cooperation agreement:')}</strong>{' '}
                {tr('DN chấp thuận nội dung hợp tác OJT thông qua văn bản (Biên bản thỏa thuận hợp tác - MOU) và phối hợp quản lý, đánh giá SV.', 'Enterprise agrees to OJT terms via a signed MOU and coordinates student management and evaluation.')}
              </li>
            </ol>
          </div>
          <p className="pt-gutter-xs border-t border-border-hairline text-label-sm italic text-on-surface-muted">
            {tr(
              '*Note: Đây chỉ là đề xuất dựa trên nguyện vọng của sinh viên; kết quả phê duyệt hoặc chấp thuận sẽ do Nhà trường (P. QHDN) quyết định.',
              '*Note: This is only a student request; final approval is decided by the University (Industry Relations).',
            )}
          </p>
        </article>

        <article className={`lg:col-span-5 ${cardCls} p-gutter-lg flex flex-col justify-between gap-gutter-sm`}>
          <div className="flex flex-col gap-gutter-sm">
            <div className="flex flex-col gap-gutter-xs">
              <h2 className="font-headline text-headline-sm text-on-surface flex items-center gap-2">
                <Icon name="folder_zip" className="text-primary text-[20px]" />
                {tr('Biểu mẫu chính thức (Mục 5.2)', 'Official Templates (Section 5.2)')}
              </h2>
              <p className="text-body-md text-on-surface-muted">
                {tr('Xem trực tiếp hoặc tải mẫu Word để điền và xin xác nhận/ký tên trước khi scan tải lên.', 'Preview online or download templates to complete and sign before uploading.')}
              </p>
            </div>
            <div className="flex flex-col gap-gutter-xs">
              <div className="flex items-center justify-between gap-2 px-3 py-2 rounded border border-border-steel bg-surface-canvas">
                <span className="flex items-center gap-2 text-body-md font-label text-on-surface min-w-0 truncate">
                  <Icon name="description" className="text-primary text-[18px] shrink-0" />
                  <span className="truncate">{tr('Đơn đề xuất doanh nghiệp OJT (.docx)', 'Enterprise Proposal Form (.docx)')}</span>
                </span>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button type="button" onClick={() => setDocPreview('proposal_docx')} className="inline-flex items-center gap-1 h-8 px-2.5 rounded bg-surface border border-border-steel text-on-surface font-label text-label-sm hover:bg-surface-subtle">
                    <Icon name="visibility" className="text-[15px]" />{tr('Xem', 'View')}
                  </button>
                  <a href="/templates/don-de-xuat-doanh-nghiep-ojt.docx" download="1. FPTU_Don_De_Xuat_Doanh_Nghiep_OJT.docx" aria-label={tr('Tải Đơn đề xuất doanh nghiệp', 'Download Proposal Form')} className="inline-flex items-center justify-center w-8 h-8 rounded border border-border-steel bg-surface hover:bg-surface-subtle text-on-surface-muted">
                    <Icon name="download" className="text-[17px]" />
                  </a>
                </div>
              </div>

              <div className="flex items-center justify-between gap-2 px-3 py-2 rounded border border-border-steel bg-surface-canvas">
                <span className="flex items-center gap-2 text-body-md font-label text-on-surface min-w-0 truncate">
                  <Icon name="handshake" className="text-primary text-[18px] shrink-0" />
                  <span className="truncate">{tr('Mẫu Biên bản thỏa thuận OJT - MOU (.docx)', 'OJT MOU Agreement Template (.docx)')}</span>
                </span>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button type="button" onClick={() => setDocPreview('mou_docx')} className="inline-flex items-center gap-1 h-8 px-2.5 rounded bg-surface border border-border-steel text-on-surface font-label text-label-sm hover:bg-surface-subtle">
                    <Icon name="visibility" className="text-[15px]" />{tr('Xem', 'View')}
                  </button>
                  <a href="/templates/mau-bien-ban-thoa-thuan-ojt-mou.docx" download="2. FPTU_Bien_Ban_Thoa_Thuan_OJT_MOU.docx" aria-label={tr('Tải Mẫu Biên bản MOU', 'Download MOU Template')} className="inline-flex items-center justify-center w-8 h-8 rounded border border-border-steel bg-surface hover:bg-surface-subtle text-on-surface-muted">
                    <Icon name="download" className="text-[17px]" />
                  </a>
                </div>
              </div>
            </div>
          </div>
          <p className="pt-gutter-xs border-t border-border-hairline text-label-sm italic text-on-surface-muted">
            {tr(
              '*Note: Hạn tiếp nhận hồ sơ là Thứ Sáu tuần thứ 12 của học kỳ liền trước kỳ OJT. P. QHDN thẩm định trong 7 ngày làm việc; nếu được chấp thuận, SV nộp bản cứng (01 Đơn đề xuất + 02 MOU — có thể bổ sung MOU sau khi duyệt) về Phòng QHDN (Phòng 801).',
              '*Note: Deadline is Friday of Week 12 of the pre-OJT term. Industry Relations reviews within 7 business days; upon approval, submit hard copies (1 Proposal + 2 MOUs — MOU can be supplemented post-approval) to Room 801.',
            )}
          </p>
        </article>
      </section>

      <section aria-label={tr('Hồ sơ đề xuất của tôi', 'My Proposals')} className="flex flex-col gap-gutter-sm">
        <h2 className="font-headline text-headline-sm text-on-surface">{tr('Hồ sơ đề xuất của bạn', 'Your Proposals')}</h2>
        <Async q={q}>{(list) => list.length === 0 ? (
          <div className={`${cardCls} p-gutter-xl`}>
            <Empty text={tr('Bạn chưa tạo hồ sơ đề xuất doanh nghiệp nào.', 'You have not created any enterprise proposal yet.')} icon="business_center" />
          </div>
        ) : (
          <div className="flex flex-col gap-gutter-md">
            {list.map((p) => (
              <article key={p.enterpriseProposalId} className={`${cardCls} p-gutter-lg flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md`}>
                <div className="flex flex-col gap-1.5 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-headline text-headline-sm text-on-surface">{p.companyName}</h3>
                    <StatusBadge status={p.proposalStatus} />
                    {p.deferMou && <span className="px-2 py-0.5 rounded-full bg-surface-subtle border border-border-hairline font-label text-label-sm text-on-surface-secondary">{tr('Bổ sung MOU sau', 'Deferred MOU')}</span>}
                  </div>
                  <p className="text-body-md text-on-surface-secondary">
                    {p.positionTitle} · <span className="text-on-surface-muted">{condLabel(p.conditionType, tr)}</span>
                  </p>
                  <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-label-sm text-on-surface-muted tabular-nums">
                    <span>{tr('Kỳ:', 'Term:')} {p.termCode}</span>
                    <span>{tr('Tài liệu:', 'Docs:')} {p.documentCount}</span>
                    {p.submittedAt && <span>{tr('Ngày nộp:', 'Submitted:')} {fmtDate(p.submittedAt)}</span>}
                    {p.slaDeadlineAt && p.proposalStatus === 'SUBMITTED' && (
                      <span className="text-warning font-label">{tr('Hạn phản hồi (7 ngày làm việc):', 'SLA due:')} {fmtDate(p.slaDeadlineAt)}</span>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-gutter-sm shrink-0">
                  {p.proposalStatus === 'DRAFT' && (
                    <Link to={`/student/proposals/${p.enterpriseProposalId}/edit`}>
                      <Button variant="secondary" icon="edit">{tr('Tiếp tục điền', 'Continue Draft')}</Button>
                    </Link>
                  )}
                  <Link to={`/student/proposals/${p.enterpriseProposalId}`}>
                    <Button variant={p.proposalStatus === 'NEED_SUPPLEMENT' ? 'primary' : 'secondary'} icon="visibility">
                      {p.proposalStatus === 'NEED_SUPPLEMENT' ? tr('Bổ sung hồ sơ', 'Supplement') : tr('Xem chi tiết', 'View details')}
                    </Button>
                  </Link>
                </div>
              </article>
            ))}
          </div>
        )}</Async>
      </section>

      <Modal
        open={!!docPreview}
        title={
          docPreview === 'guide'
            ? tr('Tài liệu hướng dẫn Sinh viên tham gia OJT', 'OJT Student Guideline')
            : docPreview === 'proposal_docx'
              ? tr('Mẫu: Đơn đề xuất doanh nghiệp OJT (.docx)', 'Template: Enterprise Proposal Form (.docx)')
              : tr('Mẫu: Biên bản thỏa thuận hợp tác OJT - MOU (.docx)', 'Template: OJT MOU Agreement (.docx)')
        }
        maxWidth={900}
        onClose={() => setDocPreview(null)}
        footer={
          <>
            {docPreview === 'guide' && (
              <a href="/templates/tai-lieu-huong-dan-sv-ojt.pdf" download="FPTU_Tai_Lieu_Huong_Dan_SV_OJT.pdf"><Button variant="secondary" icon="download">{tr('Tải PDF', 'Download PDF')}</Button></a>
            )}
            {docPreview === 'proposal_docx' && (
              <a href="/templates/don-de-xuat-doanh-nghiep-ojt.docx" download="1. FPTU_Don_De_Xuat_Doanh_Nghiep_OJT.docx"><Button variant="secondary" icon="download">{tr('Tải file .docx', 'Download .docx')}</Button></a>
            )}
            {docPreview === 'mou_docx' && (
              <a href="/templates/mau-bien-ban-thoa-thuan-ojt-mou.docx" download="2. FPTU_Bien_Ban_Thoa_Thuan_OJT_MOU.docx"><Button variant="secondary" icon="download">{tr('Tải file .docx', 'Download .docx')}</Button></a>
            )}
            <Button onClick={() => setDocPreview(null)}>{tr('Đóng', 'Close')}</Button>
          </>
        }
      >
        {docPreview === 'guide' && <PdfViewer url="/templates/tai-lieu-huong-dan-sv-ojt.pdf" />}
        {docPreview === 'proposal_docx' && (
          <div className="bg-white border border-border-steel rounded p-6 sm:p-8 text-on-surface font-serif text-[14px] leading-relaxed max-h-[70vh] overflow-y-auto space-y-4">
            <h3 className="text-center font-bold text-[17px] uppercase">PHIẾU ĐỀ XUẤT DOANH NGHIỆP OJT</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <p>Họ tên SV: ........................................................</p>
              <p>MSSV: ............................................................</p>
              <p>Ngành học: .......................................................</p>
              <p>Điện thoại: ......................... Email: ....................</p>
            </div>
            <p>Tôi đã được tuyển dụng thực tập OJT với vị trí: ............................................................................</p>
            <p>tại Công ty: ...........................................................................................................................</p>
            <p>Nội dung công việc sẽ được giao: ................................................................................................</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <p>Số giờ làm việc mỗi tuần: ...................................</p>
              <p>Mức lương (nếu có): ...........................................</p>
            </div>
            <p className="font-bold pt-2 border-t border-border-hairline">Thông tin doanh nghiệp</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <p>Địa chỉ: ...........................................................</p>
              <p>Website: ..........................................................</p>
              <p>Quốc tịch công ty: ..............................................</p>
              <p>Quy mô: ...........................................................</p>
              <p className="sm:col-span-2">Lĩnh vực hoạt động: ...........................................................................................................</p>
              <p>Người liên hệ: ....................................................</p>
              <p>Chức danh: ........................................................</p>
              <p>Điện thoại: ........................................................</p>
              <p>Email: ..............................................................</p>
            </div>
            <p className="italic pt-2">Tôi đã nắm rõ quy định về OJT, đồng thời đã thông tin đầy đủ cho Doanh nghiệp về việc phải tuân thủ đúng yêu cầu và quy định OJT của Nhà trường.</p>
            <p>Kính mong trường chấp thuận cho tôi thực tập OJT tại Doanh nghiệp này.</p>
            <div className="text-right pt-4 pr-8">
              <p className="font-bold">Ký tên</p>
              <p className="mt-10">___________________________</p>
            </div>
          </div>
        )}
        {docPreview === 'mou_docx' && (
          <div className="bg-white border border-border-steel rounded p-6 sm:p-8 text-on-surface font-serif text-[14px] leading-relaxed max-h-[70vh] overflow-y-auto space-y-3">
            <div className="text-center">
              <p className="font-bold uppercase">CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</p>
              <p className="font-bold">Độc lập - Tự do - Hạnh phúc</p>
              <p>------------ o 0 o --------------</p>
              <h3 className="font-bold text-[16px] uppercase mt-2">THOẢ THUẬN HỢP TÁC</h3>
              <p>Số: ......../2026/FU-TT-OJT</p>
            </div>
            <p>Hôm nay, ngày ... tháng ... năm 2026 tại Phân hiệu Trường Đại học FPT tại thành phố Hồ Chí Minh, chúng tôi gồm:</p>
            <p><strong>Bên A:</strong> ...............................................................................................................................</p>
            <p>Địa chỉ: ......................................................... Điện thoại: .................... Email: ....................</p>
            <p>Đại diện: ....................................................... Chức vụ: ...................................................</p>
            <p><strong>Bên B: PHÂN HIỆU TRƯỜNG ĐẠI HỌC FPT TẠI THÀNH PHỐ HỒ CHÍ MINH</strong></p>
            <p>Địa chỉ: Lô E2a-7, Đường D1, Khu Công nghệ cao, Phường Tăng Nhơn Phú, TP. Hồ Chí Minh</p>
            <p>Điện thoại: 0934.177713 — Đại diện: Ông Trần Tuấn Anh (Chức vụ: Phó Giám đốc FPTU HCM)</p>
            <p>cùng thống nhất ký kết thoả thuận hợp tác với các nội dung sau:</p>
            <p><strong>Điều 1: Điều khoản chung</strong> — Hai bên hợp tác triển khai cho sinh viên Trường Đại học FPT thực tập tại Văn phòng làm việc của Bên A: hướng dẫn chuyên môn, nghiệp vụ và tạo điều kiện cho sinh viên học việc, làm việc như nhân viên tại Bên A.</p>
            <p><strong>Điều 2: Nội dung hợp tác</strong> — (2.1) Cung cấp môi trường thực tế (OJT): Bên A tiếp nhận, tạo điều kiện cơ sở vật chất, cắt cử cán bộ hướng dẫn, bố trí công việc theo chuyên ngành, hỗ trợ kinh phí theo chính sách công ty (nếu có). (2.2) Phương thức phối hợp: Hai bên cử cán bộ đầu mối, lập báo cáo kết quả OJT bằng văn bản và định kỳ rà soát nội dung hợp tác.</p>
            <p><strong>Điều 3: Trách nhiệm và quyền hạn của mỗi bên</strong> — Bên A quản lý, phân công công việc và tổng hợp kết quả đánh giá sinh viên (bản cứng) gửi Bên B sau khi kết thúc đợt thực tập. Bên B cung cấp thông tin ngành học, hồ sơ sinh viên và giải quyết các vấn đề phát sinh từ phía sinh viên.</p>
            <p><strong>Điều 4: Các điều khoản khác</strong> — Thỏa thuận có hiệu lực kể từ ngày ký, lập thành 02 bản, mỗi bên giữ 01 bản có giá trị pháp lý như nhau.</p>
            <div className="grid grid-cols-2 gap-4 text-center pt-4 font-bold">
              <div>ĐẠI DIỆN BÊN A<p className="mt-10 font-normal">................................</p></div>
              <div>ĐẠI DIỆN BÊN B<p className="mt-10 font-normal">Trần Tuấn Anh</p></div>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}

/* ================= 2. Wizard Tạo / Sửa Đề xuất 4 bước ================= */
type FormState = {
  conditionType: 'ACTIVE_PROJECT' | 'VNR500_OR_MNC'
  timeConditionConfirmed: boolean
  mouAgreementConfirmed: boolean
  deferMou: boolean
  studentCommitmentConfirmed: boolean
  companyName: string
  positionTitle: string
  jobDescription: string
  weeklyHours: number
  salaryText: string
  companyAddress: string
  companyWebsite: string
  companyNationality: string
  companySize: string
  industryField: string
  contactName: string
  contactTitle: string
  contactPhone: string
  contactEmail: string
}

const emptyForm: FormState = {
  conditionType: 'ACTIVE_PROJECT',
  timeConditionConfirmed: false,
  mouAgreementConfirmed: false,
  deferMou: false,
  studentCommitmentConfirmed: false,
  companyName: '',
  positionTitle: '',
  jobDescription: '',
  weeklyHours: 40,
  salaryText: '',
  companyAddress: '',
  companyWebsite: '',
  companyNationality: 'Việt Nam',
  companySize: '',
  industryField: '',
  contactName: '',
  contactTitle: '',
  contactPhone: '',
  contactEmail: '',
}

export function ProposalEditorPage() {
  const { proposalId } = useParams()
  const nav = useNavigate()
  const { tr } = useI18n()
  const [step, setStep] = useState(1)
  const [activeId, setActiveId] = useState<number | null>(() => (proposalId ? Number(proposalId) : null))
  const [form, setForm] = useState<FormState>(emptyForm)
  const [docs, setDocs] = useState<ProposalDoc[]>([])
  const [uploadingType, setUploadingType] = useState<string | null>(null)

  const profQ = useQuery({ queryKey: ['profile'], queryFn: () => get<any>('/students/me/profile') })
  const detailQ = useQuery({
    queryKey: ['proposal', activeId],
    queryFn: () => get<ProposalDetail>(`/proposals/${activeId}`),
    enabled: !!activeId,
  })

  useEffect(() => {
    const d = detailQ.data
    if (!d) return
    setForm({
      conditionType: d.conditionType,
      timeConditionConfirmed: d.timeConditionConfirmed,
      mouAgreementConfirmed: d.mouAgreementConfirmed,
      deferMou: d.deferMou,
      studentCommitmentConfirmed: d.studentCommitmentConfirmed,
      companyName: d.companyName,
      positionTitle: d.positionTitle,
      jobDescription: d.jobDescription,
      weeklyHours: d.weeklyHours,
      salaryText: d.salaryText ?? '',
      companyAddress: d.companyAddress,
      companyWebsite: d.companyWebsite ?? '',
      companyNationality: d.companyNationality ?? '',
      companySize: d.companySize ?? '',
      industryField: d.industryField,
      contactName: d.contactName,
      contactTitle: d.contactTitle ?? '',
      contactPhone: d.contactPhone,
      contactEmail: d.contactEmail,
    })
    setDocs(d.documents ?? [])
  }, [detailQ.data])

  const saveDraft = useAct(async () => {
    const payload = { ...form, weeklyHours: Number(form.weeklyHours) || 40 }
    if (activeId) return await put<ProposalDetail>(`/proposals/${activeId}`, payload)
    return await post<ProposalDetail>('/students/me/proposals', payload)
  }, {
    ok: tr('Đã lưu bản nháp đề xuất', 'Proposal draft saved'),
    invalidate: [['my-proposals']],
    onDone: (res) => {
      setActiveId(res.enterpriseProposalId)
      setDocs(res.documents ?? [])
    },
  })

  const submitAct = useAct(async () => {
    const saved = activeId
      ? await put<ProposalDetail>(`/proposals/${activeId}`, { ...form, weeklyHours: Number(form.weeklyHours) || 40 })
      : await post<ProposalDetail>('/students/me/proposals', { ...form, weeklyHours: Number(form.weeklyHours) || 40 })
    setActiveId(saved.enterpriseProposalId)
    return await post<ProposalDetail>(`/proposals/${saved.enterpriseProposalId}/submit`)
  }, {
    ok: tr('Đã nộp hồ sơ đề xuất lên P. QHDN', 'Proposal submitted to Industry Relations'),
    invalidate: [['my-proposals'], ['profile']],
    onDone: (res) => nav(`/student/proposals/${res.enterpriseProposalId}`),
  })

  const uploadDoc = async (docType: 'PROPOSAL_FORM' | 'MOU' | 'EVIDENCE', file?: File | null) => {
    if (!file) return
    if (!/\.(pdf|jpg|jpeg|png)$/i.test(file.name)) {
      toast.error(tr('Chỉ nhận tệp .pdf, .jpg hoặc .png', 'Only .pdf, .jpg, or .png files are accepted'))
      return
    }
    if (file.size > 10 * 1024 * 1024) {
      toast.error(tr('Dung lượng tối đa 10 MB', 'Max file size is 10 MB'))
      return
    }
    try {
      setUploadingType(docType)
      let targetId = activeId
      if (!targetId) {
        const created = await post<ProposalDetail>('/students/me/proposals', { ...form, weeklyHours: Number(form.weeklyHours) || 40 })
        targetId = created.enterpriseProposalId
        setActiveId(targetId)
      }
      const fd = new FormData()
      fd.append('documentType', docType)
      fd.append('file', file)
      const uploaded = (await http.post(`/proposals/${targetId}/documents`, fd)).data.data as ProposalDoc
      setDocs((prev) => [uploaded, ...prev])
      toast.success(tr('Đã tải tài liệu lên', 'Document uploaded'))
    } catch (e: any) {
      toast.error(e?.response?.data?.message ?? tr('Tải tài liệu thất bại', 'Upload failed'))
    } finally {
      setUploadingType(null)
    }
  }

  const removeDoc = async (docId: number) => {
    if (!activeId) return
    try {
      await http.delete(`/proposals/${activeId}/documents/${docId}`)
      setDocs((prev) => prev.filter((d) => d.proposalDocumentId !== docId))
      toast.success(tr('Đã xóa tài liệu', 'Document removed'))
    } catch (e: any) {
      toast.error(e?.response?.data?.message ?? tr('Không thể xóa tài liệu', 'Cannot delete document'))
    }
  }

  const step1Valid = form.timeConditionConfirmed && form.mouAgreementConfirmed
  const step2Valid = !!(
    form.companyName.trim() && form.positionTitle.trim() && form.jobDescription.trim() &&
    form.weeklyHours >= 1 && form.weeklyHours <= 80 && form.companyAddress.trim() &&
    form.industryField.trim() && form.contactName.trim() && form.contactPhone.trim() &&
    form.contactEmail.trim() && form.studentCommitmentConfirmed
  )
  const hasProposalForm = docs.some((d) => d.documentType === 'PROPOSAL_FORM')
  const hasEvidence = docs.some((d) => d.documentType === 'EVIDENCE')
  const hasMou = docs.some((d) => d.documentType === 'MOU')
  const step3Valid = hasProposalForm && hasEvidence && (hasMou || form.deferMou)

  const set = <K extends keyof FormState>(k: K, v: FormState[K]) => setForm((prev) => ({ ...prev, [k]: v }))
  const prof = profQ.data

  const canGoStep = (target: number) => {
    if (target <= step) return true
    if (target === 2) return step1Valid
    if (target === 3) return step1Valid && step2Valid
    if (target === 4) return step1Valid && step2Valid && step3Valid
    return false
  }

  const stepsMeta = [
    [1, tr('Điều kiện (Mục 5.1)', 'Conditions (5.1)'), step1Valid],
    [2, tr('Phiếu đề xuất OJT', 'Proposal Form'), step2Valid],
    [3, tr('Hồ sơ & MOU (Mục 5.2)', 'Documents & MOU'), step3Valid],
    [4, tr('Xác nhận & Nộp', 'Review & Submit'), step1Valid && step2Valid && step3Valid],
  ] as const

  const dlRow = (k: string, v: React.ReactNode) => (
    <div className="py-2.5 px-gutter-md grid grid-cols-1 sm:grid-cols-12 gap-1 sm:gap-4 border-b last:border-b-0 border-border-hairline text-body-md">
      <dt className="sm:col-span-4 font-label text-label-md text-on-surface-muted">{k}</dt>
      <dd className="sm:col-span-8 text-on-surface break-words">{v || '—'}</dd>
    </div>
  )

  return (
    <div className="w-full max-w-[960px] mx-auto flex flex-col gap-gutter-md font-body">
      <div>
        <Link to="/student/proposals" className="inline-flex items-center gap-1.5 font-label text-label-md text-on-surface-secondary hover:text-primary">
          <Icon name="arrow_back" className="text-[18px]" />{tr('Quay lại Trung tâm Đề xuất OJT', 'Back to Proposals')}
        </Link>
      </div>

      <PageHeader
        title={activeId ? tr('Chỉnh sửa Hồ sơ Đề xuất Doanh nghiệp', 'Edit Enterprise Proposal') : tr('Hồ sơ Đề xuất Doanh nghiệp OJT', 'Enterprise OJT Proposal')}
        subtitle={tr('Thực hiện tuần tự 4 bước để gửi P. Quan hệ Doanh nghiệp thẩm định (7 ngày làm việc).', 'Complete all 4 steps sequentially for Industry Relations review (7 business days).')}
      />

      {/* Stepper hành chính gọn, nghiêm túc */}
      <nav aria-label="Wizard steps" className="bg-surface border border-border-steel rounded-md grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-border-hairline overflow-hidden">
        {stepsMeta.map(([num, label, valid]) => {
          const active = step === num
          const passed = step > num && valid
          const clickable = canGoStep(num)
          return (
            <button
              key={num}
              type="button"
              disabled={!clickable}
              onClick={() => clickable && setStep(num)}
              className={`px-gutter-md py-3 flex items-center gap-2.5 text-left transition-colors ${
                active
                  ? 'bg-primary-tint/60 border-b-2 lg:border-b-2 border-b-primary'
                  : clickable
                    ? 'hover:bg-surface-subtle'
                    : 'opacity-50 cursor-not-allowed bg-surface-subtle/40'
              }`}
            >
              <span className={`inline-flex items-center justify-center w-6 h-6 rounded-full font-label text-label-sm shrink-0 ${
                active
                  ? 'bg-primary text-on-primary'
                  : passed
                    ? 'bg-success text-white'
                    : 'bg-surface-subtle border border-border-steel text-on-surface-muted'
              }`}>
                {passed ? <Icon name="check" className="text-[14px]" /> : num}
              </span>
              <span className={`font-label text-label-md truncate ${active ? 'text-primary' : 'text-on-surface'}`}>{label}</span>
            </button>
          )
        })}
      </nav>

      {/* Step 1 */}
      {step === 1 && (
        <section className={`${cardCls} p-gutter-lg flex flex-col gap-gutter-md`}>
          <div className="pb-gutter-sm border-b border-border-hairline">
            <h2 className="font-headline text-headline-sm text-on-surface">{tr('Bước 1: Xác nhận 3 điều kiện đề xuất (Mục 5.1)', 'Step 1: Verify 3 Mandatory Conditions (Section 5.1)')}</h2>
            <p className="text-body-md text-on-surface-muted mt-0.5">{tr('Nhà trường chỉ xem xét các hồ sơ đề xuất đáp ứng đủ cả 3 điều kiện dưới đây.', 'Proposals are only reviewed when all 3 conditions below are met.')}</p>
          </div>

          <div className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{tr('Điều kiện 1: Đối tượng doanh nghiệp', 'Condition 1: Enterprise Eligibility')} <span className="text-error">*</span></span>
            <div className="border border-border-steel rounded-md divide-y divide-border-hairline overflow-hidden">
              {([
                ['ACTIVE_PROJECT', tr('Sinh viên đang tham gia thực hiện các dự án thực tế của doanh nghiệp', 'Participating in real enterprise projects'), tr('Nội dung công việc được giao phù hợp với ngành đào tạo (kèm Hợp đồng, Bản mô tả dự án có xác nhận DN hoặc Thư giới thiệu của Giảng viên).', 'Assigned work matches your major (supported by Contract, confirmed Project Description, or Lecturer Referral).')],
                ['VNR500_OR_MNC', tr('Sinh viên đang làm việc, thực tập tại doanh nghiệp lớn (VNR500 / Tập đoàn / Đa quốc gia)', 'Working/interning at VNR500 / Corporation / MNC'), tr('Doanh nghiệp thuộc danh sách VNR500 (vnr500.com.vn) hoặc trực thuộc các tổ chức, tập đoàn, công ty đa quốc gia.', 'Listed in VNR500 (vnr500.com.vn) or affiliated with multinational corporations/organizations.')],
              ] as const).map(([val, title, desc]) => {
                const checked = form.conditionType === val
                return (
                  <label key={val} className={`flex items-start gap-3 p-gutter-md cursor-pointer transition-colors ${checked ? 'bg-primary-tint/35' : 'bg-surface hover:bg-surface-subtle/60'}`}>
                    <input type="radio" name="conditionType" className="mt-1 accent-primary" checked={checked} onChange={() => set('conditionType', val)} />
                    <div className="flex flex-col gap-0.5">
                      <span className="font-label text-label-md text-on-surface">{title}</span>
                      <span className="text-body-md text-on-surface-secondary">{desc}</span>
                    </div>
                  </label>
                )
              })}
            </div>
          </div>

          <div className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{tr('Điều kiện 2 & 3: Thời gian & Sự đồng thuận hợp tác', 'Conditions 2 & 3: Schedule & Cooperation Agreement')} <span className="text-error">*</span></span>
            <div className="border border-border-steel rounded-md divide-y divide-border-hairline overflow-hidden">
              <label className="flex items-start gap-3 p-gutter-md cursor-pointer hover:bg-surface-subtle/60">
                <input type="checkbox" className="mt-1 accent-primary" checked={form.timeConditionConfirmed} onChange={(e) => set('timeConditionConfirmed', e.target.checked)} />
                <div className="flex flex-col gap-0.5">
                  <span className="font-label text-label-md text-on-surface">{tr('Điều kiện 2: Thời gian làm việc phù hợp yêu cầu học kỳ OJT', 'Condition 2: Schedule matches OJT term requirements')}</span>
                  <span className="text-body-md text-on-surface-secondary">{tr('Đảm bảo phù hợp về thời gian theo yêu cầu của học kỳ OJT tương ứng và có minh chứng thể hiện thời gian làm việc, thực tập gửi kèm.', 'Matches the corresponding OJT term schedule with supporting duration proof.')}</span>
                </div>
              </label>

              <label className="flex items-start gap-3 p-gutter-md cursor-pointer hover:bg-surface-subtle/60">
                <input type="checkbox" className="mt-1 accent-primary" checked={form.mouAgreementConfirmed} onChange={(e) => set('mouAgreementConfirmed', e.target.checked)} />
                <div className="flex flex-col gap-0.5">
                  <span className="font-label text-label-md text-on-surface">{tr('Điều kiện 3: Sự đồng thuận hợp tác của doanh nghiệp (MOU)', 'Condition 3: Enterprise MOU & evaluation agreement')}</span>
                  <span className="text-body-md text-on-surface-secondary">{tr('Doanh nghiệp đã được thông tin đầy đủ, chấp thuận nội dung hợp tác qua Biên bản thỏa thuận (MOU) và phối hợp quản lý, đánh giá sinh viên.', 'Enterprise agrees to OJT terms via MOU and coordinates student management and evaluation.')}</span>
                </div>
              </label>
            </div>
          </div>

          <div className="flex justify-end pt-gutter-sm border-t border-border-hairline">
            <Button disabled={!step1Valid} icon="arrow_forward" className="flex-row-reverse" onClick={() => setStep(2)}>{tr('Tiếp tục: Phiếu đề xuất', 'Next: Proposal Form')}</Button>
          </div>
        </section>
      )}

      {/* Step 2 */}
      {step === 2 && (
        <section className={`${cardCls} p-gutter-lg flex flex-col gap-gutter-md`}>
          <div className="pb-gutter-sm border-b border-border-hairline">
            <h2 className="font-headline text-headline-sm text-on-surface">{tr('Bước 2: Phiếu đề xuất Doanh nghiệp OJT', 'Step 2: Enterprise OJT Proposal Form')}</h2>
            <p className="text-body-md text-on-surface-muted mt-0.5">{tr('Điền đầy đủ thông tin vị trí tiếp nhận và doanh nghiệp theo mẫu đơn chính thức.', 'Complete position and enterprise details matching the official proposal form.')}</p>
          </div>

          {prof && (
            <dl className="border border-border-hairline rounded-md bg-surface-subtle/50 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-border-hairline">
              <div className="p-3"><dt className="font-label text-label-sm text-on-surface-muted">{tr('Họ và tên SV', 'Full Name')}</dt><dd className="font-label text-label-md text-on-surface mt-0.5">{prof.fullName}</dd></div>
              <div className="p-3"><dt className="font-label text-label-sm text-on-surface-muted">MSSV</dt><dd className="font-mono text-body-md text-on-surface mt-0.5">{prof.studentCode}</dd></div>
              <div className="p-3"><dt className="font-label text-label-sm text-on-surface-muted">{tr('Ngành học', 'Major')}</dt><dd className="text-body-md text-on-surface mt-0.5 truncate" title={prof.major?.majorName}>{prof.major?.majorName ? String(prof.major.majorName).replace(/\s*\(.*\)$/, '') : '—'}</dd></div>
              <div className="p-3"><dt className="font-label text-label-sm text-on-surface-muted">Email</dt><dd className="text-body-md text-on-surface mt-0.5 truncate">{prof.email ?? '—'}</dd></div>
            </dl>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm">
            <Field label={tr('Tên Công ty / Doanh nghiệp', 'Company Name')} required><Input value={form.companyName} onChange={(e) => set('companyName', e.target.value)} placeholder={tr('VD: Công ty TNHH ABC', 'e.g. ABC Co., Ltd')} /></Field>
            <Field label={tr('Vị trí tuyển dụng thực tập', 'Internship Position')} required><Input value={form.positionTitle} onChange={(e) => set('positionTitle', e.target.value)} placeholder={tr('VD: Backend Developer Intern', 'e.g. Backend Developer Intern')} /></Field>
            <div className="md:col-span-2">
              <Field label={tr('Nội dung công việc sẽ được giao', 'Assigned Job Description')} required>
                <Textarea rows={3} value={form.jobDescription} onChange={(e) => set('jobDescription', e.target.value)} placeholder={tr('Mô tả chi tiết các đầu việc, dự án và công nghệ sẽ tham gia...', 'Describe tasks, projects, and technologies...')} />
              </Field>
            </div>
            <Field label={tr('Số giờ làm việc mỗi tuần', 'Weekly Working Hours')} required><Input type="number" min={1} max={80} value={form.weeklyHours} onChange={(e) => set('weeklyHours', Number(e.target.value))} /></Field>
            <Field label={tr('Mức lương / Trợ cấp (nếu có)', 'Salary / Allowance (if any)')}><Input value={form.salaryText} onChange={(e) => set('salaryText', e.target.value)} placeholder={tr('VD: 5.000.000 VNĐ/tháng hoặc Không', 'e.g. 5,000,000 VND/month')} /></Field>

            <div className="md:col-span-2 pt-gutter-sm mt-1 border-t border-border-hairline"><h3 className="font-label text-label-lg text-on-surface">{tr('Thông tin Doanh nghiệp & Người liên hệ', 'Company & Contact Details')}</h3></div>
            <div className="md:col-span-2"><Field label={tr('Địa chỉ doanh nghiệp', 'Company Address')} required><Input value={form.companyAddress} onChange={(e) => set('companyAddress', e.target.value)} /></Field></div>
            <Field label="Website"><Input value={form.companyWebsite} onChange={(e) => set('companyWebsite', e.target.value)} placeholder="https://..." /></Field>
            <Field label={tr('Lĩnh vực hoạt động', 'Industry Field')} required><Input value={form.industryField} onChange={(e) => set('industryField', e.target.value)} placeholder={tr('VD: Công nghệ thông tin / AI', 'e.g. Information Technology / AI')} /></Field>
            <Field label={tr('Quốc tịch công ty', 'Company Nationality')}><Input value={form.companyNationality} onChange={(e) => set('companyNationality', e.target.value)} /></Field>
            <Field label={tr('Quy mô nhân sự', 'Company Size')}><Input value={form.companySize} onChange={(e) => set('companySize', e.target.value)} placeholder={tr('VD: 100–500 nhân viên', 'e.g. 100–500 employees')} /></Field>
            <Field label={tr('Người liên hệ', 'Contact Person')} required><Input value={form.contactName} onChange={(e) => set('contactName', e.target.value)} /></Field>
            <Field label={tr('Chức danh người liên hệ', 'Contact Title')}><Input value={form.contactTitle} onChange={(e) => set('contactTitle', e.target.value)} placeholder={tr('VD: HR Manager / Tech Lead', 'e.g. HR Manager / Tech Lead')} /></Field>
            <Field label={tr('Số điện thoại liên hệ', 'Contact Phone')} required><Input value={form.contactPhone} onChange={(e) => set('contactPhone', e.target.value)} /></Field>
            <Field label={tr('Email người liên hệ', 'Contact Email')} required><Input type="email" value={form.contactEmail} onChange={(e) => set('contactEmail', e.target.value)} /></Field>
          </div>

          <label className="flex items-start gap-3 p-gutter-md rounded-md border border-border-steel bg-surface-subtle/60 cursor-pointer">
            <input type="checkbox" className="mt-1 accent-primary" checked={form.studentCommitmentConfirmed} onChange={(e) => set('studentCommitmentConfirmed', e.target.checked)} />
            <span className="text-body-md text-on-surface">
              {tr('Tôi đã nắm rõ quy định về OJT, đồng thời đã thông tin đầy đủ cho Doanh nghiệp về việc phải tuân thủ đúng yêu cầu và quy định OJT của Nhà trường.', 'I understand the OJT regulations and have informed the Enterprise of all university OJT requirements.')}
            </span>
          </label>

          <div className="flex flex-wrap items-center justify-between gap-gutter-sm pt-gutter-sm border-t border-border-hairline">
            <div className="flex items-center gap-gutter-sm">
              <Button variant="secondary" onClick={() => setStep(1)}>{tr('Quay lại', 'Back')}</Button>
              <Button
                variant="secondary"
                icon="bolt"
                onClick={() => setForm((prev) => ({
                  ...prev,
                  companyName: 'Công ty TNHH Bosch Global Software Technologies Việt Nam',
                  positionTitle: 'AI & Backend Engineering Intern',
                  jobDescription: '- Tham gia phát triển hệ thống xử lý dữ liệu và API bằng .NET / Python.\n- Phối hợp cùng đội ngũ kỹ sư kiểm thử, tối ưu hiệu năng và triển khai CI/CD.\n- Báo cáo tiến độ công việc hàng tuần cho Tech Lead hướng dẫn.',
                  weeklyHours: 40,
                  salaryText: '6.500.000 VNĐ/tháng',
                  companyAddress: 'Tầng 14, Tòa nhà Etown 2, 364 Cộng Hòa, P.13, Q. Tân Bình, TP.HCM',
                  companyWebsite: 'https://www.bosch-softwaretechnologies.com',
                  companyNationality: 'Đức (Đa quốc gia)',
                  companySize: '1.000+ nhân viên',
                  industryField: 'Công nghệ thông tin / Phần mềm nhúng & AI',
                  contactName: 'Nguyễn Minh Hoàng',
                  contactTitle: 'Talent Acquisition Lead',
                  contactPhone: '0908123456',
                  contactEmail: 'hoang.nguyen@bosch-vn.example.com',
                  studentCommitmentConfirmed: true,
                }))}
              >
                {tr('Điền nhanh', 'Auto-fill')}
              </Button>
            </div>
            <div className="flex gap-gutter-sm">
              <Button variant="secondary" loading={saveDraft.isPending} disabled={!step2Valid} onClick={() => saveDraft.mutate()}>{tr('Lưu nháp', 'Save Draft')}</Button>
              <Button disabled={!step2Valid} icon="arrow_forward" className="flex-row-reverse" onClick={() => setStep(3)}>{tr('Tiếp tục: Hồ sơ đính kèm', 'Next: Documents')}</Button>
            </div>
          </div>
        </section>
      )}

      {/* Step 3 */}
      {step === 3 && (
        <section className={`${cardCls} p-gutter-lg flex flex-col gap-gutter-md`}>
          <div className="pb-gutter-sm border-b border-border-hairline flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="font-headline text-headline-sm text-on-surface">{tr('Bước 3: Hồ sơ & Tài liệu đính kèm (Mục 5.2)', 'Step 3: Documents & Evidence (Section 5.2)')}</h2>
              <p className="text-body-md text-on-surface-muted mt-0.5">{tr('Định dạng PDF, JPG hoặc PNG, dung lượng tối đa 10 MB mỗi tệp.', 'Accepts PDF, JPG, or PNG files, maximum 10 MB per file.')}</p>
            </div>
          </div>

          <div className="border border-border-steel rounded-md overflow-hidden divide-y divide-border-hairline">
            {([
              ['PROPOSAL_FORM', tr('1. Đơn đề xuất doanh nghiệp OJT', '1. Enterprise Proposal Form'), tr('Bắt buộc · 01 bản scan có chữ ký sinh viên.', 'Required · 1 signed scanned copy.'), docs.filter((d) => d.documentType === 'PROPOSAL_FORM')],
              ['EVIDENCE', tr('2. Tài liệu minh chứng 3 điều kiện (Mục 5.1)', '2. Supporting Evidence (Section 5.1)'), tr('Bắt buộc · Hợp đồng, Mô tả dự án có xác nhận DN, Thư GV hoặc xác nhận thời gian.', 'Required · Contract, Project confirmation, Lecturer referral, or Duration proof.'), docs.filter((d) => d.documentType === 'EVIDENCE')],
              ['MOU', tr('3. Biên bản thỏa thuận hợp tác (MOU)', '3. OJT MOU Agreement'), tr('02 bản theo mẫu · Có thể bổ sung sau khi được P. QHDN phê duyệt.', '2 copies per template · Can be supplemented post-approval.'), docs.filter((d) => d.documentType === 'MOU')],
            ] as const).map(([dtype, title, desc, list]) => (
              <div key={dtype} className="p-gutter-md flex flex-col gap-gutter-sm bg-surface">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                  <div>
                    <div className="font-label text-label-md text-on-surface">{title}</div>
                    <div className="text-body-md text-on-surface-muted">{desc}</div>
                  </div>
                  <label className="cursor-pointer inline-flex items-center justify-center gap-1.5 h-9 px-3.5 rounded border border-border-steel bg-surface-subtle hover:bg-surface font-label text-label-sm text-on-surface shrink-0">
                    <Icon name={uploadingType === dtype ? 'progress_activity' : 'upload_file'} className={`text-[17px] text-primary ${uploadingType === dtype ? 'animate-spin' : ''}`} />
                    <span>{uploadingType === dtype ? tr('Đang tải…', 'Uploading…') : tr('Tải tệp lên', 'Upload file')}</span>
                    <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { uploadDoc(dtype, e.target.files?.[0]); e.target.value = '' }} />
                  </label>
                </div>

                {list.length > 0 && (
                  <div className="bg-surface-subtle/60 border border-border-hairline rounded divide-y divide-border-hairline">
                    {list.map((d) => (
                      <div key={d.proposalDocumentId} className="px-3 py-2 flex items-center justify-between gap-2 text-body-md">
                        <div className="flex items-center gap-2 min-w-0">
                          <Icon name="check_circle" className="text-success text-[16px] shrink-0" />
                          <span className="truncate text-on-surface">{d.originalFileName}</span>
                          <span className="text-label-sm text-on-surface-muted shrink-0 tabular-nums">({fmtSize(d.fileSizeByte)})</span>
                        </div>
                        <button type="button" onClick={() => removeDoc(d.proposalDocumentId)} className="text-error font-label text-label-sm hover:underline shrink-0">{tr('Xóa', 'Delete')}</button>
                      </div>
                    ))}
                  </div>
                )}

                {dtype === 'MOU' && (
                  <label className="flex items-center gap-2 text-body-md text-on-surface-secondary cursor-pointer pt-1">
                    <input type="checkbox" className="accent-primary" checked={form.deferMou} onChange={(e) => set('deferMou', e.target.checked)} />
                    <span>{tr('Chưa có bản scan MOU lúc này — Bổ sung sau khi được P. QHDN phê duyệt.', 'Defer MOU upload — Will supplement after P. QHDN approval.')}</span>
                  </label>
                )}
              </div>
            ))}
          </div>

          <div className="flex items-center justify-between pt-gutter-sm border-t border-border-hairline">
            <Button variant="secondary" onClick={() => setStep(2)}>{tr('Quay lại', 'Back')}</Button>
            <Button disabled={!step3Valid} icon="arrow_forward" className="flex-row-reverse" onClick={() => setStep(4)}>{tr('Tiếp tục: Xác nhận & Nộp', 'Next: Review & Submit')}</Button>
          </div>
        </section>
      )}

      {/* Step 4 */}
      {step === 4 && (
        <section className={`${cardCls} p-gutter-lg flex flex-col gap-gutter-md`}>
          <div className="pb-gutter-sm border-b border-border-hairline">
            <h2 className="font-headline text-headline-sm text-on-surface">{tr('Bước 4: Kiểm tra hồ sơ & Nộp lên P. QHDN', 'Step 4: Review Dossier & Submit')}</h2>
            <p className="text-body-md text-on-surface-muted mt-0.5">{tr('Vui lòng rà soát toàn bộ thông tin trước khi xác nhận nộp.', 'Please review all details carefully before submitting.')}</p>
          </div>

          <div className="border border-border-steel rounded-md overflow-hidden">
            <div className="bg-surface-subtle px-gutter-md py-2 border-b border-border-hairline font-label text-label-sm uppercase text-on-surface-muted">
              {tr('1. Điều kiện & Thông tin Doanh nghiệp', '1. Conditions & Enterprise Information')}
            </div>
            <dl>
              {dlRow(tr('Đối tượng DN (Mục 5.1)', 'Eligibility (5.1)'), condLabel(form.conditionType, tr))}
              {dlRow(tr('Công ty / Doanh nghiệp', 'Company Name'), form.companyName)}
              {dlRow(tr('Vị trí thực tập', 'Position'), form.positionTitle)}
              {dlRow(tr('Nội dung công việc', 'Job Description'), <span className="whitespace-pre-line">{form.jobDescription}</span>)}
              {dlRow(tr('Thời lượng & Trợ cấp', 'Hours & Allowance'), `${form.weeklyHours}h/tuần${form.salaryText ? ` · ${form.salaryText}` : ''}`)}
              {dlRow(tr('Địa chỉ & Lĩnh vực', 'Address & Industry'), `${form.companyAddress} · ${form.industryField}`)}
              {dlRow(tr('Người liên hệ DN', 'Contact Person'), [form.contactName, form.contactTitle, form.contactPhone, form.contactEmail].filter(Boolean).join(' · '))}
              {dlRow(tr('Tài liệu đính kèm', 'Attached Documents'), `${docs.length} tệp${form.deferMou ? tr(' (Bổ sung MOU sau khi duyệt)', ' (MOU deferred)') : ''}`)}
            </dl>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-gutter-sm pt-gutter-sm border-t border-border-hairline">
            <Button variant="secondary" onClick={() => setStep(3)}>{tr('Quay lại', 'Back')}</Button>
            <div className="flex gap-gutter-sm">
              <Button variant="secondary" loading={saveDraft.isPending} disabled={!step2Valid} onClick={() => saveDraft.mutate()}>{tr('Lưu nháp', 'Save Draft')}</Button>
              <Button icon="send" loading={submitAct.isPending} disabled={!step1Valid || !step2Valid || !step3Valid} onClick={() => submitAct.mutate()}>
                {tr('Nộp hồ sơ lên P. QHDN', 'Submit Proposal')}
              </Button>
            </div>
          </div>
        </section>
      )}
    </div>
  )
}

/* ================= 3. Chi tiết Hồ sơ Đề xuất & Bổ sung MOU ================= */
export function ProposalDetailPage() {
  const { proposalId } = useParams()
  const nav = useNavigate()
  const { tr } = useI18n()
  const q = useQuery({ queryKey: ['proposal', proposalId], queryFn: () => get<ProposalDetail>(`/proposals/${proposalId}`) })
  const [preview, setPreview] = useState<{ url: string; contentType: string; name: string } | null>(null)
  const [uploading, setUploading] = useState(false)

  const openDoc = async (doc: ProposalDoc) => {
    try {
      const res = await get<{ signedUrl: string }>(`/proposals/${proposalId}/documents/${doc.proposalDocumentId}/signed-url`)
      setPreview({ url: res.signedUrl, contentType: doc.contentType, name: doc.originalFileName })
    } catch (e: any) {
      toast.error(e?.response?.data?.message ?? tr('Không thể mở tài liệu', 'Cannot open document'))
    }
  }

  const uploadSupplement = async (docType: 'PROPOSAL_FORM' | 'MOU' | 'EVIDENCE', file?: File | null) => {
    if (!file) return
    try {
      setUploading(true)
      const fd = new FormData()
      fd.append('documentType', docType)
      fd.append('file', file)
      await http.post(`/proposals/${proposalId}/documents`, fd)
      toast.success(tr('Đã tải lên tài liệu bổ sung', 'Supplement document uploaded'))
      q.refetch()
    } catch (e: any) {
      toast.error(e?.response?.data?.message ?? tr('Tải lên thất bại', 'Upload failed'))
    } finally {
      setUploading(false)
    }
  }

  const resubmit = useAct(() => post(`/proposals/${proposalId}/submit`), {
    ok: tr('Đã gửi lại hồ sơ lên P. QHDN', 'Proposal resubmitted'),
    invalidate: [['proposal', proposalId!], ['my-proposals']],
  })

  const withdraw = useAct(() => post(`/proposals/${proposalId}/withdraw`), {
    ok: tr('Đã rút hồ sơ đề xuất', 'Proposal withdrawn'),
    invalidate: [['proposal', proposalId!], ['my-proposals']],
    onDone: () => nav('/student/proposals'),
  })

  return (
    <div className="w-full max-w-[1160px] mx-auto flex flex-col gap-gutter-md font-body">
      <div>
        <Link to="/student/proposals" className="inline-flex items-center gap-1.5 font-label text-label-md text-on-surface-secondary hover:text-primary">
          <Icon name="arrow_back" className="text-[18px]" />{tr('Quay lại danh sách đề xuất', 'Back to proposals')}
        </Link>
      </div>

      <Async q={q}>{(p) => {
        const canEdit = p.proposalStatus === 'DRAFT' || p.proposalStatus === 'NEED_SUPPLEMENT'
        const canUpload = canEdit || p.proposalStatus === 'APPROVED_PENDING_HARDCOPY'
        const canWithdraw = ['DRAFT', 'SUBMITTED', 'NEED_SUPPLEMENT'].includes(p.proposalStatus)
        const dlItem = (k: string, v: React.ReactNode, boldValue = false) => (
          <div className="py-2.5 px-gutter-md grid grid-cols-1 sm:grid-cols-12 gap-1 sm:gap-3 border-b last:border-b-0 border-border-hairline text-body-md">
            <dt className="sm:col-span-4 font-bold text-on-surface-secondary">{k}</dt>
            <dd className={`sm:col-span-8 text-on-surface break-words ${boldValue ? 'font-bold' : ''}`}>{v || '—'}</dd>
          </div>
        )
        return (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-stretch">
            {/* Cột trái: Thông tin chi tiết hồ sơ */}
            <section className={`lg:col-span-7 h-full ${cardCls} overflow-hidden flex flex-col`}>
              <div className="p-gutter-lg border-b border-border-hairline flex flex-col sm:flex-row sm:items-start sm:justify-between gap-gutter-sm">
                <div className="min-w-0">
                  <h1 className="font-headline text-headline-md text-on-surface">{p.companyName}</h1>
                  <p className="text-body-md text-on-surface-secondary font-bold mt-0.5">{p.positionTitle} · {p.termName}</p>
                </div>
                <div className="shrink-0"><StatusBadge status={p.proposalStatus} /></div>
              </div>

              <dl className="flex-1">
                {dlItem(tr('Điều kiện (Mục 5.1)', 'Condition (5.1)'), condLabel(p.conditionType, tr), true)}
                {dlItem(tr('Thời lượng làm việc', 'Weekly Hours'), `${p.weeklyHours}h / ${tr('tuần', 'week')}`, true)}
                {dlItem(tr('Mức lương / Trợ cấp', 'Allowance'), p.salaryText || '—', true)}
                {dlItem(tr('Lĩnh vực hoạt động', 'Industry'), p.industryField)}
                {dlItem(tr('Địa chỉ doanh nghiệp', 'Address'), p.companyAddress)}
                {(p.companyNationality || p.companySize) && dlItem(
                  tr('Quốc tịch & Quy mô', 'Nationality & Size'),
                  [p.companyNationality, p.companySize].filter(Boolean).join(' · '),
                )}
                {p.companyWebsite && dlItem('Website', <a href={p.companyWebsite} target="_blank" rel="noreferrer" className="text-primary font-bold hover:underline">{p.companyWebsite}</a>)}
                {dlItem(tr('Người liên hệ DN', 'Contact Person'), `${p.contactName}${p.contactTitle ? ` (${p.contactTitle})` : ''}`, true)}
                {dlItem(tr('Thông tin liên hệ', 'Contact Info'), `${p.contactPhone} · ${p.contactEmail}`, true)}
                {dlItem(tr('Nội dung công việc', 'Job Description'), <span className="whitespace-pre-line">{p.jobDescription}</span>)}
              </dl>
            </section>

            {/* Cột phải: Tiến độ thẩm định, Tài liệu & Thao tác */}
            <div className="lg:col-span-5 h-full flex flex-col gap-gutter-md">
              <section className={`${cardCls} p-gutter-lg flex flex-col gap-gutter-sm`}>
                <h2 className="font-headline text-headline-sm text-on-surface">{tr('Trạng thái thẩm định P. QHDN', 'Industry Relations Review')}</h2>
                {p.proposalStatus === 'SUBMITTED' && (
                  <div className="p-3 rounded border border-border-steel border-l-4 border-l-primary bg-surface-subtle/60 text-body-md text-on-surface">
                    <div className="font-label text-label-md text-on-surface">{tr('Đang chờ P. QHDN thẩm định', 'Pending Industry Relations review')}</div>
                    {p.slaDeadlineAt && (
                      <p className="text-on-surface-secondary mt-1 tabular-nums">
                        {tr('Hạn phản hồi dự kiến (7 ngày làm việc):', 'Expected SLA (7 business days):')} <strong className="text-on-surface">{fmtDateTime(p.slaDeadlineAt)}</strong>
                      </p>
                    )}
                  </div>
                )}
                {p.proposalStatus === 'NEED_SUPPLEMENT' && (
                  <div className="p-3 rounded border border-warning-border border-l-4 border-l-warning bg-warning-bg/40 text-body-md text-on-surface">
                    <div className="font-label text-label-md text-warning">{tr('Yêu cầu bổ sung hồ sơ', 'Supplement requested')}</div>
                    <p className="text-on-surface mt-1">{p.reviewNote ?? tr('Vui lòng bổ sung tài liệu còn thiếu.', 'Please upload missing documents.')}</p>
                  </div>
                )}
                {p.proposalStatus === 'APPROVED_PENDING_HARDCOPY' && (
                  <div className="p-3 rounded border border-success-border border-l-4 border-l-success bg-success-bg/40 text-body-md text-on-surface">
                    <div className="font-label text-label-md text-success">{tr('Đã phê duyệt — Chờ nộp bản cứng', 'Approved — Hardcopy pending')}</div>
                    <p className="text-on-surface-secondary mt-1">
                      {tr('Nộp bản cứng (01 Đơn đề xuất + 02 Biên bản MOU có dấu mộc công ty) về Phòng Quan hệ Doanh nghiệp (Phòng 801) để hoàn tất ghi nhận vị trí OJT.', 'Submit hard copies (1 Proposal Form + 2 stamped MOUs) to Room 801 to finalize placement.')}
                    </p>
                  </div>
                )}
                {p.proposalStatus === 'COMPLETED' && (
                  <div className="p-3 rounded border border-success-border border-l-4 border-l-success bg-success-bg/40 text-body-md text-on-surface">
                    <div className="font-label text-label-md text-success">{tr('Hoàn tất ghi nhận vị trí OJT', 'OJT Placement Finalized')}</div>
                    <p className="text-on-surface-secondary mt-1">{tr('Phòng QHDN đã tiếp nhận bản cứng và chốt vị trí thực tập của bạn trong kỳ.', 'Industry Relations has received your hard copies and confirmed your OJT placement.')}</p>
                  </div>
                )}
                {p.proposalStatus === 'REJECTED' && (
                  <div className="p-3 rounded border border-error-border border-l-4 border-l-error bg-error-bg/40 text-body-md text-on-surface">
                    <div className="font-label text-label-md text-error">{tr('Hồ sơ chưa được chấp thuận', 'Proposal rejected')}</div>
                    <p className="text-on-surface mt-1">{p.reviewNote}</p>
                  </div>
                )}
                <div className="text-label-sm text-on-surface-muted tabular-nums flex flex-wrap gap-x-4 gap-y-1 pt-1">
                  {p.submittedAt && <span>{tr('Ngày nộp:', 'Submitted:')} {fmtDateTime(p.submittedAt)}</span>}
                  {p.reviewedAt && <span>{tr('Ngày phản hồi:', 'Reviewed:')} {fmtDateTime(p.reviewedAt)}</span>}
                </div>
              </section>

              <section className={`flex-1 ${cardCls} p-gutter-lg flex flex-col justify-between gap-gutter-md`}>
                <div className="flex flex-col gap-gutter-md">
                <div className="flex flex-wrap items-center justify-between gap-gutter-sm pb-gutter-sm border-b border-border-hairline">
                  <h2 className="font-headline text-headline-sm text-on-surface">{tr('Tài liệu đính kèm', 'Attached Documents')} ({p.documents.length})</h2>
                  {canUpload && (
                    <div className="flex flex-wrap gap-2">
                      <label className="cursor-pointer inline-flex items-center gap-1 h-8 px-2.5 rounded bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm">
                        <Icon name="upload_file" className="text-[15px]" />{uploading ? tr('Đang tải…', 'Uploading…') : tr('+ Bổ sung MOU', '+ MOU')}
                        <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { uploadSupplement('MOU', e.target.files?.[0]); e.target.value = '' }} />
                      </label>
                      <label className="cursor-pointer inline-flex items-center gap-1 h-8 px-2.5 rounded bg-surface border border-border-steel text-on-surface font-label text-label-sm">
                        <Icon name="add" className="text-[15px]" />{tr('+ Minh chứng', '+ Evidence')}
                        <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { uploadSupplement('EVIDENCE', e.target.files?.[0]); e.target.value = '' }} />
                      </label>
                    </div>
                  )}
                </div>

                <div className="divide-y divide-border-hairline border border-border-hairline rounded-md">
                  {p.documents.map((d) => (
                    <div key={d.proposalDocumentId} className="px-3 py-2.5 flex items-center justify-between gap-2">
                      <div className="flex flex-col min-w-0">
                        <span className="font-label text-label-sm text-primary">{docTypeLabel(d.documentType, tr)}</span>
                        <span className="truncate text-body-md text-on-surface">{d.originalFileName} <span className="text-label-sm text-on-surface-muted">({fmtSize(d.fileSizeByte)})</span></span>
                      </div>
                      <Button size="sm" variant="secondary" onClick={() => openDoc(d)}>{tr('Xem', 'View')}</Button>
                    </div>
                  ))}
                </div>
                </div>

                {(canWithdraw || canEdit) && (
                  <div className="flex flex-wrap justify-end gap-gutter-sm pt-gutter-sm border-t border-border-hairline">
                    {canWithdraw && (
                      <Button size="sm" variant="danger" loading={withdraw.isPending} onClick={() => { if (confirm(tr('Rút hồ sơ đề xuất này?', 'Withdraw this proposal?'))) withdraw.mutate() }}>
                        {tr('Rút đề xuất', 'Withdraw')}
                      </Button>
                    )}
                    {canEdit && (
                      <Link to={`/student/proposals/${p.enterpriseProposalId}/edit`}>
                        <Button size="sm" variant="secondary" icon="edit">{tr('Sửa thông tin', 'Edit')}</Button>
                      </Link>
                    )}
                    {canEdit && (
                      <Button size="sm" icon="send" loading={resubmit.isPending} onClick={() => resubmit.mutate()}>
                        {p.proposalStatus === 'NEED_SUPPLEMENT' ? tr('Gửi lại để thẩm định', 'Resubmit') : tr('Nộp hồ sơ', 'Submit')}
                      </Button>
                    )}
                  </div>
                )}
              </section>
            </div>
          </div>
        )
      }}</Async>

      <Modal open={!!preview} title={preview?.name ?? tr('Xem tài liệu', 'View Document')} maxWidth={860} onClose={() => setPreview(null)}
        footer={<Button variant="secondary" onClick={() => setPreview(null)}>{tr('Đóng', 'Close')}</Button>}>
        {preview?.contentType.startsWith('image/')
          ? <img src={preview.url} alt={preview.name} className="max-w-full max-h-[70vh] mx-auto rounded border border-border-hairline" />
          : <PdfViewer url={preview?.url} />}
      </Modal>
    </div>
  )
}
