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

      <Banner tone="info">
        <div className="flex flex-col gap-1">
          <span className="font-label text-label-md">
            {tr('Thời hạn & Quy trình thẩm định P. QHDN', 'Submission Deadline & Industry Relations SLA')}
          </span>
          <span className="text-body-md">
            {tr(
              'Hạn tiếp nhận hồ sơ: Thứ Sáu tuần thứ 12 của học kỳ liền trước kỳ OJT. P. QHDN thẩm định và phản hồi trong vòng 7 ngày làm việc; nếu được chấp thuận, sinh viên nộp bản cứng (01 Đơn đề xuất + 02 MOU) về Phòng 801.',
              'Deadline: Friday of Week 12 of the pre-OJT term. Industry Relations reviews within 7 business days; once approved, submit hard copies (1 Proposal Form + 2 MOUs) to Room 801.',
            )}
          </span>
        </div>
      </Banner>

      <section aria-label={tr('Điều kiện và Biểu mẫu chuẩn', 'Conditions and Official Templates')} className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-md items-stretch">
        <article className={`lg:col-span-7 ${cardCls} p-gutter-lg flex flex-col gap-gutter-sm`}>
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
              {tr('SV đang tham gia dự án thực tế phù hợp ngành (có xác nhận DN / thư GV), HOẶC đang làm việc tại DN thuộc VNR500 / tập đoàn / công ty đa quốc gia.', 'Participating in a major-relevant real project (with company/lecturer confirmation), OR working at a VNR500 / multinational company.')}
            </li>
            <li>
              <strong className="text-on-surface">{tr('Thời gian:', 'Duration:')}</strong>{' '}
              {tr('Đảm bảo phù hợp thời gian học kỳ OJT (14 tuần), có minh chứng đính kèm.', 'Matches the OJT term schedule (14 weeks) with supporting evidence.')}
            </li>
            <li>
              <strong className="text-on-surface">{tr('Đồng thuận hợp tác:', 'Cooperation agreement:')}</strong>{' '}
              {tr('DN đồng ý ký Biên bản thỏa thuận hợp tác (MOU) và phối hợp quản lý, đánh giá SV.', 'Enterprise agrees to sign the OJT MOU and coordinate student evaluation.')}
            </li>
          </ol>
        </article>

        <article className={`lg:col-span-5 ${cardCls} p-gutter-lg flex flex-col justify-between gap-gutter-md`}>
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

  const stepsMeta = [
    [1, tr('Điều kiện (5.1)', 'Conditions (5.1)')],
    [2, tr('Phiếu đề xuất', 'Proposal Form')],
    [3, tr('Hồ sơ & MOU (5.2)', 'Documents & MOU')],
    [4, tr('Xem lại & Nộp', 'Review & Submit')],
  ] as const

  return (
    <div className="w-full max-w-[980px] mx-auto flex flex-col gap-gutter-lg">
      <div>
        <Link to="/student/proposals" className="inline-flex items-center gap-1.5 font-label text-label-md text-on-surface-secondary hover:text-primary">
          <Icon name="arrow_back" className="text-[18px]" />{tr('Quay lại Trung tâm Đề xuất OJT', 'Back to Proposals')}
        </Link>
      </div>

      <PageHeader
        title={activeId ? tr('Chỉnh sửa Hồ sơ Đề xuất DN', 'Edit Enterprise Proposal') : tr('Tạo Hồ sơ Đề xuất Doanh nghiệp OJT', 'New Enterprise OJT Proposal')}
        subtitle={tr('Hoàn thành đủ 4 bước để gửi P. QHDN thẩm định trong 7 ngày làm việc.', 'Complete all 4 steps to submit for 7-business-day review.')}
      />

      {/* Stepper */}
      <nav aria-label="Wizard steps" className="grid grid-cols-2 sm:grid-cols-4 gap-gutter-sm">
        {stepsMeta.map(([num, label]) => {
          const active = step === num
          const done = step > num
          return (
            <button key={num} type="button" onClick={() => setStep(num)}
              className={`p-3 rounded-lg border text-left transition-colors ${active ? 'bg-primary-tint border-primary text-on-primary-tint' : done ? 'bg-success-bg/50 border-success-border text-on-surface' : 'bg-surface border-border-hairline text-on-surface-muted'}`}>
              <div className="font-label text-label-sm uppercase">{tr(`Bước ${num}`, `Step ${num}`)}</div>
              <div className="font-headline text-headline-sm text-on-surface truncate">{label}</div>
            </button>
          )
        })}
      </nav>

      {/* Step 1 */}
      {step === 1 && (
        <section className={`${cardCls} p-gutter-xl flex flex-col gap-gutter-md`}>
          <h2 className="font-headline text-headline-md text-on-surface">{tr('Bước 1: Kiểm tra 3 điều kiện đề xuất (Mục 5.1)', 'Step 1: Verify 3 Mandatory Conditions (Section 5.1)')}</h2>
          <Field label={tr('Điều kiện 1: Đối tượng doanh nghiệp', 'Condition 1: Enterprise Eligibility')} required>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm">
              {([
                ['ACTIVE_PROJECT', tr('Tham gia dự án thực tế của DN', 'Active company project'), tr('Nội dung công việc phù hợp ngành đào tạo (có hợp đồng / xác nhận dự án / thư giới thiệu GV).', 'Role matches major with contract, project confirmation, or lecturer referral.')],
                ['VNR500_OR_MNC', tr('DN thuộc VNR500 / Tập đoàn / Đa quốc gia', 'VNR500 / Corporation / MNC'), tr('Đang làm việc, thực tập tại doanh nghiệp lớn thuộc danh sách vnr500.com.vn hoặc tập đoàn đa quốc gia.', 'Working/interning at a VNR500 company (vnr500.com.vn) or multinational enterprise.')],
              ] as const).map(([val, title, desc]) => (
                <button key={val} type="button" onClick={() => set('conditionType', val)}
                  className={`p-gutter-md rounded-lg border text-left transition-colors ${form.conditionType === val ? 'bg-primary-tint border-primary text-on-primary-tint' : 'bg-surface-canvas border-border-steel hover:bg-surface-subtle'}`}>
                  <div className="font-label text-label-lg text-on-surface">{title}</div>
                  <p className="text-body-md text-on-surface-secondary mt-1">{desc}</p>
                </button>
              ))}
            </div>
          </Field>

          <label className="flex items-start gap-3 p-gutter-md rounded border border-border-hairline bg-surface-canvas cursor-pointer">
            <input type="checkbox" className="mt-1" checked={form.timeConditionConfirmed} onChange={(e) => set('timeConditionConfirmed', e.target.checked)} />
            <div>
              <div className="font-label text-label-md text-on-surface">{tr('Điều kiện 2: Thời gian làm việc phù hợp học kỳ OJT', 'Condition 2: Internship duration matches OJT term')}</div>
              <p className="text-body-md text-on-surface-muted">{tr('Tôi cam kết thời gian thực tập đáp ứng đủ tối thiểu 12–14 tuần theo kế hoạch kỳ OJT và có minh chứng kèm theo.', 'I confirm the duration meets the 12–14 week OJT requirement with supporting proof.')}</p>
            </div>
          </label>

          <label className="flex items-start gap-3 p-gutter-md rounded border border-border-hairline bg-surface-canvas cursor-pointer">
            <input type="checkbox" className="mt-1" checked={form.mouAgreementConfirmed} onChange={(e) => set('mouAgreementConfirmed', e.target.checked)} />
            <div>
              <div className="font-label text-label-md text-on-surface">{tr('Điều kiện 3: Sự đồng thuận hợp tác của doanh nghiệp (MOU)', 'Condition 3: Enterprise MOU & evaluation agreement')}</div>
              <p className="text-body-md text-on-surface-muted">{tr('Doanh nghiệp đã được thông tin đầy đủ và đồng ý ký Biên bản thỏa thuận hợp tác (MOU), phối hợp quản lý & đánh giá cuối kỳ.', 'The enterprise agrees to sign the OJT MOU and coordinate student management and final evaluation.')}</p>
            </div>
          </label>

          <div className="flex justify-end pt-gutter-sm border-t border-border-hairline">
            <Button disabled={!step1Valid} icon="arrow_forward" className="flex-row-reverse" onClick={() => setStep(2)}>{tr('Tiếp theo: Phiếu đề xuất', 'Next: Proposal Form')}</Button>
          </div>
        </section>
      )}

      {/* Step 2 */}
      {step === 2 && (
        <section className={`${cardCls} p-gutter-xl flex flex-col gap-gutter-md`}>
          <h2 className="font-headline text-headline-md text-on-surface">{tr('Bước 2: Phiếu đề xuất Doanh nghiệp OJT', 'Step 2: Enterprise OJT Proposal Form')}</h2>

          {prof && (
            <div className="p-gutter-md rounded bg-surface-canvas border border-border-hairline grid grid-cols-1 sm:grid-cols-3 gap-2 text-body-md">
              <div><span className="text-on-surface-muted">{tr('Họ tên SV:', 'Student:')}</span> <strong>{prof.fullName}</strong></div>
              <div><span className="text-on-surface-muted">MSSV:</span> <strong className="font-mono">{prof.studentCode}</strong></div>
              <div><span className="text-on-surface-muted">{tr('Ngành:', 'Major:')}</span> <strong>{prof.major?.majorName ?? '—'}</strong></div>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm">
            <Field label={tr('Tên Công ty / Doanh nghiệp', 'Company Name')} required><Input value={form.companyName} onChange={(e) => set('companyName', e.target.value)} placeholder="VD: Công ty TNHH ABC" /></Field>
            <Field label={tr('Vị trí tuyển dụng thực tập', 'Internship Position')} required><Input value={form.positionTitle} onChange={(e) => set('positionTitle', e.target.value)} placeholder="VD: Backend Developer Intern" /></Field>
            <div className="md:col-span-2">
              <Field label={tr('Nội dung công việc sẽ được giao', 'Assigned Job Description')} required>
                <Textarea rows={3} value={form.jobDescription} onChange={(e) => set('jobDescription', e.target.value)} placeholder={tr('Mô tả chi tiết các đầu việc, dự án và công nghệ sẽ tham gia...', 'Describe tasks, projects, and technologies...')} />
              </Field>
            </div>
            <Field label={tr('Số giờ làm việc mỗi tuần', 'Weekly Working Hours')} required><Input type="number" min={1} max={80} value={form.weeklyHours} onChange={(e) => set('weeklyHours', Number(e.target.value))} /></Field>
            <Field label={tr('Mức lương / Trợ cấp (nếu có)', 'Salary / Allowance (if any)')}><Input value={form.salaryText} onChange={(e) => set('salaryText', e.target.value)} placeholder={tr('VD: 5.000.000 VNĐ/tháng hoặc Không', 'e.g. 5,000,000 VND/month')} /></Field>

            <div className="md:col-span-2 pt-gutter-sm border-t border-border-hairline"><h3 className="font-headline text-headline-sm text-on-surface">{tr('Thông tin Doanh nghiệp & Người liên hệ', 'Company & Contact Details')}</h3></div>
            <div className="md:col-span-2"><Field label={tr('Địa chỉ doanh nghiệp', 'Company Address')} required><Input value={form.companyAddress} onChange={(e) => set('companyAddress', e.target.value)} /></Field></div>
            <Field label="Website"><Input value={form.companyWebsite} onChange={(e) => set('companyWebsite', e.target.value)} placeholder="https://..." /></Field>
            <Field label={tr('Lĩnh vực hoạt động', 'Industry Field')} required><Input value={form.industryField} onChange={(e) => set('industryField', e.target.value)} placeholder="VD: Công nghệ thông tin / AI" /></Field>
            <Field label={tr('Quốc tịch công ty', 'Company Nationality')}><Input value={form.companyNationality} onChange={(e) => set('companyNationality', e.target.value)} /></Field>
            <Field label={tr('Quy mô nhân sự', 'Company Size')}><Input value={form.companySize} onChange={(e) => set('companySize', e.target.value)} placeholder="VD: 100–500 nhân viên" /></Field>
            <Field label={tr('Người liên hệ', 'Contact Person')} required><Input value={form.contactName} onChange={(e) => set('contactName', e.target.value)} /></Field>
            <Field label={tr('Chức danh người liên hệ', 'Contact Title')}><Input value={form.contactTitle} onChange={(e) => set('contactTitle', e.target.value)} placeholder="VD: HR Manager / Tech Lead" /></Field>
            <Field label={tr('Số điện thoại liên hệ', 'Contact Phone')} required><Input value={form.contactPhone} onChange={(e) => set('contactPhone', e.target.value)} /></Field>
            <Field label={tr('Email người liên hệ', 'Contact Email')} required><Input type="email" value={form.contactEmail} onChange={(e) => set('contactEmail', e.target.value)} /></Field>
          </div>

          <label className="flex items-start gap-3 p-gutter-md rounded border border-primary-border bg-primary-tint/40 cursor-pointer">
            <input type="checkbox" className="mt-1" checked={form.studentCommitmentConfirmed} onChange={(e) => set('studentCommitmentConfirmed', e.target.checked)} />
            <span className="text-body-md text-on-surface">
              {tr('Tôi đã nắm rõ quy định về OJT, đồng thời đã thông tin đầy đủ cho Doanh nghiệp về việc phải tuân thủ đúng yêu cầu và quy định OJT của Nhà trường.', 'I understand the OJT regulations and have informed the Enterprise of all university OJT requirements.')}
            </span>
          </label>

          <div className="flex flex-wrap items-center justify-between gap-gutter-sm pt-gutter-sm border-t border-border-hairline">
            <Button variant="secondary" onClick={() => setStep(1)}>{tr('Quay lại', 'Back')}</Button>
            <div className="flex gap-gutter-sm">
              <Button variant="secondary" loading={saveDraft.isPending} disabled={!step2Valid} onClick={() => saveDraft.mutate()}>{tr('Lưu nháp', 'Save Draft')}</Button>
              <Button disabled={!step2Valid} icon="arrow_forward" className="flex-row-reverse" onClick={() => setStep(3)}>{tr('Tiếp theo: Tài liệu', 'Next: Documents')}</Button>
            </div>
          </div>
        </section>
      )}

      {/* Step 3 */}
      {step === 3 && (
        <section className={`${cardCls} p-gutter-xl flex flex-col gap-gutter-md`}>
          <h2 className="font-headline text-headline-md text-on-surface">{tr('Bước 3: Tải lên Hồ sơ & Minh chứng (Mục 5.2)', 'Step 3: Upload Documents & Evidence (Section 5.2)')}</h2>
          <p className="text-body-md text-on-surface-muted">{tr('Chấp nhận tệp PDF, JPG hoặc PNG (tối đa 10 MB/tệp).', 'Accepts PDF, JPG, or PNG files (max 10 MB each).')}</p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
            {([
              ['PROPOSAL_FORM', tr('1. Đơn đề xuất DN (Bắt buộc)', '1. Proposal Form (Required)'), tr('Bản scan có chữ ký sinh viên.', 'Signed scanned copy.')],
              ['EVIDENCE', tr('2. Minh chứng 5.1 (Bắt buộc)', '2. Evidence 5.1 (Required)'), tr('Hợp đồng / Xác nhận dự án / Thư GV / Thời gian.', 'Contract / Project confirmation / Duration proof.')],
              ['MOU', tr('3. Biên bản MOU (02 bản)', '3. MOU Agreement'), tr('Có thể bổ sung sau khi được duyệt.', 'Can be supplemented after approval.')],
            ] as const).map(([dtype, title, desc]) => (
              <div key={dtype} className="p-gutter-md rounded-lg border border-border-steel bg-surface-canvas flex flex-col justify-between gap-gutter-sm">
                <div>
                  <div className="font-label text-label-lg text-on-surface">{title}</div>
                  <p className="text-body-md text-on-surface-muted mt-1">{desc}</p>
                </div>
                <label className="cursor-pointer inline-flex items-center justify-center gap-1.5 h-10 px-3 rounded bg-surface border border-border-steel hover:bg-surface-subtle font-label text-label-md text-on-surface">
                  <Icon name={uploadingType === dtype ? 'progress_activity' : 'upload_file'} className={`text-[18px] text-primary ${uploadingType === dtype ? 'animate-spin' : ''}`} />
                  <span>{uploadingType === dtype ? tr('Đang tải…', 'Uploading…') : tr('Chọn tệp', 'Choose file')}</span>
                  <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { uploadDoc(dtype, e.target.files?.[0]); e.target.value = '' }} />
                </label>
              </div>
            ))}
          </div>

          <label className="flex items-center gap-2.5 text-body-md text-on-surface cursor-pointer">
            <input type="checkbox" checked={form.deferMou} onChange={(e) => set('deferMou', e.target.checked)} />
            <span>{tr('Chưa có bản scan MOU ngay lúc này — Tôi sẽ bổ sung Biên bản MOU sau khi được P. QHDN phê duyệt chủ trương.', 'Defer MOU upload — I will supplement the signed MOU after initial approval.')}</span>
          </label>

          {docs.length > 0 && (
            <div className="border border-border-hairline rounded-md divide-y divide-border-hairline">
              {docs.map((d) => (
                <div key={d.proposalDocumentId} className="px-gutter-md py-3 flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <Icon name="attach_file" className="text-primary text-[18px] shrink-0" />
                    <span className="px-2 py-0.5 rounded bg-primary-tint text-on-primary-tint font-label text-label-sm shrink-0">{docTypeLabel(d.documentType, tr)}</span>
                    <span className="truncate font-body text-body-md text-on-surface">{d.originalFileName}</span>
                    <span className="text-label-sm text-on-surface-muted shrink-0 tabular-nums">({fmtSize(d.fileSizeByte)})</span>
                  </div>
                  <button type="button" onClick={() => removeDoc(d.proposalDocumentId)} className="text-error font-label text-label-sm hover:underline shrink-0">{tr('Xóa', 'Delete')}</button>
                </div>
              ))}
            </div>
          )}

          <div className="flex items-center justify-between pt-gutter-sm border-t border-border-hairline">
            <Button variant="secondary" onClick={() => setStep(2)}>{tr('Quay lại', 'Back')}</Button>
            <Button disabled={!step3Valid} icon="arrow_forward" className="flex-row-reverse" onClick={() => setStep(4)}>{tr('Tiếp theo: Xem lại & Nộp', 'Next: Review & Submit')}</Button>
          </div>
        </section>
      )}

      {/* Step 4 */}
      {step === 4 && (
        <section className={`${cardCls} p-gutter-xl flex flex-col gap-gutter-md`}>
          <h2 className="font-headline text-headline-md text-on-surface">{tr('Bước 4: Kiểm tra lại & Nộp hồ sơ', 'Step 4: Review & Submit')}</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm p-gutter-md rounded bg-surface-canvas border border-border-hairline text-body-md">
            <div><span className="text-on-surface-muted">{tr('Đối tượng:', 'Condition:')}</span> <strong>{condLabel(form.conditionType, tr)}</strong></div>
            <div><span className="text-on-surface-muted">{tr('Doanh nghiệp:', 'Company:')}</span> <strong>{form.companyName}</strong></div>
            <div><span className="text-on-surface-muted">{tr('Vị trí:', 'Position:')}</span> <strong>{form.positionTitle}</strong></div>
            <div><span className="text-on-surface-muted">{tr('Thời lượng:', 'Weekly Hours:')}</span> <strong>{form.weeklyHours}h / tuần</strong></div>
            <div><span className="text-on-surface-muted">{tr('Người liên hệ:', 'Contact:')}</span> <strong>{form.contactName} ({form.contactPhone})</strong></div>
            <div><span className="text-on-surface-muted">{tr('Tài liệu đã tải:', 'Documents:')}</span> <strong>{docs.length} {form.deferMou ? tr('(Bổ sung MOU sau)', '(MOU deferred)') : ''}</strong></div>
          </div>

          {(!step1Valid || !step2Valid || !step3Valid) && (
            <Banner tone="warning">{tr('Vui lòng hoàn thành đầy đủ thông tin và tài liệu bắt buộc ở các bước trước khi nộp.', 'Please complete all required fields and documents before submitting.')}</Banner>
          )}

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
    <div className="w-full max-w-[980px] mx-auto flex flex-col gap-gutter-lg">
      <div>
        <Link to="/student/proposals" className="inline-flex items-center gap-1.5 font-label text-label-md text-on-surface-secondary hover:text-primary">
          <Icon name="arrow_back" className="text-[18px]" />{tr('Quay lại danh sách đề xuất', 'Back to proposals')}
        </Link>
      </div>

      <Async q={q}>{(p) => {
        const canEdit = p.proposalStatus === 'DRAFT' || p.proposalStatus === 'NEED_SUPPLEMENT'
        const canUpload = canEdit || p.proposalStatus === 'APPROVED_PENDING_HARDCOPY'
        const canWithdraw = ['DRAFT', 'SUBMITTED', 'NEED_SUPPLEMENT'].includes(p.proposalStatus)
        return (
          <>
            <section className={`${cardCls} p-gutter-xl flex flex-col gap-gutter-md`}>
              <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-gutter-sm pb-gutter-md border-b border-border-hairline">
                <div>
                  <h1 className="font-headline text-headline-lg text-on-surface">{p.companyName}</h1>
                  <p className="text-body-md text-on-surface-secondary mt-1">{p.positionTitle} · {p.termName}</p>
                </div>
                <StatusBadge status={p.proposalStatus} />
              </div>

              {p.proposalStatus === 'SUBMITTED' && p.slaDeadlineAt && (
                <Banner tone="info">
                  {tr(`Hồ sơ đang được P. QHDN thẩm định. Hạn phản hồi dự kiến (7 ngày làm việc): ${fmtDateTime(p.slaDeadlineAt)}.`, `Under Industry Relations review. Expected SLA response (7 business days): ${fmtDateTime(p.slaDeadlineAt)}.`)}
                </Banner>
              )}

              {p.proposalStatus === 'NEED_SUPPLEMENT' && (
                <Banner tone="warning">
                  <strong>{tr('Yêu cầu bổ sung từ P. QHDN:', 'Supplement requested:')}</strong> {p.reviewNote ?? tr('Vui lòng bổ sung tài liệu còn thiếu.', 'Please upload missing documents.')}
                </Banner>
              )}

              {p.proposalStatus === 'APPROVED_PENDING_HARDCOPY' && (
                <Banner tone="success">
                  {tr('Hồ sơ đã được phê duyệt! Vui lòng nộp bản cứng (01 Đơn đề xuất + 02 Biên bản MOU có dấu mộc công ty) về Phòng Quan hệ Doanh nghiệp (Phòng 801) để hoàn tất ghi nhận vị trí OJT.', 'Proposal approved! Please submit hard copies (1 Proposal Form + 2 stamped MOUs) to Room 801 to finalize your OJT placement.')}
                </Banner>
              )}

              {p.proposalStatus === 'REJECTED' && (
                <Banner tone="error">
                  <strong>{tr('Hồ sơ chưa được chấp thuận:', 'Proposal rejected:')}</strong> {p.reviewNote}
                </Banner>
              )}

              <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm text-body-md">
                <div><span className="text-on-surface-muted">{tr('Điều kiện (5.1):', 'Condition:')}</span> <strong>{condLabel(p.conditionType, tr)}</strong></div>
                <div><span className="text-on-surface-muted">{tr('Thời lượng:', 'Weekly Hours:')}</span> <strong>{p.weeklyHours}h / tuần</strong></div>
                <div><span className="text-on-surface-muted">{tr('Mức lương / Trợ cấp:', 'Allowance:')}</span> <strong>{p.salaryText || '—'}</strong></div>
                <div><span className="text-on-surface-muted">{tr('Lĩnh vực:', 'Industry:')}</span> <strong>{p.industryField}</strong></div>
                <div className="md:col-span-2"><span className="text-on-surface-muted">{tr('Địa chỉ DN:', 'Address:')}</span> <strong>{p.companyAddress}</strong></div>
                <div><span className="text-on-surface-muted">{tr('Người liên hệ:', 'Contact:')}</span> <strong>{p.contactName}{p.contactTitle ? ` (${p.contactTitle})` : ''}</strong></div>
                <div><span className="text-on-surface-muted">{tr('Liên hệ DN:', 'Contact Info:')}</span> <strong>{p.contactPhone} · {p.contactEmail}</strong></div>
                <div className="md:col-span-2 p-3 rounded bg-surface-canvas border border-border-hairline">
                  <div className="font-label text-label-sm uppercase text-on-surface-muted mb-1">{tr('Nội dung công việc được giao', 'Assigned Job Description')}</div>
                  <p className="whitespace-pre-line text-on-surface">{p.jobDescription}</p>
                </div>
              </div>
            </section>

            <section className={`${cardCls} p-gutter-xl flex flex-col gap-gutter-md`}>
              <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
                <h2 className="font-headline text-headline-sm text-on-surface">{tr('Tài liệu đính kèm', 'Attached Documents')} ({p.documents.length})</h2>
                {canUpload && (
                  <div className="flex flex-wrap gap-2">
                    <label className="cursor-pointer inline-flex items-center gap-1.5 h-9 px-3 rounded bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm">
                      <Icon name="upload_file" className="text-[16px]" />{uploading ? tr('Đang tải…', 'Uploading…') : tr('+ Bổ sung MOU', '+ Upload MOU')}
                      <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { uploadSupplement('MOU', e.target.files?.[0]); e.target.value = '' }} />
                    </label>
                    <label className="cursor-pointer inline-flex items-center gap-1.5 h-9 px-3 rounded bg-surface border border-border-steel text-on-surface font-label text-label-sm">
                      <Icon name="add" className="text-[16px]" />{tr('+ Minh chứng', '+ Upload Evidence')}
                      <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { uploadSupplement('EVIDENCE', e.target.files?.[0]); e.target.value = '' }} />
                    </label>
                  </div>
                )}
              </div>

              <div className="divide-y divide-border-hairline border border-border-hairline rounded-md">
                {p.documents.map((d) => (
                  <div key={d.proposalDocumentId} className="px-gutter-md py-3 flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="px-2 py-0.5 rounded bg-primary-tint text-on-primary-tint font-label text-label-sm shrink-0">{docTypeLabel(d.documentType, tr)}</span>
                      <span className="truncate text-body-md text-on-surface">{d.originalFileName}</span>
                      <span className="text-label-sm text-on-surface-muted shrink-0">({fmtSize(d.fileSizeByte)})</span>
                    </div>
                    <Button size="sm" variant="secondary" onClick={() => openDoc(d)}>{tr('Xem tệp', 'View')}</Button>
                  </div>
                ))}
              </div>

              <div className="flex flex-wrap justify-end gap-gutter-sm pt-gutter-sm border-t border-border-hairline">
                {canWithdraw && (
                  <Button variant="danger" loading={withdraw.isPending} onClick={() => { if (confirm(tr('Rút hồ sơ đề xuất này?', 'Withdraw this proposal?'))) withdraw.mutate() }}>
                    {tr('Rút đề xuất', 'Withdraw')}
                  </Button>
                )}
                {canEdit && (
                  <Link to={`/student/proposals/${p.enterpriseProposalId}/edit`}>
                    <Button variant="secondary" icon="edit">{tr('Sửa thông tin', 'Edit')}</Button>
                  </Link>
                )}
                {canEdit && (
                  <Button icon="send" loading={resubmit.isPending} onClick={() => resubmit.mutate()}>
                    {p.proposalStatus === 'NEED_SUPPLEMENT' ? tr('Gửi lại để thẩm định', 'Resubmit for Review') : tr('Nộp hồ sơ', 'Submit')}
                  </Button>
                )}
              </div>
            </section>
          </>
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
