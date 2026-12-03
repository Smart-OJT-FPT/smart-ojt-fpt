import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Banner, Button, Card, Chip, CountdownTimer, Empty, Field, Icon, Input, Modal, PageHeader, Pagination, PdfViewer, Pill, Select, Skeleton, StatusBadge, Textarea } from '../../components/ui'
import { Async, useAct } from '../../lib/hooks'
import { apiError, get, http, itemsOf, Paged, patch, post, put } from '../../lib/api'
import { fmtDate, fmtDateTime, fmtMoney, vi } from '../../lib/format'
import { getOrgLogoUrl } from '../../lib/orgLogos'
import { getOrgJdPdfUrl } from '../../lib/orgJds'
import { AiSummaryList, AiTipItem } from '../../components/AiText'
import { toast } from '../../lib/toast'
import { useAuth } from '../../app/auth'
import { useI18n } from '../../lib/i18n'

/* ---------- types (rút gọn từ docs/08) ---------- */
interface Skill { skillId: number; skillName: string; extractionMethod?: string; isRequired?: boolean }
interface Cv { cvId: number; originalFileName: string; fileSizeByte: number; indexStatus: string; createdAt: string; skills: Skill[] }
interface PostingRow { postingId: number; postingTitle: string; organizationId?: number; organizationName: string; websiteUrl?: string; workMode: string; hasAllowance: boolean; allowanceAmount?: number; allowanceDisplay?: string | null; quotaCount: number; remainingQuota: number; deadlineAt: string; workLocationText?: string; skills?: { skillName: string; isRequired?: boolean }[] }
interface AppRow { applicationId: number; postingId: number; postingTitle: string; organizationName: string; applicationStatus: string; submittedAt: string; updatedAt: string; cvFileName?: string; matchingScore?: number }
interface InterviewRow { interviewId: number; applicationId: number; postingTitle: string; startsAt: string; endsAt: string; interviewFormat: string; interviewStatus: string; meetingUrl?: string }
interface OfferRow { offerId: number; applicationId: number; postingTitle: string; organizationName: string; offerStatus: string; expiresAt: string; remainingSeconds?: number; offerConditionText?: string }
interface Catalog { items: { itemId: number; id?: number; code?: string; name: string; category?: string }[] }

const Row = ({ children }: { children: React.ReactNode }) => <div className="flex flex-wrap items-center gap-gutter-sm">{children}</div>

/* ================= SCR-03 Trang chủ ================= */
export function StudentDashboard() {
  const { user } = useAuth()
  const { tr } = useI18n()
  const prof = useQuery({ queryKey: ['profile'], queryFn: () => get<any>('/students/me/profile') })
  const term = prof.data?.enrollment
  const feature = (to: string, icon: string, title: string, text: string, img?: string, imgPos = 'object-center') => (
    <Link to={to} key={title} className="h-full">
      <article className="h-full bg-surface border border-border-warm rounded-lg overflow-hidden shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col hover:border-primary-border transition-colors duration-state-change">
        {img ? <img src={img} alt={title} className={`w-full h-36 object-cover ${imgPos} border-b border-border-hairline`} />
          : <div className="w-full h-36 bg-primary-tint border-b border-primary-border flex items-center justify-center text-primary"><Icon name={icon} className="text-[44px]" /></div>}
        <div className="p-gutter-md flex flex-col gap-gutter-xs">
          <h3 className="font-headline text-headline-sm text-on-surface">{title}</h3>
          <p className="font-body text-body-md text-on-surface-secondary">{text}</p>
        </div>
      </article>
    </Link>
  )
  const steps: [string, string, string[]][] = [
    [
      tr('Bước 1', 'Step 1'),
      tr('Điều kiện OJT', 'OJT Eligibility'),
      [
        tr('Tích lũy ≥ 90% tín chỉ chuyên môn (không tính GDTC).', 'Accumulate ≥ 90% major credits (excluding PE).'),
        tr('Hoàn tất học phí và tham dự Orientation.', 'Clear tuition and attend Orientation.'),
      ],
    ],
    [
      tr('Bước 2', 'Step 2'),
      tr('Hồ sơ & CV', 'Profile & CV'),
      [
        tr('Cập nhật thông tin cá nhân trên hệ thống.', 'Update your personal profile.'),
        tr('Tải lên CV PDF và soát độ khớp bằng AI.', 'Upload a PDF CV and run AI CV Coach.'),
      ],
    ],
    [
      tr('Bước 3', 'Step 3'),
      tr('Ứng tuyển & Thực tập', 'Apply & Onboard'),
      [
        tr('Nộp đơn, phỏng vấn và xác nhận lời mời.', 'Apply, interview, and accept an Offer.'),
        tr('Thực tập tại doanh nghiệp 14 tuần (560 giờ).', 'Complete the 14-week (560h) OJT.'),
      ],
    ],
    [
      tr('Bước 4', 'Step 4'),
      tr('Đánh giá kết quả', 'Final Evaluation'),
      [
        tr('Doanh nghiệp chấm: Chuyên môn (40%), Kỹ năng mềm (30%), Thái độ (30%).', 'Company grades: Expertise (40%), Soft Skills (30%), Attitude (30%).'),
        tr('Đạt khi điểm TB ≥ 5.0 (không cột < 4.0).', 'Pass when avg ≥ 5.0 (no criterion < 4.0).'),
        tr('Hoàn thành khảo sát cuối kỳ.', 'Complete the end-of-term survey.'),
      ],
    ],
  ]
  const stories = [
    {
      name: 'Trần Tiến Anh',
      role: 'Thực tập sinh VTV Đài Truyền hình Việt Nam',
      img: '/landing/story-1.jpg',
      paragraphs: [
        'Việc có một kỳ thực tập xen kẽ trong quá trình học chuyên ngành là một điều mình thấy tương đối cần thiết. Trong suốt quá trình thực tập tại VTV, mình đã học hỏi được về tính kỷ luật trong môi trường làm việc và củng cố lại toàn bộ những kiến thức mà mình đã học trên trường. Ngoài ra, mình cũng có một cách nhìn nhận thực tế hơn về công việc và chuyên ngành mà mình đang theo đuổi.',
        'Lời khuyên dành cho các bạn đang chuẩn bị bước chân vào Trường Đại học FPT đó là hãy chủ động tích lũy được nhiều kiến thức chuyên môn và trải nghiệm nhiều hoạt động vì nó sẽ giúp ích trong quá trình lựa chọn môi trường làm việc phù hợp.',
      ],
    },
    {
      name: 'Nguyễn Thị Việt Thư',
      role: 'Cựu thực tập sinh FPTU Career Center - phòng Quan hệ doanh nghiệp & Cựu sinh viên',
      img: '/landing/story-2.jpg',
      paragraphs: [
        'Khác với các bạn khác, mình lựa chọn phòng ban của trường là “bến đỗ” cho kỳ OJT. Trong suốt quá trình thực tập tại đây điều khiến mình bất ngờ nhất có lẽ là môi trường làm việc ở đây không hề cứng nhắc, nghiêm túc. Trái lại các anh chị cán bộ ai cũng trẻ trung, gần gũi không kém gì các bạn sinh viên cả. Đặc biệt kỷ niệm mà mình nhớ nhất có lẽ ngày đầu tiên đi làm “tưởng không chill mà chill không tưởng”.',
        'Vì vậy, đối với mình kỳ học OJT vô cùng quan trọng giúp các bạn sinh viên có cơ hội thực chiến và có cơ hội có thêm kinh nghiệm cho công cuộc tìm việc tương lai.',
      ],
    },
    {
      name: 'Lê Thị Mỹ Hoa',
      role: 'Thực tập sinh FPT Smart Cloud (FCI)',
      img: '/landing/story-3.jpg',
      paragraphs: [
        'Kỳ học OJT là một kỳ học làm nên điều đặc biệt ở Trường Đại học FPT vì giúp sinh viên "bơi ngay ngoài khơi" chứ không phải "học bơi trên cạn".',
        'Trong quá trình thực tập tại doanh nghiệp, mình đã trưởng thành cả về kiến thức chuyên môn, phong cách làm việc và tư duy về ngành. Mình mê FCI đến nỗi "dính" gần 9 tháng rồi chưa thoát ra được.',
        'Các bạn 2k6 hãy chủ động tìm hiểu và chọn lựa được một môi trường phù hợp và siêu quan trọng. Há miệng chờ sung chỉ có trong phim ảnh thôiiii.',
      ],
    },
    {
      name: 'Phạm Phương Anh',
      role: 'Thực tập sinh Công ty TNHH Lê và Anh em (LeBros)',
      img: '/landing/story-4.jpg',
      paragraphs: [
        'Đối với mình, kỳ OJT là một cơ hội quý giá, giúp mình được tiếp cận với môi trường làm việc thực chất - chuyên nghiệp, áp dụng kiến thức đã học vào thực tiễn cũng như khai phá đa dạng khía cạnh của ngành học mình theo đuổi. Thời gian làm việc tại LeBros đã cho mình thật nhiều trải nghiệm đẹp, là bước đệm vững chắc cho những dự định trong tương lai.',
        'Các sinh viên tương lai của trường F hãy tận dụng kỳ OJT thật tốt để học hỏi nhiều nhất có thể từ các đồng nghiệp và mentor của mình nhé. Ngoài ra, thái độ làm việc nghiêm túc cùng niềm đam mê học hỏi chắc chắn sẽ là bảo bối của bạn trong kỳ học đáng nhớ này đấy!',
      ],
    },
  ]
  return (
    <>
      <section
        aria-label={tr('Giới thiệu hệ thống SmartOJT', 'SmartOJT Overview')}
        className="font-hero relative left-1/2 -translate-x-1/2 w-screen -mt-gutter-xl overflow-hidden bg-[#FFF8F4] py-20 lg:py-24 px-5 sm:px-8"
        style={{ backgroundImage: 'radial-gradient(520px 420px at 100% 0%, rgba(255,107,26,0.09), transparent 70%), radial-gradient(420px 320px at 0% 100%, rgba(255,154,85,0.07), transparent 70%)' }}
      >
        <div className="max-w-[1200px] mx-auto grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-16 items-center">
          {/* Cột trái */}
          <div className="lg:col-span-5 flex flex-col items-start">
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#FFEBDD] border border-[#FFD3B5] text-[#B84A0B] text-[13px] font-semibold">
              <span className="w-2 h-2 rounded-full bg-[#FF6B1A] shrink-0" aria-hidden />
              {term ? `${term.termName} · ${tr('ĐH FPT TP.HCM', 'FPT University HCM')}` : tr('ĐH FPT TP.HCM', 'FPT University HCM')}
            </span>

            <h1 className="mt-4 font-extrabold text-[clamp(34px,3.6vw,50px)] leading-[1.12] tracking-[-0.02em] text-[#14142B]">
              {tr('Xin chào,', 'Hello,')}
              <span className="block sm:whitespace-nowrap">{user?.displayName ?? ''}</span>
            </h1>

            <p className="mt-4 text-[16px] leading-[1.6] text-[#5B5B7A] max-w-[440px]">
              {tr('Tìm vị trí phù hợp, tối ưu CV bằng AI và nhận lời mời thực tập trực tuyến.', 'Find matching positions, optimize your CV with AI, and accept Offers online.')}
            </p>

            {term && term.canApply === false && term.enrollmentStatus !== 'PLACED' && (
              <div className="mt-4 w-full">
                <Banner>{tr('Bạn chưa đủ điều kiện nộp đơn kỳ này.', 'You are not yet eligible to apply this term.')} {term.eligibilityNote ?? ''}</Banner>
              </div>
            )}

            <div className="mt-7 w-full sm:w-auto flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
              <Link to="/student/jobs" className="w-full sm:w-auto">
                <button
                  type="button"
                  className="w-full sm:w-auto h-[46px] px-5 rounded-[12px] font-semibold text-[14px] text-white inline-flex items-center justify-center gap-2 bg-gradient-to-r from-[#FF6B1A] to-[#FF9A55] shadow-[0_8px_20px_rgba(255,107,26,0.32)] hover:shadow-[0_12px_26px_rgba(255,107,26,0.42)] hover:-translate-y-0.5 transition-all duration-200"
                >
                  <Icon name="search" className="text-[19px]" />
                  <span>{tr('Khám phá vị trí OJT', 'Explore OJT Positions')}</span>
                </button>
              </Link>
              <Link to="/student/cvs" className="w-full sm:w-auto">
                <button
                  type="button"
                  className="w-full sm:w-auto h-[46px] px-5 rounded-[12px] font-semibold text-[14px] text-[#14142B] bg-white border border-[#EADFD8] inline-flex items-center justify-center gap-2 hover:shadow-md hover:-translate-y-0.5 transition-all duration-200"
                >
                  <Icon name="description" className="text-[19px] text-[#FF6B1A]" />
                  <span>{tr('Cập nhật CV', 'Update CV')}</span>
                </button>
              </Link>
            </div>
          </div>

          {/* Cột phải: Khối hình ghép lớp + 2 thẻ nổi */}
          <div className="lg:col-span-7 relative lg:px-4">
            <div className="relative rounded-[40px] bg-gradient-to-br from-[#FFE6D6] to-[#FFD9C2] p-6 sm:p-10">
              {/* 2 nét vẽ tay trang trí góc trên trái */}
              <svg className="pointer-events-none select-none absolute top-4 left-5 w-14 h-10 text-[#14142B]" viewBox="0 0 64 44" fill="none" aria-hidden>
                <path d="M6 26C12 18 18 30 25 22C31 15 37 25 44 17" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" />
                <path d="M16 10L20 4M28 11L30 4" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" />
              </svg>

              {/* Khối ảnh + ô cam đổ khối phía sau */}
              <div className="relative mx-auto max-w-[520px] pt-2 pb-4 pl-6 sm:pl-16 pr-3 sm:pr-5">
                <div className="absolute top-7 left-12 sm:left-24 right-0 bottom-1 rounded-[16px] bg-[#FF6B1A]" aria-hidden />
                <img
                  src="/landing/hero-students.jpg"
                  alt={tr('Sinh viên ĐH FPT TP.HCM thảo luận dự án', 'FPT University HCM students collaborating')}
                  className="relative z-10 w-full h-[260px] sm:h-[320px] object-cover object-top rounded-[8px] shadow-[0_14px_34px_rgba(20,20,43,0.16)]"
                />

                {/* Blob cam tròn đè mép trái ảnh */}
                <div
                  className="relative sm:absolute z-20 mt-4 sm:mt-0 sm:-left-50 lg:-left-20 sm:top-1/2 sm:-translate-y-1/2 w-[210px] h-[210px] sm:w-[248px] sm:h-[248px] mx-auto sm:mx-0 rounded-full bg-gradient-to-br from-[#FF6B1A] to-[#FF8A42] text-white flex flex-col items-center justify-center text-center px-6 shadow-[0_14px_34px_rgba(255,107,26,0.42)]"
                >
                  <span className="text-[36px] sm:text-[40px] font-extrabold leading-none tracking-tight">KỲ OJT</span>
                  <span className="mt-2 text-[17px] sm:text-[18px] font-bold leading-snug">
                    {tr('quý giá thế nào với sinh viên FPT?', 'valuable for FPT students?')}
                  </span>
                </div>

                {/* Đường kẻ ngang mảnh xanh đen dưới góc phải ảnh */}
                <div className="relative z-10 mt-5 flex justify-end">
                  <span className="block w-16 h-[2.5px] rounded-full bg-[#14142B]" aria-hidden />
                </div>
              </div>

              {/* Thẻ nổi góc trên phải */}
              <div className="hero-float-a hidden lg:flex items-center gap-3 bg-white rounded-[16px] p-[14px] shadow-[0_10px_30px_rgba(20,20,43,0.10)] border border-[#F2E6DE] absolute -top-5 -right-3 z-30 max-w-[260px]">
                <div className="w-10 h-10 rounded-[12px] bg-gradient-to-br from-[#0B5FB0] to-[#257EE0] text-white flex items-center justify-center shrink-0">
                  <Icon name="auto_awesome" className="text-[20px]" />
                </div>
                <div className="min-w-0">
                  <p className="font-bold text-[14px] text-[#14142B] leading-tight">{tr('AI tối ưu CV', 'AI CV Coach')}</p>
                  <p className="text-[12px] text-[#5B5B7A] leading-snug mt-0.5">{tr('Chấm điểm và gợi ý sửa CV theo từng vị trí', 'Score & tailor CV per role')}</p>
                </div>
              </div>

              {/* Thẻ nổi góc dưới trái */}
              <div className="hero-float-b hidden lg:flex items-center gap-3 bg-white rounded-[16px] p-[14px] shadow-[0_10px_30px_rgba(20,20,43,0.10)] border border-[#F2E6DE] absolute -bottom-5 -left-4 z-30 max-w-[270px]">
                <div className="w-10 h-10 rounded-[12px] bg-gradient-to-br from-[#1F9D48] to-[#2DBE5C] text-white flex items-center justify-center shrink-0">
                  <Icon name="track_changes" className="text-[20px]" />
                </div>
                <div className="min-w-0">
                  <p className="font-bold text-[14px] text-[#14142B] leading-tight">{tr('AI gợi ý vị trí', 'AI Role Matching')}</p>
                  <p className="text-[12px] text-[#5B5B7A] leading-snug mt-0.5">{tr('Ghép hồ sơ của bạn với vị trí OJT phù hợp nhất', 'Match your profile to best OJT roles')}</p>
                </div>
              </div>
            </div>

            {/* Responsive < 1024px: xếp 2 thẻ nổi gọn bên dưới ảnh */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4 lg:hidden">
              <div className="flex items-center gap-3 bg-white rounded-[16px] p-[14px] shadow-[0_10px_30px_rgba(20,20,43,0.10)] border border-[#F2E6DE]">
                <div className="w-10 h-10 rounded-[12px] bg-gradient-to-br from-[#0B5FB0] to-[#257EE0] text-white flex items-center justify-center shrink-0">
                  <Icon name="auto_awesome" className="text-[20px]" />
                </div>
                <div className="min-w-0">
                  <p className="font-bold text-[14px] text-[#14142B] leading-tight">{tr('AI tối ưu CV', 'AI CV Coach')}</p>
                  <p className="text-[12px] text-[#5B5B7A] leading-snug mt-0.5">{tr('Chấm điểm và gợi ý sửa CV theo từng vị trí', 'Score & tailor CV per role')}</p>
                </div>
              </div>
              <div className="flex items-center gap-3 bg-white rounded-[16px] p-[14px] shadow-[0_10px_30px_rgba(20,20,43,0.10)] border border-[#F2E6DE]">
                <div className="w-10 h-10 rounded-[12px] bg-gradient-to-br from-[#1F9D48] to-[#2DBE5C] text-white flex items-center justify-center shrink-0">
                  <Icon name="track_changes" className="text-[20px]" />
                </div>
                <div className="min-w-0">
                  <p className="font-bold text-[14px] text-[#14142B] leading-tight">{tr('AI gợi ý vị trí', 'AI Role Matching')}</p>
                  <p className="text-[12px] text-[#5B5B7A] leading-snug mt-0.5">{tr('Ghép hồ sơ của bạn với vị trí OJT phù hợp nhất', 'Match your profile to best OJT roles')}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="flex justify-center pt-10">
          <button
            type="button"
            onClick={() => document.getElementById('student-features')?.scrollIntoView({ behavior: 'smooth' })}
            className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full bg-surface border border-border-hairline text-on-surface-muted hover:text-primary hover:border-primary-border font-label text-label-sm shadow-sm transition-colors"
          >
            <span>{tr('Xem tính năng & trải nghiệm OJT', 'Explore features & OJT stories')}</span>
            <Icon name="expand_more" className="text-[18px]" />
          </button>
        </div>
      </section>
      <div id="student-features" className="min-h-[calc(100vh-7rem)] flex flex-col justify-center gap-gutter-xl scroll-mt-24">
        <section aria-label={tr('Tính năng chính', 'Key Features')} className="flex flex-col gap-gutter-md">
          <h2 className="font-headline text-headline-md text-on-surface">{tr('Tính năng chính', 'Key Features')}</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-gutter-md items-stretch">
            {feature('/student/jobs', 'fact_check', tr('Soát CV trước khi nộp', 'Pre-Apply CV Coach'), tr('Đánh giá độ khớp CV trước khi nộp.', 'Evaluate CV fit before applying.'), '/landing/cv-preview.jpg', 'object-[50%_10%]')}
            {feature('/student/jobs', 'verified', tr('Doanh nghiệp xác thực', 'Verified Partners'), tr('100% đơn vị do P. QHDN kiểm duyệt.', '100% verified by Industry Relations.'), '/landing/partner-campus.png')}
            {feature('/student/interviews', 'event_available', tr('Phỏng vấn & Lời mời', 'Interviews & Offers'), tr('Kiểm trùng lịch, xác nhận lời mời nhanh.', 'Conflict checks & fast Offer response.'), '/landing/interview-room.jpg')}
            {feature('/student/chatbot', 'forum', tr('Trợ lý OJT', 'OJT Chatbot'), tr('Giải đáp quy chế và mốc kỳ OJT.', 'Answers on OJT rules and timelines.'), '/landing/chatbot-ai.jpg')}
          </div>
        </section>
        <section aria-label={tr('Lộ trình kỳ OJT', 'OJT Roadmap')} className="bg-surface border border-border-warm rounded-lg p-gutter-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-md">
          <h2 className="font-headline text-headline-md text-on-surface">{tr('Lộ trình kỳ OJT', 'OJT Roadmap')}</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-gutter-md">
            {steps.map(([k, t, bullets]) => (
              <div key={k} className="flex flex-col gap-gutter-xs p-gutter-md rounded bg-surface-canvas border border-border-hairline">
                <span className="font-label text-label-sm uppercase text-primary">{k}</span>
                <span className="font-label text-label-lg text-on-surface">{t}</span>
                <ul className="list-disc pl-4 space-y-1 font-body text-body-md text-on-surface-muted mt-0.5">
                  {bullets.map((b, bi) => <li key={bi}>{b}</li>)}
                </ul>
              </div>
            ))}
          </div>
        </section>
      </div>
      <section aria-label={tr('Chia sẻ trải nghiệm OJT', 'OJT Experience Stories')} className="flex flex-col gap-gutter-lg pt-gutter-md">
        <div className="flex flex-col items-center text-center gap-gutter-xs max-w-[680px] mx-auto">
          <h2 className="font-display text-[28px] sm:text-[32px] leading-tight tracking-tight text-on-surface">{tr('Chia sẻ trải nghiệm OJT', 'OJT Experience Stories')}</h2>
          <p className="font-body text-body-lg text-on-surface-secondary">{tr('Góc nhìn thực tế từ sinh viên FPT đã trải qua kỳ thực tập tại doanh nghiệp.', 'Real stories from FPT students who completed their OJT internship.')}</p>
        </div>
        <div className="flex flex-col gap-gutter-lg">
          {stories.map((st, idx) => {
            const flip = idx % 2 === 1
            return (
              <article key={st.name} className="relative overflow-hidden bg-gradient-to-br from-[#FFFBF6] via-[#FFFFFF] to-[#FFF4EA] border border-border-warm rounded-2xl px-6 py-8 lg:px-10 shadow-card grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-center">
                {/* Botanical leaf & sparkle decorations */}
                <svg className={`pointer-events-none select-none absolute ${flip ? 'left-3 bottom-2 -scale-x-100' : 'right-3 top-2'} w-36 h-36 text-[#3D8B5E]/20`} viewBox="0 0 140 140" fill="none" aria-hidden>
                  <path d="M122 18C96 28 74 52 62 84" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
                  <path d="M108 26C95 18 82 22 76 34C88 38 100 35 108 26Z" fill="currentColor" />
                  <path d="M92 44C76 38 64 44 60 56C72 58 84 53 92 44Z" fill="currentColor" />
                  <path d="M77 65C61 61 50 69 48 81C60 81 71 75 77 65Z" fill="currentColor" />
                  <path d="M114 40C124 52 122 65 112 72C105 62 106 49 114 40Z" fill="#F37021" fillOpacity="0.22" />
                  <path d="M96 62C107 72 107 85 98 94C90 84 89 71 96 62Z" fill="#F37021" fillOpacity="0.18" />
                </svg>
                <svg className={`pointer-events-none select-none absolute ${flip ? 'right-4 top-3' : 'left-4 bottom-3 -scale-x-100'} w-28 h-28 text-[#3D8B5E]/20`} viewBox="0 0 120 120" fill="none" aria-hidden>
                  <path d="M18 102C36 78 52 56 64 30" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                  <path d="M30 86C20 75 23 62 34 57C40 67 38 78 30 86Z" fill="currentColor" />
                  <path d="M46 66C36 56 39 43 49 38C55 48 53 59 46 66Z" fill="currentColor" />
                  <path d="M44 84C56 88 66 82 70 71C60 69 50 74 44 84Z" fill="#F37021" fillOpacity="0.20" />
                  <path d="M94 26L97 33L104 36L97 39L94 46L91 39L84 36L91 33Z" fill="#F37021" fillOpacity="0.35" />
                </svg>

                <div className={`relative z-10 lg:col-span-5 flex flex-col items-center text-center gap-gutter-md p-gutter-lg rounded-2xl bg-surface/90 backdrop-blur-sm border border-primary-border/70 shadow-sm ${flip ? 'lg:order-2' : 'lg:order-1'}`}>
                  <img src={st.img} alt={st.name} className="w-56 h-56 rounded-2xl object-cover object-top border-2 border-primary-border shadow-card" />
                  <div className="flex flex-col gap-1">
                    <h3 className="font-headline text-headline-md text-primary">{st.name}</h3>
                    <p className="font-body text-body-md text-on-surface-secondary text-pretty max-w-[320px]">{st.role}</p>
                  </div>
                </div>
                <div className={`relative z-10 lg:col-span-7 flex flex-col justify-center ${flip ? 'lg:order-1 lg:items-end' : 'lg:order-2 lg:items-start'}`}>
                  <div className={`w-full max-w-[540px] transition-transform duration-300 hover:rotate-0 ${flip ? 'rotate-[0.6deg]' : '-rotate-[0.6deg]'} drop-shadow-[0_10px_22px_rgba(16,24,40,0.09)]`}>
                    <div className="bg-[#FFFEFB] border border-border-warm/80 border-b-0 rounded-t-sm px-7 pt-4 pb-6 flex flex-col gap-gutter-sm">
                      <div className="flex items-center justify-between gap-2 pb-3 mb-1 border-b border-dashed border-border-warm/70" aria-hidden>
                        {Array.from({ length: 9 }).map((_, hi) => (
                          <span key={hi} className="w-4 h-4 rounded-[3px] bg-surface-canvas border border-border-steel/60 shadow-[inset_0_2px_3px_rgba(16,24,40,0.16)]" />
                        ))}
                      </div>
                      <div className="flex flex-col gap-4 bg-[repeating-linear-gradient(transparent,transparent_29px,#F3ECE4_29px,#F3ECE4_30px)] pt-0.5">
                        {st.paragraphs.map((p, pi) => (
                          <p key={pi} className="font-body text-[15.5px] text-on-surface-body leading-[30px] italic">{p}</p>
                        ))}
                      </div>
                    </div>
                    <svg viewBox="0 0 480 18" preserveAspectRatio="none" className="w-full h-[14px] block -mt-[1px]" aria-hidden>
                      <path d="M0,0 L480,0 L480,8 Q465,15 450,7 Q435,14 420,8 Q405,16 390,7 Q375,14 360,9 Q345,16 330,8 Q315,15 300,7 Q285,14 270,8 Q255,16 240,7 Q225,15 210,8 Q195,14 180,9 Q165,16 150,7 Q135,14 120,8 Q105,16 90,7 Q75,15 60,8 Q45,15 30,7 Q15,14 0,9 Z" fill="#FFFEFB" />
                    </svg>
                  </div>
                </div>
              </article>
            )
          })}
        </div>
      </section>
    </>
  )
}

function AppCard({ a }: { a: AppRow }) {
  const { tr } = useI18n()
  return (
    <Link to={`/student/applications/${a.applicationId}`}>
      <Card className="flex items-center justify-between gap-gutter-md hover:border-primary-border transition-colors">
        <div><div className="font-label text-label-lg">{a.postingTitle}</div><div className="text-body-md text-on-surface-muted">{a.organizationName} · {tr('nộp', 'submitted')} {fmtDate(a.submittedAt)}</div></div>
        <StatusBadge status={a.applicationStatus} />
      </Card>
    </Link>
  )
}

/* ================= SCR-04 Hồ sơ ================= */
export function ProfilePage() {
  const { tr } = useI18n()
  const q = useQuery({ queryKey: ['profile'], queryFn: () => get<any>('/students/me/profile') })
  const majors = useQuery({ queryKey: ['majors'], queryFn: () => get<Catalog>('/catalogs/majors') })
  return <div className="w-full max-w-[1040px] mx-auto flex flex-col gap-gutter-md">
    <PageHeader title={tr('Hồ sơ cá nhân', 'Personal Profile')} subtitle={tr('Kiểm tra điều kiện OJT từ FAP và cập nhật thông tin ứng tuyển', 'Verify OJT eligibility from FAP and update your application profile')}
      action={<Link to="/student/cvs"><Button variant="secondary" size="sm" icon="description">{tr('Quản lý CV', 'Manage CV')}</Button></Link>} />
    <Async q={q}>{(p) => (majors.isLoading ? <Skeleton rows={2} /> : <ProfileForm p={p} majors={majors.data?.items ?? []} />)}</Async>
  </div>
}
const cardCls = 'bg-surface border border-border-warm rounded-lg shadow-[0_1px_2px_rgba(16,24,40,0.04),0_8px_24px_-6px_rgba(16,24,40,0.06)]'
function ProfileForm({ p, majors }: { p: any; majors: Catalog['items'] }) {
  const { user } = useAuth()
  const { tr } = useI18n()
  const profSchema = z.object({
    majorId: z.coerce.number().min(1, tr('Chọn ngành', 'Select major')),
    gpaValue: z.coerce.number().min(0, tr('GPA thang 0–4', 'GPA scale 0–4')).max(4, tr('GPA thang 0–4', 'GPA scale 0–4')),
    languageProficiencyText: z.string().max(255).optional(),
    phoneNumber: z.string().regex(/^(0|\+84)\d{8,10}$/, tr('SĐT không hợp lệ', 'Invalid phone number')).or(z.literal('')).optional(),
    summaryText: z.string().max(2000).optional(),
  })
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(profSchema),
    defaultValues: { majorId: p.major?.majorId, gpaValue: p.gpaValue, languageProficiencyText: p.languageProficiencyText ?? '', phoneNumber: p.phoneNumber ?? '', summaryText: p.summaryText ?? '' },
  })
  const save = useAct((v: any) => put('/students/me/profile', v), { ok: tr('Đã lưu hồ sơ', 'Profile saved'), invalidate: [['profile']] })
  const en = p.enrollment
  const dl = (k: string, v: React.ReactNode) => (
    <div className="flex items-center justify-between gap-gutter-sm"><dt className="font-label text-label-md text-on-surface-muted shrink-0 whitespace-nowrap">{k}</dt><dd className="text-right min-w-0 truncate">{v}</dd></div>
  )
  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-gutter-md items-stretch">
      <div className="lg:col-span-1 flex flex-col gap-gutter-md h-full">
        <article className={`${cardCls} p-gutter-md flex flex-col items-center text-center gap-gutter-sm`}>
          <img src="/avatar-student.jpg" alt={p.fullName ?? tr('Avatar sinh viên', 'Student avatar')} className="w-24 h-24 rounded-full object-cover object-top border-2 border-primary-border shadow-sm" />
          <div className="flex flex-col gap-0.5">
            <h2 className="font-headline text-headline-sm text-on-surface">{p.fullName}</h2>
            <p className="font-body text-body-md text-on-surface-muted tabular-nums">{p.studentCode}{p.major?.majorName ? ` · ${String(p.major.majorName).replace(/\s*\(.*\)$/, '')}` : ''}</p>
          </div>
        </article>
        <article className={`flex-1 ${cardCls} p-gutter-lg flex flex-col justify-between`}>
          <div>
            <header className="flex items-center justify-between gap-gutter-sm pb-gutter-sm mb-gutter-md border-b border-border-hairline">
              <h2 className="font-headline text-headline-sm text-on-surface whitespace-nowrap">{tr('Điều kiện OJT (FAP)', 'OJT Eligibility (FAP)')}</h2>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-surface-subtle border border-border-hairline text-on-surface-muted font-label text-label-sm whitespace-nowrap shrink-0"><Icon name="lock" className="text-[14px]" />{tr('Chỉ đọc', 'Read-only')}</span>
            </header>
            <dl className="flex flex-col gap-gutter-sm">
              {dl(tr('MSSV', 'Student ID'), <span className="font-mono text-mono-sm text-on-surface tabular-nums font-bold">{p.studentCode}</span>)}
              {dl(tr('Email trường', 'Campus email'), <span className="font-body text-body-md text-on-surface-secondary">{p.email ?? user?.email ?? '—'}</span>)}
              {dl(tr('Kỳ OJT', 'OJT Term'), <span className="font-body text-body-md text-on-surface-secondary">{en?.termName ?? '—'}</span>)}
              {dl(tr('Buổi định hướng', 'Orientation'), <span className={`font-label text-label-md ${en?.hasAttendedOrientation ? 'text-success' : 'text-on-surface-muted'}`}>{en?.hasAttendedOrientation ? tr('Đã tham dự', 'Attended') : tr('Chưa tham dự', 'Not attended')}</span>)}
              {dl(tr('Trạng thái kỳ', 'Term status'), en?.enrollmentStatus ? <StatusBadge status={en.enrollmentStatus} /> : <span className="text-on-surface-muted">—</span>)}
            </dl>
          </div>
        </article>
      </div>
      <article className={`lg:col-span-2 h-full ${cardCls} p-gutter-lg`}>
        <header className="pb-gutter-sm mb-gutter-md border-b border-border-hairline"><h2 className="font-headline text-headline-sm text-on-surface">{tr('Thông tin ứng tuyển cá nhân', 'Application Information')}</h2></header>
        <form className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm" onSubmit={handleSubmit((v) => save.mutate(v))}>
          <div className="md:col-span-2">
            <Field label={tr('Ngành học', 'Major')} required error={errors.majorId?.message as string}>
              <Select {...register('majorId')}><option value="">{tr('Chọn ngành', 'Select major')}</option>{majors.map((m) => <option key={m.itemId ?? m.id} value={m.itemId ?? m.id}>{m.name} ({m.code})</option>)}</Select>
            </Field>
          </div>
          <Field label={tr('GPA (thang 4.0)', 'GPA (4.0 scale)')} required error={errors.gpaValue?.message as string}><Input type="number" step="0.01" min="0" max="4" className="tabular-nums" {...register('gpaValue')} /></Field>
          <Field label={tr('Số điện thoại', 'Phone number')} error={errors.phoneNumber?.message}><Input className="tabular-nums" placeholder={tr('VD: 0901234567', 'e.g. 0901234567')} {...register('phoneNumber')} /></Field>
          <div className="md:col-span-2"><Field label={tr('Trình độ ngoại ngữ', 'Language proficiency')} error={errors.languageProficiencyText?.message}><Input placeholder={tr('VD: IELTS 6.5 / JLPT N3', 'e.g. IELTS 6.5 / JLPT N3')} {...register('languageProficiencyText')} /></Field></div>
          <div className="md:col-span-2"><Field label={tr('Tóm tắt mục tiêu & năng lực', 'Career objective & skills summary')}><Textarea rows={3} placeholder={tr('Tóm tắt định hướng vị trí OJT và kỹ năng nổi bật của bạn...', 'Summarize your OJT role interests and key skills...')} {...register('summaryText')} /></Field></div>
          <div className="md:col-span-2 flex justify-end pt-gutter-xs"><Button type="submit" loading={save.isPending} className="w-full sm:w-auto px-gutter-xl">{tr('Lưu hồ sơ', 'Save profile')}</Button></div>
        </form>
      </article>
    </div>
  )
}

/* ================= SCR-05 CV ================= */
export function CvsPage() {
  const { tr } = useI18n()
  const q = useQuery({ queryKey: ['cvs'], queryFn: () => get<Paged<Cv>>('/students/me/cvs', { pageSize: 50 }) })
  const [viewing, setViewing] = useState<{ url: string } | null>(null)
  const [drag, setDrag] = useState(false)
  const upload = useAct(async (f: File) => { const fd = new FormData(); fd.append('file', f); return (await http.post('/students/me/cvs', fd)).data.data }, { ok: tr('Đã tải CV lên', 'CV uploaded'), invalidate: [['cvs']] })
  const remove = useAct((id: number) => http.delete(`/students/me/cvs/${id}`), { ok: tr('Đã xóa CV', 'CV deleted'), invalidate: [['cvs']] })
  const view = useAct((id: number) => get<{ url: string }>(`/cvs/${id}/signed-url`), { onDone: setViewing })
  const pick = (f?: File | null) => { if (!f) return; if (!/\.pdf$/i.test(f.name)) toast.error(tr('Chỉ nhận tệp định dạng .pdf', 'Only .pdf files are accepted')); else if (f.size > 10 * 1024 * 1024) toast.error(tr('Tối đa 10 MB', 'Maximum 10 MB')); else upload.mutate(f) }
  const fmtSize = (b: number) => (b >= 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`)
  return (
    <div className="w-full max-w-[1080px] mx-auto flex flex-col gap-gutter-lg">
      <PageHeader title={tr('Quản lý CV', 'Manage CV')} subtitle={tr('Tải lên CV PDF để ứng tuyển và soát CV với AI', 'Upload a PDF CV to apply and review with AI')}
        action={<Link to="/student/profile"><Button variant="secondary" size="sm" icon="person">{tr('Hồ sơ cá nhân', 'Personal Profile')}</Button></Link>} />
      <section aria-label={tr('Tải lên CV mới', 'Upload new CV')}>
        <div onDragOver={(e) => { e.preventDefault(); setDrag(true) }} onDragLeave={() => setDrag(false)} onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files?.[0]) }}
          className={`bg-surface border-2 border-dashed rounded-lg p-gutter-xl flex flex-col items-center text-center gap-gutter-sm transition-colors duration-state-change ${drag ? 'border-fpt-orange bg-primary-tint/30' : 'border-border-steel hover:border-fpt-orange hover:bg-primary-tint/30'}`}>
          <div className="w-12 h-12 rounded-full bg-primary-tint border border-primary-border flex items-center justify-center text-primary"><Icon name="upload_file" className="text-[24px]" /></div>
          <h2 className="font-headline text-headline-sm text-on-surface">{tr('Kéo thả hoặc chọn tệp CV (PDF)', 'Drag & drop or choose a CV file (PDF)')}</h2>
          <p className="font-body text-body-md text-on-surface-muted">{tr('Tối đa 10 MB · Chỉ nhận định dạng', 'Max 10 MB · Only accepts')} <span className="font-mono text-mono-sm text-on-surface-body font-bold">.pdf</span></p>
          <label className="mt-gutter-xs cursor-pointer inline-flex items-center justify-center gap-gutter-sm h-11 px-gutter-lg rounded bg-fpt-orange text-on-primary font-label text-label-lg shadow-cta hover:bg-fpt-orange-soft active:translate-y-[1px] transition-colors duration-state-change">
            <Icon name={upload.isPending ? 'progress_activity' : 'add'} className={`text-[18px] ${upload.isPending ? 'animate-spin' : ''}`} />
            <span>{upload.isPending ? tr('Đang tải…', 'Uploading…') : tr('Chọn tệp PDF', 'Choose PDF file')}</span>
            <input type="file" accept="application/pdf" className="sr-only" onChange={(e) => { pick(e.target.files?.[0]); e.target.value = '' }} />
          </label>
        </div>
      </section>
      <section aria-label={tr('Danh sách CV đã tải', 'Uploaded CVs')} className="bg-surface border border-border-hairline rounded-md overflow-hidden shadow-[0_1px_2px_rgba(16,24,40,0.04)]">
        <Async q={q}>{(d) => (
          <>
            <div className="px-gutter-lg py-gutter-md border-b border-border-hairline"><h2 className="font-headline text-headline-sm text-on-surface">{tr('Danh sách CV đã tải', 'Uploaded CVs')} ({d.items.length})</h2></div>
            {d.items.length === 0 ? <Empty text={tr('Chưa có CV', 'No CVs uploaded')} icon="description" /> : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-surface-subtle border-b border-border-hairline">
                    <tr>{[tr('Tên tệp CV', 'File name'), tr('Dung lượng', 'Size'), tr('Trạng thái AI', 'AI Status'), tr('Kỹ năng trích xuất', 'Extracted skills'), tr('Ngày tải', 'Uploaded'), tr('Thao tác', 'Actions')].map((h, i) => <th key={h} scope="col" className={`px-gutter-md py-3 font-label text-label-sm uppercase text-on-surface-muted whitespace-nowrap ${i === 5 ? 'text-right' : ''}`}>{h}</th>)}</tr>
                  </thead>
                  <tbody className="divide-y divide-border-hairline">
                    {d.items.map((c) => (
                      <tr key={c.cvId} className="hover:bg-surface-canvas transition-colors duration-state-change">
                        <td className="px-gutter-md py-3.5 font-label text-label-md text-on-surface"><div className="flex items-center gap-gutter-sm"><Icon name="picture_as_pdf" className="text-[18px] text-primary" /><span className="break-words min-w-0">{c.originalFileName}</span></div></td>
                        <td className="px-gutter-md py-3.5 font-body text-body-md text-on-surface-secondary tabular-nums whitespace-nowrap">{fmtSize(c.fileSizeByte)}</td>
                        <td className="px-gutter-md py-3.5"><StatusBadge status={c.indexStatus} /></td>
                        <td className="px-gutter-md py-3.5"><div className="flex items-center gap-1 flex-wrap">
                          {c.skills.slice(0, 3).map((k) => <span key={k.skillId} className="px-2 py-0.5 rounded-full bg-surface-subtle border border-border-hairline text-on-surface-body font-label text-label-sm">{k.skillName}</span>)}
                          {c.skills.length > 3 && <span className="px-2 py-0.5 rounded-full bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm tabular-nums">+{c.skills.length - 3}</span>}
                        </div></td>
                        <td className="px-gutter-md py-3.5 font-body text-body-md text-on-surface-muted tabular-nums whitespace-nowrap">{fmtDate(c.createdAt)}</td>
                        <td className="px-gutter-md py-3.5 text-right whitespace-nowrap"><div className="inline-flex items-center gap-gutter-sm">
                          <button type="button" className="h-8 px-3 rounded bg-surface border border-border-steel text-on-surface-body font-label text-label-sm hover:bg-surface-subtle" onClick={() => view.mutate(c.cvId)}>{tr('Xem PDF', 'View PDF')}</button>
                          <button type="button" className="h-8 px-2.5 rounded text-error font-label text-label-sm hover:bg-error-bg" onClick={() => { if (confirm(tr('Xóa CV này?', 'Delete this CV?'))) remove.mutate(c.cvId) }}>{tr('Xóa', 'Delete')}</button>
                        </div></td>
                      </tr>))}
                  </tbody>
                </table>
              </div>)}
          </>)}</Async>
      </section>
      <Modal open={!!viewing} title={tr('Xem CV', 'View CV')} maxWidth={860} onClose={() => setViewing(null)} footer={<Button variant="secondary" onClick={() => setViewing(null)}>{tr('Đóng', 'Close')}</Button>}>
        <PdfViewer url={viewing?.url} />
      </Modal>
    </div>
  )
}

/* ================= SCR-06 Tìm vị trí ================= */
const orgInitials = (name: string) => {
  const skip = new Set(['CÔNG', 'TY', 'TNHH', 'CP', 'CỔ', 'PHẦN', 'MTV', 'ĐÀI', 'TẬP', 'ĐOÀN', 'NGÂN', 'HÀNG'])
  const w = name.toUpperCase().split(/\s+/).filter((x) => x && !skip.has(x))
  return ((w[0]?.[0] ?? '?') + (w[1]?.[0] ?? '')).slice(0, 2)
}

function OrgAvatar({ name, websiteUrl, size = 'md' }: { name: string; websiteUrl?: string | null; size?: 'md' | 'lg' }) {
  const [failed, setFailed] = useState(false)
  const logoUrl = !failed ? getOrgLogoUrl(name, websiteUrl) : null
  const dim = size === 'lg' ? 'w-12 h-12' : 'w-11 h-11'
  if (logoUrl) {
    return (
      <span className={`inline-flex items-center justify-center ${dim} rounded bg-white border border-border-hairline overflow-hidden shrink-0 p-1`}>
        <img src={logoUrl} alt={name} className="w-full h-full object-contain" onError={() => setFailed(true)} />
      </span>
    )
  }
  return (
    <span className={`inline-flex items-center justify-center ${dim} rounded bg-primary-tint border border-primary-border text-on-primary-tint font-label ${size === 'lg' ? 'text-headline-sm' : 'text-label-lg'} shrink-0`}>
      {orgInitials(name)}
    </span>
  )
}

const normSearch = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()

function OrgCombobox({ orgs, value, onChange, label, placeholder, emptyText }: {
  orgs: { itemId: number; name: string }[]
  value: string
  onChange: (id: string) => void
  label: string
  placeholder: string
  emptyText: string
}) {
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const wrapRef = useRef<HTMLDivElement>(null)
  const selected = orgs.find((o) => String(o.itemId) === value)

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', onDocClick)
    return () => document.removeEventListener('mousedown', onDocClick)
  }, [])

  const filtered = query.trim()
    ? orgs.filter((o) => normSearch(o.name).includes(normSearch(query.trim())))
    : orgs

  return (
    <div ref={wrapRef} className="relative flex flex-col gap-gutter-xs">
      <span className="font-label text-label-md text-on-surface-body">{label}</span>
      <div className="relative flex items-center">
        <Input
          type="text"
          className="pr-8"
          placeholder={placeholder}
          value={open ? query : (selected?.name ?? query)}
          onFocus={() => { setOpen(true); setQuery('') }}
          onChange={(e) => { setQuery(e.target.value); setOpen(true); if (!e.target.value && value) onChange('') }}
        />
        {(value || query) ? (
          <button type="button" aria-label="Clear" onClick={() => { onChange(''); setQuery(''); setOpen(false) }}
            className="absolute right-2.5 text-on-surface-muted hover:text-on-surface">
            <Icon name="close" className="text-[16px]" />
          </button>
        ) : (
          <Icon name="expand_more" className="pointer-events-none absolute right-2.5 text-[18px] text-on-surface-muted" />
        )}
      </div>
      {open && (
        <ul role="listbox" className="absolute top-full left-0 right-0 z-30 mt-1 max-h-60 overflow-y-auto bg-surface border border-border-warm rounded-md shadow-lg py-1">
          <li>
            <button type="button" onClick={() => { onChange(''); setQuery(''); setOpen(false) }}
              className={`w-full text-left px-3 py-2 font-body text-body-md hover:bg-surface-subtle ${!value ? 'bg-primary-tint text-on-primary-tint font-label' : 'text-on-surface-secondary'}`}>
              {placeholder}
            </button>
          </li>
          {filtered.length === 0 ? (
            <li className="px-3 py-2 font-body text-body-sm text-on-surface-muted">{emptyText}</li>
          ) : filtered.map((o) => (
            <li key={o.itemId}>
              <button type="button" onClick={() => { onChange(String(o.itemId)); setQuery(''); setOpen(false) }}
                className={`w-full text-left px-3 py-2 font-body text-body-md hover:bg-surface-subtle truncate ${String(o.itemId) === value ? 'bg-primary-tint text-on-primary-tint font-label' : 'text-on-surface'}`}>
                {o.name}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

const JOB_FILTER_KEY = 'smartojt.jobSearch.query'

export function JobSearchPage() {
  const { lang, tr } = useI18n()
  const [searchParams, setSearchParams] = useSearchParams()
  const readFilters = (sp: URLSearchParams) => ({
    keyword: sp.get('q') ?? '',
    organizationId: sp.get('org') ?? '',
    majorId: sp.get('major') ?? '',
    workMode: sp.get('mode') ?? '',
    hasAllowance: sp.get('allowance') === '1',
    onlyRemainingQuota: true,
  })
  const [page, setPage] = useState(() => Math.max(1, Number(searchParams.get('page') || 1)))
  const [f, setF] = useState(() => readFilters(searchParams))
  const [applied, setApplied] = useState(() => readFilters(searchParams))

  const syncUrl = (next: typeof f, nextPage: number) => {
    const p = new URLSearchParams()
    if (next.keyword) p.set('q', next.keyword)
    if (next.organizationId) p.set('org', next.organizationId)
    if (next.majorId) p.set('major', next.majorId)
    if (next.workMode) p.set('mode', next.workMode)
    if (next.hasAllowance) p.set('allowance', '1')
    if (nextPage > 1) p.set('page', String(nextPage))
    const qs = p.toString()
    sessionStorage.setItem(JOB_FILTER_KEY, qs ? `?${qs}` : '')
    setSearchParams(p, { replace: true })
  }

  const majors = useQuery({ queryKey: ['majors'], queryFn: () => get<Catalog>('/catalogs/majors') })
  const orgs = useQuery({ queryKey: ['orgs-catalog'], queryFn: () => get<Catalog>('/catalogs/organizations') })
  const q = useQuery({
    queryKey: ['jobs', page, applied],
    queryFn: () => get<Paged<PostingRow>>('/job-postings', {
      page, pageSize: 12,
      keyword: applied.keyword || undefined,
      organizationId: applied.organizationId || undefined,
      majorId: applied.majorId || undefined,
      workMode: applied.workMode || undefined,
      hasAllowance: applied.hasAllowance || undefined,
      onlyRemainingQuota: applied.onlyRemainingQuota,
    }),
  })
  const run = (next = f, nextPage = 1) => {
    setPage(nextPage)
    setF(next)
    setApplied(next)
    syncUrl(next, nextPage)
  }
  const changePage = (nextPage: number) => {
    setPage(nextPage)
    syncUrl(applied, nextPage)
  }
  useEffect(() => {
    const t = setTimeout(() => {
      if (f.keyword !== applied.keyword) {
        const next = { ...applied, keyword: f.keyword }
        setPage(1)
        setApplied(next)
        syncUrl(next, 1)
      }
    }, 250)
    return () => clearTimeout(t)
  }, [f.keyword, applied])
  const hasActiveFilter = !!(f.keyword || f.organizationId || f.majorId || f.workMode || f.hasAllowance)
  const reset = () => {
    const init = { keyword: '', organizationId: '', majorId: '', workMode: '', hasAllowance: false, onlyRemainingQuota: true }
    run(init, 1)
  }
  return (
    <>
      <PageHeader title={tr('Tìm kiếm vị trí OJT', 'Find OJT Positions')} subtitle={q.data ? tr(`${q.data.totalItems} vị trí đang mở tuyển, đã được P. QHDN kiểm duyệt.`, `${q.data.totalItems} open positions verified by Industry Relations.`) : tr('Vị trí đã được P. QHDN kiểm duyệt.', 'Positions verified by Industry Relations.')} />
      <section aria-label={tr('Bộ lọc tìm kiếm vị trí', 'Job search filters')} className="bg-surface border border-border-warm rounded-md p-gutter-md shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-sm">
        <form className="grid grid-cols-1 md:grid-cols-12 gap-gutter-md items-end" onSubmit={(e) => { e.preventDefault(); run() }}>
          <label className="md:col-span-3 flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface-body">{tr('Từ khóa tìm kiếm', 'Search keywords')}</span>
            <div className="relative flex items-center">
              <Icon name="search" className="absolute left-3 text-[18px] text-on-surface-muted" />
              <Input type="search" className="pl-10" placeholder={tr('Vị trí, công ty, kỹ năng...', 'Role, company, skill...')} value={f.keyword} onChange={(e) => setF({ ...f, keyword: e.target.value })} />
            </div>
          </label>
          <div className="md:col-span-3">
            <OrgCombobox
              orgs={orgs.data?.items ?? []}
              value={f.organizationId}
              onChange={(organizationId) => run({ ...f, organizationId })}
              label={tr('Doanh nghiệp', 'Company')}
              placeholder={tr('Tất cả doanh nghiệp', 'All companies')}
              emptyText={tr('Không tìm thấy doanh nghiệp', 'No matching company')}
            />
          </div>
          <div className="md:col-span-2"><Field label={tr('Chuyên ngành', 'Major')}><Select value={f.majorId} onChange={(e) => run({ ...f, majorId: e.target.value })}><option value="">{tr('Tất cả chuyên ngành', 'All majors')}</option>{majors.data?.items.map((m) => <option key={m.itemId} value={m.itemId}>{m.name} ({m.code})</option>)}</Select></Field></div>
          <div className="md:col-span-2"><Field label={tr('Hình thức', 'Work mode')}><Select value={f.workMode} onChange={(e) => run({ ...f, workMode: e.target.value })}><option value="">{tr('Tất cả', 'All')}</option><option value="ONSITE">{tr('Tại văn phòng', 'Onsite')}</option><option value="HYBRID">{tr('Kết hợp', 'Hybrid')}</option><option value="ONLINE">{tr('Trực tuyến (Online)', 'Online')}</option></Select></Field></div>
          <div className="md:col-span-2">
            <button type="button" onClick={reset} disabled={!hasActiveFilter}
              className="w-full inline-flex items-center justify-center gap-gutter-sm h-11 px-gutter-md rounded border border-border-steel bg-surface text-on-surface-body font-label text-label-lg hover:bg-surface-subtle disabled:opacity-45 disabled:cursor-not-allowed active:translate-y-[1px] transition-colors duration-state-change whitespace-nowrap">
              <Icon name="restart_alt" className="text-[18px]" />{tr('Xóa bộ lọc', 'Reset filters')}
            </button>
          </div>
        </form>
        <div className="flex flex-wrap items-center gap-gutter-sm pt-gutter-sm border-t border-border-hairline">
          <label className="flex items-center gap-gutter-xs font-label text-label-sm text-on-surface-secondary cursor-pointer"><input type="checkbox" checked={f.hasAllowance} onChange={(e) => run({ ...f, hasAllowance: e.target.checked })} />{tr('Chỉ hiện vị trí có trợ cấp', 'With allowance only')}</label>
        </div>
      </section>
      <Async q={q}>{(d) => d.items.length === 0 ? <Empty text={tr('Không có vị trí phù hợp', 'No matching positions')} icon="search_off" /> : (
        <>
          <section aria-label={tr('Danh sách vị trí OJT phù hợp', 'Matching OJT positions')} className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md items-stretch">{d.items.map((p) => (
            <article key={p.postingId} className="h-full bg-surface border border-border-warm rounded-lg p-gutter-lg shadow-card flex flex-col justify-between gap-gutter-md">
              <div className="flex flex-col gap-gutter-md">
                <div className="flex items-start justify-between gap-gutter-sm">
                  <div className="flex items-center gap-gutter-sm min-w-0">
                    <OrgAvatar name={p.organizationName} websiteUrl={p.websiteUrl} />
                    <div className="min-w-0">
                      <h2 className="font-headline text-headline-sm text-on-surface line-clamp-2">{p.postingTitle}</h2>
                      <p className="font-body text-body-md text-on-surface-secondary truncate">{p.organizationName}</p>
                    </div>
                  </div>
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full font-label text-label-sm shrink-0 whitespace-nowrap text-white ${p.workMode === 'HYBRID' ? 'bg-indigo-500' : p.workMode === 'ONLINE' ? 'bg-sky-500' : 'bg-blue-500'}`}>{vi(p.workMode, lang)}</span>
                </div>
                <div className="flex flex-wrap items-center gap-gutter-xs">
                  {(p.skills ?? []).slice(0, 3).map((k) => <span key={k.skillName} className="px-2.5 py-0.5 rounded-full bg-surface-subtle border border-border-hairline text-on-surface-body font-label text-label-sm">{k.skillName}</span>)}
                  {p.hasAllowance && <span className="px-2.5 py-0.5 rounded-full bg-success-bg border border-success-border text-success font-label text-label-sm">{p.allowanceDisplay ?? (p.allowanceAmount ? fmtMoney(p.allowanceAmount) : tr('Có trợ cấp', 'Allowance'))}</span>}
                </div>
              </div>
              <div className="pt-gutter-md border-t border-border-hairline flex items-center justify-between gap-gutter-sm">
                <span className="font-body text-body-md text-on-surface-muted tabular-nums">{tr(`Còn ${p.remainingQuota}/${p.quotaCount} chỉ tiêu · Hạn ${fmtDate(p.deadlineAt)}`, `${p.remainingQuota}/${p.quotaCount} slots left · Due ${fmtDate(p.deadlineAt)}`)}</span>
                <Link to={`/student/jobs/${p.postingId}`}><Button icon="arrow_forward" className="flex-row-reverse whitespace-nowrap">{tr('Xem chi tiết', 'View details')}</Button></Link>
              </div>
            </article>))}</section>
          <Pagination page={d.page} totalPages={d.totalPages} onChange={changePage} />
        </>)}</Async>
      <Banner tone="info">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span>{tr('Bạn đã được một doanh nghiệp ngoài danh sách trường tiếp nhận thực tập OJT?', 'Already accepted by an enterprise outside the university list?')}</span>
          <Link to="/student/proposals" className="font-label text-primary underline underline-offset-2 whitespace-nowrap">{tr('Đề xuất doanh nghiệp OJT →', 'Propose OJT Enterprise →')}</Link>
        </div>
      </Banner>
    </>
  )
}

/* ================= SCR-07 Chi tiết vị trí + CV Coach ================= */
export function JobDetailPage() {
  const { lang, tr } = useI18n()
  const { postingId } = useParams()
  const nav = useNavigate()
  const q = useQuery({ queryKey: ['job', postingId], queryFn: () => get<any>(`/job-postings/${postingId}`) })
  const cvs = useQuery({ queryKey: ['cvs'], queryFn: () => get<Paged<Cv>>('/students/me/cvs', { pageSize: 50 }) })
  const prof = useQuery({ queryKey: ['profile'], queryFn: () => get<any>('/students/me/profile') })
  const [cvId, setCvId] = useState('')
  const [confirm, setConfirm] = useState(false)
  const [leftPdf, setLeftPdf] = useState<{ kind: 'jd' | 'cv'; title: string; subtitle: string; url: string } | null>(null)
  const [coach, setCoach] = useState<any>(null)
  useEffect(() => { setLeftPdf(null) }, [postingId])
  useEffect(() => {
    if (!cvId && cvs.data?.items?.length) setCvId(String(cvs.data.items[0].cvId))
  }, [cvId, cvs.data])
  const selectedCv = cvs.data?.items.find((c) => String(c.cvId) === cvId)
  const viewCv = useAct((id: number) => get<{ url: string }>(`/cvs/${id}/signed-url`), {
    onDone: (r) => {
      setLeftPdf({ kind: 'cv', title: tr('Hồ sơ CV của bạn (.pdf)', 'Your CV Document (.pdf)'), subtitle: selectedCv?.originalFileName ?? '', url: r.url })
    },
  })
  const run = useAct((refresh: boolean) => post<any>('/ai/cv-coach', { cvId: Number(cvId), postingId: Number(postingId), refresh }), { onDone: setCoach })
  const cardShadow = 'shadow-[0_1px_2px_rgba(16,24,40,0.04),0_8px_24px_-6px_rgba(16,24,40,0.06)]'
  const section = (title: string, children: React.ReactNode, last?: boolean) => (
    <div className={`flex flex-col gap-gutter-sm ${last ? 'pt-gutter-md border-t border-border-hairline' : ''}`}><h2 className="font-headline text-headline-sm text-on-surface">{title}</h2>{children}</div>
  )
  return (
    <Async q={q}>{(p) => {
      const matched: string[] = (coach?.matchedSkills ?? []).map((m: any) => m.skillName ?? m)
      const good = coach && coach.score >= 70
      const jdPdfUrl = getOrgJdPdfUrl(p.organizationName)
      const backQuery = sessionStorage.getItem(JOB_FILTER_KEY) ?? ''
      return (
        <>
          <div><Link to={`/student/jobs${backQuery}`} className="inline-flex items-center gap-1.5 font-label text-label-md text-on-surface-secondary hover:text-primary transition-colors duration-state-change"><Icon name="arrow_back" className="text-[18px]" />{tr('Quay lại danh sách vị trí', 'Back to job list')}</Link></div>
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-stretch">
            <section aria-label={tr('Chi tiết vị trí tuyển dụng', 'Job posting details')} className={`lg:col-span-7 h-full bg-surface border border-border-warm rounded-xl p-gutter-lg ${cardShadow} flex flex-col gap-gutter-lg relative`}>
              {leftPdf ? (
                <div className="flex-1 flex flex-col gap-gutter-sm">
                  <div className="flex items-center justify-between gap-2 pb-2.5 border-b border-border-hairline shrink-0">
                    <div className="flex items-center gap-2 min-w-0">
                      <Icon name="picture_as_pdf" className="text-[20px] text-primary shrink-0" />
                      <span className="font-headline text-label-lg text-on-surface truncate">{leftPdf.title}</span>
                      {leftPdf.subtitle && <span className="hidden sm:inline font-body text-body-sm text-on-surface-muted truncate">· {leftPdf.subtitle}</span>}
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      {leftPdf.kind === 'cv' && jdPdfUrl && (
                        <button type="button" onClick={() => setLeftPdf({ kind: 'jd', title: tr('Hồ sơ JD (.pdf)', 'JD (.pdf)'), subtitle: p.organizationName, url: jdPdfUrl })}
                          className="inline-flex items-center gap-1 h-8 px-2.5 rounded border border-border-steel bg-surface text-on-surface-body font-label text-label-sm hover:bg-surface-subtle whitespace-nowrap">
                          <Icon name="picture_as_pdf" className="text-[15px]" />{tr('Xem JD.pdf', 'View JD.pdf')}
                        </button>
                      )}
                      <button type="button" onClick={() => setLeftPdf(null)}
                        className="inline-flex items-center gap-1 h-8 px-2.5 rounded border border-border-steel bg-surface text-on-surface-body font-label text-label-sm hover:bg-surface-subtle whitespace-nowrap">
                        <Icon name="close" className="text-[15px]" />{tr('Quay lại mô tả', 'Back')}
                      </button>
                    </div>
                  </div>
                  <div className="flex-1 w-full min-h-[540px] rounded-lg border border-border-hairline overflow-hidden bg-surface-subtle">
                    <iframe title={leftPdf.title} src={`${leftPdf.url}#view=FitH&navpanes=0`} className="w-full h-full border-0" />
                  </div>
                </div>
              ) : (
                <>
                  <div className="flex flex-col gap-gutter-md pb-gutter-md border-b border-border-hairline">
                    <div className="flex items-start justify-between gap-gutter-md">
                      <div className="flex items-start gap-gutter-md min-w-0">
                        <OrgAvatar name={p.organizationName ?? p.postingTitle} websiteUrl={p.websiteUrl} size="lg" />
                        <div className="min-w-0">
                          <h1 className="font-headline text-headline-lg text-on-surface">{p.postingTitle}</h1>
                          <p className="font-body text-body-md text-on-surface-secondary mt-gutter-xs">{[p.organizationName, p.workLocationText].filter(Boolean).join(' · ')}</p>
                        </div>
                      </div>
                      {jdPdfUrl && (
                        <Button size="sm" variant="secondary" icon="picture_as_pdf" className="shrink-0 whitespace-nowrap" onClick={() => setLeftPdf({ kind: 'jd', title: tr('Hồ sơ JD gốc (.pdf)', 'Original JD Document (.pdf)'), subtitle: p.organizationName, url: jdPdfUrl })}>
                          {tr('Xem JD.pdf', 'View JD.pdf')}
                        </Button>
                      )}
                    </div>
                    <div className="flex flex-wrap items-center gap-gutter-sm">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full font-label text-label-sm shrink-0 whitespace-nowrap text-white ${p.workMode === 'HYBRID' ? 'bg-indigo-500' : p.workMode === 'ONLINE' ? 'bg-sky-500' : 'bg-blue-500'}`}>{vi(p.workMode, lang)}</span>
                      <Pill tone="success">{tr(`Còn ${p.remainingQuota}/${p.quotaCount} chỉ tiêu`, `${p.remainingQuota}/${p.quotaCount} slots left`)}</Pill>
                      <Pill>{tr('Hạn nộp:', 'Deadline:')} {fmtDate(p.deadlineAt)}</Pill>
                      {p.hasAllowance && <Pill tone="info">{p.allowanceDisplay ?? `${fmtMoney(p.allowanceAmount)}${tr('/tháng', '/month')}`}</Pill>}
                      {p.postingStatus && p.postingStatus !== 'PUBLISHED' && <StatusBadge status={p.postingStatus} />}
                    </div>
                  </div>
                  {section(tr('Mô tả công việc', 'Job Description'), <p className="whitespace-pre-line font-body text-body-md text-on-surface-body">{p.jobDescriptionText ?? '—'}</p>)}
                  {p.requirementText && section(tr('Yêu cầu', 'Requirements'), <p className="whitespace-pre-line font-body text-body-md text-on-surface-body">{p.requirementText}</p>)}
                  {p.skills?.length > 0 && section(tr('Yêu cầu kỹ năng', 'Required Skills'), (
                    <div className="flex flex-wrap items-center gap-gutter-sm">{p.skills.map((k: Skill) => (
                      <span key={k.skillId ?? k.skillName} className={`px-3 py-1 rounded-full border font-label text-label-sm ${k.isRequired ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface-subtle border-border-hairline text-on-surface-body'}`}>{k.skillName}</span>))}</div>), true)}
                </>
              )}
            </section>
            <aside aria-label={tr('Nộp đơn và Soát CV với AI', 'Apply & Pre-Apply CV Coach')} className="lg:col-span-5 flex flex-col gap-gutter-lg">
              <section className={`bg-surface border border-border-warm rounded-lg p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
                <div className="flex items-center justify-between gap-gutter-sm">
                  <h2 className="font-headline text-headline-sm text-on-surface">{tr('Ứng tuyển vị trí này', 'Apply for this position')}</h2>
                </div>
                {p.hasApplied ? (
                  <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
                    <Pill tone="success">{tr('Bạn đã nộp đơn vị trí này', 'You have already applied to this position')}</Pill>
                    {p.activeApplicationId && (
                      <Link to={`/student/applications/${p.activeApplicationId}`} className="inline-flex items-center gap-1 font-label text-label-md text-primary hover:underline">
                        {tr('Xem đơn ứng tuyển', 'View application')}<Icon name="arrow_forward" className="text-[16px]" />
                      </Link>
                    )}
                  </div>
                ) : (
                  <>
                    <Field label={tr('Chọn CV nộp ứng tuyển', 'Select CV to apply')}>
                      <div className="flex items-center gap-gutter-sm">
                        <Select className="flex-1 min-w-0" value={cvId} onChange={(e) => setCvId(e.target.value)}>
                          <option value="">{tr('— Chọn CV —', '— Select CV —')}</option>
                          {cvs.data?.items.map((c) => <option key={c.cvId} value={c.cvId}>{c.originalFileName}</option>)}
                        </Select>
                        <Button size="sm" variant="secondary" icon="visibility" className="shrink-0 whitespace-nowrap" disabled={!cvId} loading={viewCv.isPending} onClick={() => viewCv.mutate(Number(cvId))}>
                          {tr('Xem CV', 'View CV')}
                        </Button>
                      </div>
                    </Field>
                    {cvs.data?.items.length === 0 && (
                      <Link to="/student/cvs" className="text-primary text-body-md hover:underline">{tr('Tải CV lên trước để nộp đơn', 'Upload a CV first to apply')}</Link>
                    )}
                    <Button full icon="send" disabled={!cvId} onClick={() => setConfirm(true)}>{tr('Nộp đơn ứng tuyển ngay', 'Apply now')}</Button>
                  </>
                )}
              </section>
              <section className={`bg-surface border border-border-warm rounded-lg p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
                <div className="flex items-center justify-between gap-gutter-sm">
                  <div>
                    <h2 className="font-headline text-headline-sm text-on-surface">{tr('Soát CV với AI', 'AI CV Coach')}</h2>
                    <p className="text-label-sm text-on-surface-muted">{tr('Tùy chọn — không bắt buộc trước khi nộp đơn', 'Optional — not required before applying')}</p>
                  </div>
                  <Chip>{tr('AI Phân tích', 'AI Analysis')}</Chip>
                </div>
                {p.hasApplied && (
                  <Field label={tr('Chọn CV để xem hoặc phân tích', 'Select CV to view or analyze')}>
                    <div className="flex items-center gap-gutter-sm">
                      <Select className="flex-1 min-w-0" value={cvId} onChange={(e) => setCvId(e.target.value)}>
                        <option value="">{tr('— Chọn CV —', '— Select CV —')}</option>
                        {cvs.data?.items.map((c) => <option key={c.cvId} value={c.cvId}>{c.originalFileName}</option>)}
                      </Select>
                      <Button size="sm" variant="secondary" icon="visibility" className="shrink-0 whitespace-nowrap" disabled={!cvId} loading={viewCv.isPending} onClick={() => viewCv.mutate(Number(cvId))}>
                        {tr('Xem CV', 'View CV')}
                      </Button>
                    </div>
                  </Field>
                )}
                <Button variant="secondary" full icon="auto_awesome" disabled={!cvId} loading={run.isPending} onClick={() => run.mutate(false)}>{tr('Phân tích CV với AI', 'Run CV Coach')}</Button>
                {coach && (
                  <>
                    <div className={`${good ? 'bg-success-bg border-success-border' : 'bg-warning-bg border-warning-border'} border rounded-md p-gutter-md flex items-center justify-between gap-gutter-md`}>
                      <div className="flex flex-col gap-gutter-xs"><span className={`font-label text-label-md ${good ? 'text-success' : 'text-warning'}`}>{tr('Độ phù hợp với JD', 'JD Match Score')}</span><span className="font-body text-body-md text-on-surface-secondary">{good ? tr('Đạt ngưỡng đề xuất ứng tuyển', 'Meets recommended threshold') : tr('Nên bổ sung CV trước khi nộp', 'Consider updating your CV before applying')}</span></div>
                      <span className={`font-display text-display-lg tabular-nums shrink-0 ${good ? 'text-success' : 'text-warning'}`}>{Math.round(coach.score)}%</span>
                    </div>
                    {(matched.length > 0 || coach.missingSkills?.length > 0) && (
                      <div className="flex flex-col gap-gutter-sm">
                        <span className="font-label text-label-md text-on-surface-body">{tr('Kết quả đối chiếu kỹ năng', 'Skill match breakdown')}</span>
                        <div className="flex flex-wrap items-center gap-gutter-xs">
                          {matched.map((m) => <span key={m} className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-success-bg border border-success-border text-success font-label text-label-sm"><Icon name="check" className="text-[14px]" />{m}</span>)}
                          {coach.missingSkills?.map((m: any) => <span key={m.skillName} className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-warning-bg border border-warning-border text-warning font-label text-label-sm"><Icon name="priority_high" className="text-[14px]" />{tr('Thiếu:', 'Missing:')} {m.skillName}</span>)}
                        </div>
                      </div>)}
                    {coach.summary && (
                      <div className="flex flex-col gap-gutter-xs bg-surface-canvas border border-border-hairline rounded-md p-gutter-md">
                        <span className="font-label text-label-md text-on-surface">{tr('Tóm tắt đánh giá CV', 'CV Evaluation Summary')}</span>
                        <AiSummaryList text={coach.summary} />
                      </div>
                    )}
                    <p className="text-label-sm text-on-surface-muted">{tr('AI chỉ gợi ý, không thay thế đánh giá của đơn vị.', 'AI suggestions are advisory and do not replace recruiter evaluation.')}</p>
                  </>)}
              </section>
            </aside>
          </div>
          {coach && (coach.evidences?.length > 0 || coach.rewriteTips?.length > 0) && (
            <section aria-label={tr('Dẫn chứng & Gợi ý điều chỉnh CV', 'CV Evidence & Rewrite Suggestions')} className={`bg-surface border border-border-warm rounded-xl p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
              <div className="flex items-center justify-between gap-gutter-sm pb-gutter-sm border-b border-border-hairline">
                <div className="flex items-center gap-gutter-sm">
                  <Icon name="auto_awesome" className="text-[20px] text-primary" />
                  <h2 className="font-headline text-headline-sm text-on-surface">{tr('Dẫn chứng & AI gợi ý điều chỉnh CV khớp JD (STAR)', 'CV Evidence & AI STAR Rewrite Suggestions')}</h2>
                </div>
                <Chip>{tr('AI Phân tích', 'AI Analysis')}</Chip>
              </div>
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-start">
                {coach.evidences?.length > 0 && (
                  <div className={`${coach.rewriteTips?.length > 0 ? 'lg:col-span-5' : 'lg:col-span-12'} flex flex-col gap-gutter-sm`}>
                    <span className="font-label text-label-md text-on-surface">{tr('Dẫn chứng trích từ CV', 'CV Evidence')}</span>
                    <div className="flex flex-col gap-gutter-sm">
                      {coach.evidences.slice(0, 4).map((e: any) => (
                        <p key={e.itemOrder} className="bg-primary-peach border-l-2 border-primary rounded-r px-gutter-md py-2 font-body text-body-md italic text-on-surface-body">“{e.quote}”</p>
                      ))}
                    </div>
                  </div>
                )}
                {coach.rewriteTips?.length > 0 && (
                  <div className={`${coach.evidences?.length > 0 ? 'lg:col-span-7' : 'lg:col-span-12'} flex flex-col gap-gutter-sm bg-surface-canvas border border-border-hairline rounded-lg p-gutter-md`}>
                    <span className="font-label text-label-md text-on-surface">{tr('AI gợi ý điều chỉnh CV khớp JD (STAR)', 'AI STAR Rewrite Suggestions')}</span>
                    <ul className="flex flex-col gap-gutter-md list-disc pl-4">
                      {coach.rewriteTips.map((t: any, idx: number) => (
                        <AiTipItem key={t.itemOrder ?? idx} text={t.text} />
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </section>
          )}
          <ApplyConfirmationModal
            open={confirm}
            onClose={() => setConfirm(false)}
            posting={p}
            cvId={Number(cvId)}
            cvFileName={selectedCv?.originalFileName ?? ''}
            selectedCv={selectedCv}
            profile={prof.data}
            profileLoading={prof.isLoading}
            onSubmitted={(appId) => { setConfirm(false); nav(`/student/applications/${appId}`) }}
          />
        </>)
    }}</Async>
  )
}

interface OjtExtraFields {
  vneidAddress: string
  emergencyPhone: string
  certificates: string
  socialLinks: string
}

const emptyOjtExtra = (): OjtExtraFields => ({ vneidAddress: '', emergencyPhone: '', certificates: '', socialLinks: '' })

function loadOjtExtra(studentCode?: string): OjtExtraFields {
  if (!studentCode) return emptyOjtExtra()
  try {
    const raw = localStorage.getItem(`smartojt_ojt_form_extra_${studentCode}`)
    if (!raw) return emptyOjtExtra()
    const parsed = JSON.parse(raw)
    return {
      vneidAddress: parsed.vneidAddress ?? '',
      emergencyPhone: parsed.emergencyPhone ?? '',
      certificates: parsed.certificates ?? '',
      socialLinks: parsed.socialLinks ?? '',
    }
  } catch { return emptyOjtExtra() }
}

function buildAiCvSuggestions(profile: any, selectedCv: Cv | undefined, posting: any): Record<string, string> {
  const skills = (selectedCv?.skills ?? []).map((s) => s.skillName).filter(Boolean)
  const skillText = skills.length > 0 ? skills.slice(0, 4).join(', ') : 'Software Engineering, Web/Backend Development'
  const majorName = profile?.major?.majorName ? String(profile.major.majorName).replace(/\s*\(.*\)$/, '') : 'Kỹ thuật phần mềm'
  const gpa = profile?.gpaValue != null ? String(profile.gpaValue) : '3.45'
  const handle = (profile?.email ? String(profile.email).split('@')[0] : profile?.studentCode ?? 'student').toLowerCase().replace(/[^a-z0-9_-]/g, '')

  const hasAiSkills = skills.some((s) => /python|pytorch|tensorflow|ai|ml|opencv|llm/i.test(s))
  const certs = hasAiSkills
    ? '- AI For Everyone, DeepLearning.AI\n- Generative AI in Software Development, Amazon\n- Software Engineering Specialization, HKUST'
    : skills.length > 0
      ? `- ${skills.slice(0, 2).map((s) => `${s} Developer Certificate`).join('\n- ')}\n- Software Engineering Specialization, HKUST`
      : '- Software Engineering Specialization, HKUST\n- MOS'

  return {
    phoneNumber: '0383371859',
    gpaValue: gpa,
    languageProficiencyText: 'English: Intermediate (IELTS 6.0 / đọc hiểu tài liệu kỹ thuật)',
    vneidAddress: '184 - 27/3 - Trại Lòn - Nhơn Ninh - Tây Ninh',
    emergencyPhone: '0986914562',
    socialLinks: `https://github.com/${handle}`,
    certificates: certs,
    summaryText: `Sinh viên ngành ${majorName} (GPA ${gpa}/4.0), có nền tảng về ${skillText}. Mong muốn ứng tuyển vị trí ${posting?.postingTitle ?? 'Thực tập sinh'} tại ${posting?.organizationName ?? 'Doanh nghiệp'} để áp dụng kiến thức chuyên môn vào dự án thực tế.`,
  }
}

function GhostInput({
  value, onChange, suggestion, isFilling, placeholder, type = 'text', step, min, max,
}: {
  value: string
  onChange: (v: string) => void
  suggestion?: string
  isFilling?: boolean
  placeholder?: string
  type?: string
  step?: string
  min?: string
  max?: string
}) {
  const { tr } = useI18n()
  const showGhost = !value && Boolean(suggestion) && !isFilling
  return (
    <div className="relative w-full">
      <Input
        type={type}
        step={step}
        min={min}
        max={max}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Tab' && !value && suggestion) {
            e.preventDefault()
            onChange(suggestion)
          }
        }}
        placeholder={showGhost ? '' : placeholder}
        className={`${showGhost || isFilling ? 'pr-24' : ''} ${isFilling ? '!border-primary ring-2 ring-primary-peach bg-primary-peach/25 transition-all duration-300' : ''}`}
      />
      {showGhost && suggestion && (
        <>
          <div aria-hidden className="pointer-events-none absolute inset-y-0 left-0 right-24 flex items-center px-gutter-md font-body text-body-md text-on-surface-muted/60 truncate">
            {suggestion}
          </div>
          <button
            type="button"
            tabIndex={-1}
            onClick={() => onChange(suggestion)}
            title={tr('Nhấn Tab hoặc click để AI điền nhanh', 'Press Tab or click to auto-fill')}
            className="absolute right-2 top-1/2 -translate-y-1/2 inline-flex items-center gap-1 px-2 py-0.5 rounded bg-primary-peach border border-primary-border text-primary font-label text-[11px] hover:bg-primary-tint transition-colors"
          >
            <Icon name="auto_awesome" className="text-[12px]" />
            Tab ↹
          </button>
        </>
      )}
      {isFilling && (
        <span className="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 inline-flex items-center gap-1 px-2 py-0.5 rounded bg-primary text-white font-label text-[11px] animate-pulse">
          <Icon name="progress_activity" className="text-[12px] animate-spin" />
          AI...
        </span>
      )}
    </div>
  )
}

function GhostTextarea({
  value, onChange, suggestion, isFilling, placeholder, rows = 2,
}: {
  value: string
  onChange: (v: string) => void
  suggestion?: string
  isFilling?: boolean
  placeholder?: string
  rows?: number
}) {
  const { tr } = useI18n()
  const showGhost = !value && Boolean(suggestion) && !isFilling
  return (
    <div className="relative w-full">
      <Textarea
        rows={rows}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Tab' && !value && suggestion) {
            e.preventDefault()
            onChange(suggestion)
          }
        }}
        placeholder={showGhost ? '' : placeholder}
        className={`${showGhost || isFilling ? 'pr-24' : ''} ${isFilling ? '!border-primary ring-2 ring-primary-peach bg-primary-peach/25 transition-all duration-300' : ''}`}
      />
      {showGhost && suggestion && (
        <>
          <div aria-hidden className="pointer-events-none absolute inset-0 px-gutter-md py-2.5 pr-24 font-body text-body-md text-on-surface-muted/60 whitespace-pre-line overflow-hidden">
            {suggestion}
          </div>
          <button
            type="button"
            tabIndex={-1}
            onClick={() => onChange(suggestion)}
            title={tr('Nhấn Tab hoặc click để AI điền nhanh', 'Press Tab or click to auto-fill')}
            className="absolute right-2 top-2.5 inline-flex items-center gap-1 px-2 py-0.5 rounded bg-primary-peach border border-primary-border text-primary font-label text-[11px] hover:bg-primary-tint transition-colors"
          >
            <Icon name="auto_awesome" className="text-[12px]" />
            Tab ↹
          </button>
        </>
      )}
      {isFilling && (
        <span className="pointer-events-none absolute right-2 top-2.5 inline-flex items-center gap-1 px-2 py-0.5 rounded bg-primary text-white font-label text-[11px] animate-pulse">
          <Icon name="progress_activity" className="text-[12px] animate-spin" />
          AI...
        </span>
      )}
    </div>
  )
}

function ApplyConfirmationModal({
  open, onClose, posting, cvId, cvFileName, selectedCv, profile, profileLoading, onSubmitted,
}: {
  open: boolean
  onClose: () => void
  posting: any
  cvId: number
  cvFileName: string
  selectedCv?: Cv
  profile: any
  profileLoading: boolean
  onSubmitted: (applicationId: number) => void
}) {
  const { tr } = useI18n()
  const [phoneNumber, setPhoneNumber] = useState('')
  const [gpaValue, setGpaValue] = useState('')
  const [languageProficiencyText, setLanguageProficiencyText] = useState('')
  const [summaryText, setSummaryText] = useState('')
  const [vneidAddress, setVneidAddress] = useState('')
  const [emergencyPhone, setEmergencyPhone] = useState('')
  const [certificates, setCertificates] = useState('')
  const [socialLinks, setSocialLinks] = useState('')
  const [editPrefilled, setEditPrefilled] = useState(false)
  const [agreed, setAgreed] = useState(false)
  const [formErr, setFormErr] = useState<Record<string, string>>({})
  const [fillingKeys, setFillingKeys] = useState<Record<string, boolean>>({})
  const fillTimersRef = useRef<number[]>([])

  // Snapshot which fields were already populated before opening so we only ask for missing ones
  const [initialHas, setInitialHas] = useState<Record<string, boolean>>({})

  useEffect(() => () => {
    fillTimersRef.current.forEach((id) => window.clearInterval(id))
  }, [])

  const animateFill = (key: string, fullText: string, setter: (v: string) => void) => {
    if (!fullText) return
    setFillingKeys((prev) => ({ ...prev, [key]: true }))
    let cursor = 0
    const step = Math.max(1, Math.ceil(fullText.length / 16))
    const timer = window.setInterval(() => {
      cursor = Math.min(fullText.length, cursor + step)
      setter(fullText.slice(0, cursor))
      if (cursor >= fullText.length) {
        window.clearInterval(timer)
        window.setTimeout(() => {
          setFillingKeys((prev) => ({ ...prev, [key]: false }))
        }, 220)
      }
    }, 18)
    fillTimersRef.current.push(timer)
  }

  useEffect(() => {
    if (!open || !profile) return
    const extra = loadOjtExtra(profile.studentCode)
    const pPhone = (profile.phoneNumber ?? '').trim()
    const pGpa = profile.gpaValue != null ? String(profile.gpaValue) : ''
    const pLang = (profile.languageProficiencyText ?? '').trim()
    const pSum = (profile.summaryText ?? '').trim()

    setPhoneNumber(pPhone)
    setGpaValue(pGpa)
    setLanguageProficiencyText(pLang)
    setSummaryText(pSum)
    setVneidAddress(extra.vneidAddress.trim())
    setEmergencyPhone(extra.emergencyPhone.trim())
    setCertificates(extra.certificates.trim())
    setSocialLinks(extra.socialLinks.trim())
    setEditPrefilled(false)
    setAgreed(false)
    setFormErr({})

    setInitialHas({
      phoneNumber: Boolean(pPhone),
      gpaValue: Boolean(pGpa),
      languageProficiencyText: Boolean(pLang),
      summaryText: Boolean(pSum),
      vneidAddress: Boolean(extra.vneidAddress.trim()),
      emergencyPhone: Boolean(extra.emergencyPhone.trim()),
      certificates: Boolean(extra.certificates.trim()),
      socialLinks: Boolean(extra.socialLinks.trim()),
    })
  }, [open, profile])

  const submitAct = useAct(async () => {
    // 1. Persist any updated/filled StudentProfile fields to backend
    const parsedGpa = gpaValue.trim() ? Number(gpaValue) : undefined
    await put('/students/me/profile', {
      majorId: profile?.major?.majorId,
      gpaValue: parsedGpa,
      languageProficiencyText: languageProficiencyText.trim() || undefined,
      phoneNumber: phoneNumber.trim() || undefined,
      summaryText: summaryText.trim() || undefined,
    })
    // 2. Persist extended P.QHDN fields locally for future applications
    if (profile?.studentCode) {
      localStorage.setItem(`smartojt_ojt_form_extra_${profile.studentCode}`, JSON.stringify({
        vneidAddress: vneidAddress.trim(),
        emergencyPhone: emergencyPhone.trim(),
        certificates: certificates.trim(),
        socialLinks: socialLinks.trim(),
      }))
    }
    // 3. Submit application
    return await post<any>(`/job-postings/${posting.postingId}/applications`, { cvId })
  }, {
    ok: tr('Đã nộp đơn ứng tuyển thành công', 'Application submitted successfully'),
    invalidate: [['my-apps'], ['profile'], ['job', String(posting.postingId)]],
    onDone: (r) => onSubmitted(r.applicationId),
  })

  const handleConfirmSubmit = () => {
    const errs: Record<string, string> = {}
    const phoneRe = /^(0|\+84)\d{8,10}$/
    if (!phoneNumber.trim()) errs.phoneNumber = tr('Vui lòng nhập số điện thoại', 'Phone number is required')
    else if (!phoneRe.test(phoneNumber.trim())) errs.phoneNumber = tr('SĐT không hợp lệ (VD: 0912345678)', 'Invalid phone number')

    if (!gpaValue.trim()) errs.gpaValue = tr('Vui lòng nhập điểm GPA', 'GPA is required')
    else if (Number.isNaN(Number(gpaValue)) || Number(gpaValue) < 0 || Number(gpaValue) > 4) errs.gpaValue = tr('GPA trong hệ thống theo thang 0–4', 'GPA must be between 0 and 4')

    if (!languageProficiencyText.trim()) errs.languageProficiencyText = tr('Vui lòng nhập trình độ ngoại ngữ', 'Language proficiency is required')
    if (!summaryText.trim()) errs.summaryText = tr('Vui lòng nhập giới thiệu ngắn về bản thân', 'Short bio is required')
    if (!vneidAddress.trim()) errs.vneidAddress = tr('Vui lòng nhập nơi ở hiện tại theo VNeID', 'VNeID address is required')
    if (!emergencyPhone.trim()) errs.emergencyPhone = tr('Vui lòng nhập SĐT người thân khẩn cấp', 'Emergency phone is required')
    else if (!phoneRe.test(emergencyPhone.trim())) errs.emergencyPhone = tr('SĐT khẩn cấp không hợp lệ', 'Invalid emergency phone')
    if (!certificates.trim()) errs.certificates = tr('Nhập tên chứng chỉ hoặc ghi N/A nếu chưa có', 'Enter certificates or N/A')
    if (!socialLinks.trim()) errs.socialLinks = tr('Vui lòng nhập link GitHub / LinkedIn / Facebook', 'Social/portfolio link is required')
    if (!agreed) errs.agreed = tr('Bạn cần xác nhận thông tin trước khi nộp đơn', 'Please confirm the information before submitting')

    setFormErr(errs)
    if (Object.keys(errs).length > 0) return
    submitAct.mutate()
  }

  const missingKeys = Object.entries(initialHas).filter(([, has]) => !has).map(([k]) => k)
  const prefilledKeys = Object.entries(initialHas).filter(([, has]) => has).map(([k]) => k)
  const aiSuggestions = buildAiCvSuggestions(profile, selectedCv, posting)

  const fieldStateMap: Record<string, { val: string; set: (v: string) => void }> = {
    phoneNumber: { val: phoneNumber, set: setPhoneNumber },
    gpaValue: { val: gpaValue, set: setGpaValue },
    languageProficiencyText: { val: languageProficiencyText, set: setLanguageProficiencyText },
    vneidAddress: { val: vneidAddress, set: setVneidAddress },
    emergencyPhone: { val: emergencyPhone, set: setEmergencyPhone },
    socialLinks: { val: socialLinks, set: setSocialLinks },
    certificates: { val: certificates, set: setCertificates },
    summaryText: { val: summaryText, set: setSummaryText },
  }

  const acceptSuggestion = (key: string) => {
    const target = aiSuggestions[key]
    const entry = fieldStateMap[key]
    if (!target || !entry) return
    animateFill(key, target, entry.set)
  }

  const acceptAllMissingSuggestions = () => {
    missingKeys.forEach((k, i) => {
      const entry = fieldStateMap[k]
      const target = aiSuggestions[k]
      if (entry && !entry.val && target) {
        window.setTimeout(() => animateFill(k, target, entry.set), i * 90)
      }
    })
  }

  const hasEmptyMissingSuggestion = missingKeys.some((k) => !fieldStateMap[k]?.val && Boolean(aiSuggestions[k]))

  const renderFieldInput = (key: string, idx?: number) => {
    const prefix = idx != null ? `${idx}. ` : ''
    const sug = aiSuggestions[key]
    const isFilling = Boolean(fillingKeys[key])
    switch (key) {
      case 'phoneNumber':
        return (
          <Field key={key} label={`${prefix}${tr('Số điện thoại liên hệ', 'Phone Number')}`} required error={formErr.phoneNumber} hint={tr('Kiểm tra kỹ SĐT để doanh nghiệp liên hệ phỏng vấn', 'Verify carefully so recruiters can contact you')}>
            <GhostInput value={phoneNumber} onChange={(v) => v === sug ? acceptSuggestion(key) : setPhoneNumber(v)} suggestion={sug} isFilling={isFilling} placeholder="0383371859" />
          </Field>
        )
      case 'gpaValue':
        return (
          <Field key={key} label={`${prefix}${tr('Điểm GPA tích lũy (thang 4)', 'Cumulative GPA (4.0 scale)')}`} required error={formErr.gpaValue}>
            <GhostInput type="number" step="0.01" min="0" max="4" value={gpaValue} onChange={(v) => v === sug ? acceptSuggestion(key) : setGpaValue(v)} suggestion={sug} isFilling={isFilling} placeholder="3.45" />
          </Field>
        )
      case 'languageProficiencyText':
        return (
          <Field key={key} label={`${prefix}${tr('Trình độ ngoại ngữ', 'Language Proficiency')}`} required error={formErr.languageProficiencyText} hint={tr('VD: IELTS 6.0, TOEIC 650 hoặc B2 (CEFR)', 'e.g. IELTS 6.0, TOEIC 650, or B2 (CEFR)')}>
            <GhostInput value={languageProficiencyText} onChange={(v) => v === sug ? acceptSuggestion(key) : setLanguageProficiencyText(v)} suggestion={sug} isFilling={isFilling} placeholder={tr('VD: English Intermediate (IELTS 6.0), Japanese N4', 'e.g. English Intermediate (IELTS 6.0)')} />
          </Field>
        )
      case 'vneidAddress':
        return (
          <Field key={key} label={`${prefix}${tr('Nơi ở hiện tại theo VNeID', 'Current Address (VNeID)')}`} required error={formErr.vneidAddress} hint={tr('Số nhà - Đường - Xã/Phường - Tỉnh/Thành phố', 'House no. - Street - Ward - Province/City')}>
            <GhostInput value={vneidAddress} onChange={(v) => v === sug ? acceptSuggestion(key) : setVneidAddress(v)} suggestion={sug} isFilling={isFilling} placeholder={tr('VD: 184 - 27/3 - Trại Lòn - Nhơn Ninh - Tây Ninh', 'e.g. 184 - Street - Ward - City')} />
          </Field>
        )
      case 'emergencyPhone':
        return (
          <Field key={key} label={`${prefix}${tr('SĐT người thân liên hệ khẩn cấp', 'Emergency Contact Phone')}`} required error={formErr.emergencyPhone}>
            <GhostInput value={emergencyPhone} onChange={(v) => v === sug ? acceptSuggestion(key) : setEmergencyPhone(v)} suggestion={sug} isFilling={isFilling} placeholder="0986914562" />
          </Field>
        )
      case 'socialLinks':
        return (
          <Field key={key} label={`${prefix}${tr('Link Facebook / LinkedIn / GitHub', 'Facebook / LinkedIn / GitHub Link')}`} required error={formErr.socialLinks}>
            <GhostInput value={socialLinks} onChange={(v) => v === sug ? acceptSuggestion(key) : setSocialLinks(v)} suggestion={sug} isFilling={isFilling} placeholder="https://github.com/username" />
          </Field>
        )
      case 'certificates':
        return (
          <Field key={key} label={`${prefix}${tr('Văn bằng / Chứng chỉ', 'Certificates / Diplomas')}`} required error={formErr.certificates} hint={tr('Mỗi chứng chỉ 1 dòng; ghi N/A nếu chưa có', 'One per line; enter N/A if none')}>
            <GhostTextarea rows={3} value={certificates} onChange={(v) => v === sug ? acceptSuggestion(key) : setCertificates(v)} suggestion={sug} isFilling={isFilling} placeholder={'- AI For Everyone, DeepLearning.AI\n- MOS / N/A'} />
          </Field>
        )
      case 'summaryText':
        return (
          <Field key={key} label={`${prefix}${tr('Giới thiệu ngắn về bản thân', 'Short Personal Bio')}`} required error={formErr.summaryText} hint={tr('Kỹ năng chuyên môn, định hướng vị trí, kinh nghiệm dự án...', 'Core skills, target role, project experience...')}>
            <GhostTextarea rows={3} value={summaryText} onChange={(v) => v === sug ? acceptSuggestion(key) : setSummaryText(v)} suggestion={sug} isFilling={isFilling} placeholder={tr('Sinh viên năm 3 ngành Kỹ thuật phần mềm, định hướng Backend...', 'Software Engineering student focusing on Backend...')} />
          </Field>
        )
      default:
        return null
    }
  }

  const systemFixedItems: [string, string][] = [
    [tr('Họ và tên', 'Full Name'), profile?.fullName ?? '—'],
    ['MSSV', profile?.studentCode ?? '—'],
    [tr('Chuyên ngành', 'Major'), profile?.major?.majorName ?? '—'],
    ['Email', profile?.email ?? '—'],
    [tr('Doanh nghiệp đăng ký', 'Target Company'), posting?.organizationName ?? '—'],
    [tr('Vị trí ứng tuyển', 'Target Position'), posting?.postingTitle ?? '—'],
    [tr('CV đính kèm', 'Attached CV'), cvFileName || '—'],
  ]

  const prefilledProfileItems: [string, string][] = [
    ...(initialHas.phoneNumber ? [[tr('Số điện thoại', 'Phone'), phoneNumber] as [string, string]] : []),
    ...(initialHas.gpaValue ? [[tr('Điểm GPA', 'GPA'), `${gpaValue} / 4.0`] as [string, string]] : []),
    ...(initialHas.languageProficiencyText ? [[tr('Ngoại ngữ', 'Languages'), languageProficiencyText] as [string, string]] : []),
    ...(initialHas.vneidAddress ? [[tr('Nơi ở (VNeID)', 'VNeID Address'), vneidAddress] as [string, string]] : []),
    ...(initialHas.emergencyPhone ? [[tr('SĐT khẩn cấp', 'Emergency Phone'), emergencyPhone] as [string, string]] : []),
    ...(initialHas.socialLinks ? [['GitHub / LinkedIn / FB', socialLinks] as [string, string]] : []),
    ...(initialHas.certificates ? [[tr('Văn bằng / Chứng chỉ', 'Certificates'), certificates] as [string, string]] : []),
    ...(initialHas.summaryText ? [[tr('Giới thiệu bản thân', 'Short Bio'), summaryText] as [string, string]] : []),
  ]

  const prefilledSummaryItems: [string, string][] = [...systemFixedItems, ...prefilledProfileItems]

  return (
    <Modal
      open={open}
      maxWidth={780}
      title={tr('Xác nhận hồ sơ ứng tuyển OJT', 'Confirm OJT Application Form')}
      onClose={onClose}
      footer={
        <>
          <Button variant="secondary" onClick={onClose}>{tr('Hủy', 'Cancel')}</Button>
          <Button icon="send" loading={submitAct.isPending} disabled={profileLoading} onClick={handleConfirmSubmit}>
            {tr('Xác nhận & Nộp đơn', 'Confirm & Submit')}
          </Button>
        </>
      }
    >
      {profileLoading ? (
        <Skeleton rows={3} />
      ) : (
        <div className="flex flex-col gap-gutter-md">
          {/* Section 1: System Pre-filled Information */}
          <div className="rounded-xl border border-border-warm bg-surface-canvas p-gutter-md flex flex-col gap-gutter-sm">
            <div className="flex items-center justify-between gap-2 pb-2 border-b border-border-hairline">
              <div className="flex items-center gap-2">
                <Icon name="verified" className="text-[18px] text-success" />
                <h4 className="font-headline text-label-lg text-on-surface">{tr('Thông tin đã tổng hợp sẵn từ hệ thống', 'System Pre-filled Information')}</h4>
                <Pill tone="success">{tr('Đọc & Xác nhận', 'Read & Confirm')}</Pill>
              </div>
              {prefilledKeys.length > 0 && (
                <button
                  type="button"
                  onClick={() => setEditPrefilled((v) => !v)}
                  className="inline-flex items-center gap-1 font-label text-label-sm text-primary hover:underline"
                >
                  <Icon name={editPrefilled ? 'check' : 'edit'} className="text-[15px]" />
                  {editPrefilled ? tr('Xong', 'Done') : tr('Chỉnh sửa thông tin sẵn', 'Edit pre-filled')}
                </button>
              )}
            </div>

            {!editPrefilled ? (
              <dl className="grid grid-cols-1 sm:grid-cols-2 gap-x-gutter-lg gap-y-2 text-body-sm">
                {prefilledSummaryItems.map(([label, val], idx) => (
                  <div key={label} className={`flex flex-col gap-0.5 ${label === tr('Giới thiệu bản thân', 'Short Bio') || label === tr('Văn bằng / Chứng chỉ', 'Certificates') ? 'sm:col-span-2' : ''}`}>
                    <dt className="font-label text-label-sm uppercase text-on-surface-muted">{idx + 1}. {label}</dt>
                    <dd className="text-on-surface font-body whitespace-pre-line break-words">{val}</dd>
                  </div>
                ))}
              </dl>
            ) : (
              <div className="flex flex-col gap-gutter-md">
                <dl className="grid grid-cols-1 sm:grid-cols-2 gap-x-gutter-lg gap-y-2 text-body-sm pb-gutter-sm border-b border-border-hairline">
                  {systemFixedItems.map(([label, val], idx) => (
                    <div key={label} className="flex flex-col gap-0.5">
                      <dt className="font-label text-label-sm uppercase text-on-surface-muted">{idx + 1}. {label}</dt>
                      <dd className="text-on-surface font-body whitespace-pre-line break-words">{val}</dd>
                    </div>
                  ))}
                </dl>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-gutter-md">
                  {prefilledKeys.map((k, idx) => (
                    <div key={k} className={k === 'summaryText' || k === 'certificates' || k === 'vneidAddress' ? 'sm:col-span-2' : ''}>
                      {renderFieldInput(k, systemFixedItems.length + idx + 1)}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Section 2: Missing Fields Only */}
          <div className="rounded-xl border border-border-warm bg-surface p-gutter-md flex flex-col gap-gutter-sm">
            <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-border-hairline">
              <div className="flex flex-wrap items-center gap-2">
                <Icon name={missingKeys.length > 0 ? 'edit_note' : 'task_alt'} className={`text-[18px] ${missingKeys.length > 0 ? 'text-primary' : 'text-success'}`} />
                <h4 className="font-headline text-label-lg text-on-surface">
                  {missingKeys.length > 0
                    ? tr(`Thông tin còn thiếu cần bổ sung (${missingKeys.length} mục)`, `Missing Information (${missingKeys.length} fields)`)
                    : tr('Hồ sơ ứng tuyển đã đầy đủ', 'Application Profile Complete')}
                </h4>
                {missingKeys.length > 0 && <Pill tone="warning">{tr('Cần bổ sung', 'Required')}</Pill>}
              </div>
              {missingKeys.length > 0 && hasEmptyMissingSuggestion && (
                <button
                  type="button"
                  onClick={acceptAllMissingSuggestions}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-primary-peach border border-primary-border text-primary font-label text-label-sm hover:bg-primary-tint transition-colors"
                >
                  <Icon name="auto_awesome" className="text-[14px]" />
                  {tr('AI nhận diện CV và gợi ý', 'AI Detect CV & Suggest')}
                </button>
              )}
            </div>
            {missingKeys.length > 0 && (
              <p className="text-label-sm text-on-surface-muted flex items-center gap-1.5">
                <Icon name="auto_awesome" className="text-[14px] text-primary shrink-0" />
                {tr(
                  'AI đã đọc CV và gợi ý mờ sẵn trong ô nhập. Nhấn phím Tab tại ô đó (hoặc nút Tab ↹) để điền nhanh.',
                  'AI pre-parsed your CV into ghost text. Press Tab in any field (or click Tab ↹) to accept.'
                )}
              </p>
            )}

            {missingKeys.length === 0 ? (
              <p className="text-body-sm text-on-surface-secondary">
                {tr(
                  'Tất cả trường dữ liệu theo biểu mẫu P.QHDN đã được tổng hợp đầy đủ từ hồ sơ của bạn. Bạn không cần nhập lại thông tin nào.',
                  'All required P.QHDN fields have been pre-filled from your profile. No additional input is needed.'
                )}
              </p>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-gutter-md">
                {missingKeys.map((k, idx) => (
                  <div key={k} className={k === 'summaryText' || k === 'certificates' || k === 'vneidAddress' ? 'sm:col-span-2' : ''}>
                    {renderFieldInput(k, prefilledSummaryItems.length + idx + 1)}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Section 3: Confirmation Checkbox */}
          <label className="flex items-start gap-2.5 cursor-pointer select-none rounded-lg border border-border-hairline bg-surface-subtle px-gutter-md py-2.5">
            <input
              type="checkbox"
              checked={agreed}
              onChange={(e) => { setAgreed(e.target.checked); if (e.target.checked) setFormErr((prev) => ({ ...prev, agreed: '' })) }}
              className="mt-1 h-4 w-4 rounded border-border-steel accent-primary"
            />
            <span className="text-body-sm text-on-surface-body">
              {tr(
                'Tôi xác nhận toàn bộ thông tin trên là chính xác, thống nhất thông tin liên lạc với Nhà trường và đồng ý gửi hồ sơ ứng tuyển này đến doanh nghiệp.',
                'I confirm all information above is accurate and agree to submit this application to the company and OJT office.'
              )}
            </span>
          </label>
          {formErr.agreed && <p className="text-label-sm text-danger -mt-2">{formErr.agreed}</p>}
        </div>
      )}
    </Modal>
  )
}

/* ================= SCR-08 Đơn của tôi ================= */
const APP_TABS: [string, string, string][] = [
  ['', 'Tất cả', 'All'],
  ['SUBMITTED,UNDER_REVIEW,SHORTLISTED', 'Đang xử lý', 'In Progress'],
  ['INTERVIEW_SCHEDULED', 'Phỏng vấn', 'Interview'],
  ['OFFERED,ACCEPTED', 'Đã đạt', 'Passed / Offered'],
  ['REJECTED,WITHDRAWN', 'Từ chối / Đã rút', 'Rejected / Withdrawn'],
]
export function ApplicationsPage() {
  const { tr } = useI18n()
  const [page, setPage] = useState(1); const [status, setStatus] = useState('')
  const q = useQuery({ queryKey: ['my-apps', page, status], queryFn: () => get<Paged<AppRow>>('/students/me/applications', { page, pageSize: 10, status: status || undefined }) })
  return <>
    <PageHeader title={tr('Đơn ứng tuyển của tôi', 'My Applications')} subtitle={tr('Theo dõi tiến độ xử lý hồ sơ tại các doanh nghiệp tiếp nhận.', 'Track your application progress across partner companies.')}
      action={<Link to="/student/jobs"><Button icon="add">{tr('Ứng tuyển vị trí', 'Apply for a position')}</Button></Link>} />
    <div role="tablist" aria-label={tr('Lọc theo trạng thái đơn', 'Filter by status')} className="flex flex-wrap items-center gap-gutter-sm">
      {APP_TABS.map(([v, viLabel, enLabel]) => (
        <button key={v} type="button" role="tab" aria-selected={status === v} onClick={() => { setStatus(v); setPage(1) }}
          className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors duration-state-change ${status === v ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>{tr(viLabel, enLabel)}</button>))}
    </div>
    <section aria-label={tr('Danh sách đơn ứng tuyển', 'Application list')} className="bg-surface border border-border-warm rounded-md overflow-hidden shadow-[0_1px_2px_rgba(16,24,40,0.04)]">
      <Async q={q}>{(d) => {
        const allowed = status ? new Set(status.split(',')) : null
        const rows = allowed ? d.items.filter((a) => allowed.has(a.applicationStatus)) : d.items
        return rows.length === 0 ? <Empty text={tr('Chưa có đơn nào', 'No applications yet')} /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead className="bg-surface-subtle border-b border-border-hairline"><tr>
                {[tr('Vị trí & Doanh nghiệp', 'Position & Company'), tr('CV đã nộp', 'Submitted CV'), 'AI Match', tr('Trạng thái', 'Status'), tr('Ngày nộp', 'Submitted'), tr('Thao tác', 'Actions')].map((h, i) => <th key={h} scope="col" className={`px-3.5 py-3 font-label text-label-sm uppercase text-on-surface-muted whitespace-nowrap ${i === 5 ? 'text-right' : ''}`}>{h}</th>)}
              </tr></thead>
              <tbody className="divide-y divide-border-hairline">{rows.map((a) => (
                <tr key={a.applicationId} className="hover:bg-surface-canvas transition-colors duration-state-change">
                  <td className="px-3.5 py-3.5 max-w-[290px]"><div className="flex flex-col"><span className="font-label text-label-lg text-on-surface truncate">{a.postingTitle}</span><span className="font-body text-body-md text-on-surface-secondary truncate">{a.organizationName}</span></div></td>
                  <td className="px-3.5 py-3.5 font-mono text-mono-sm text-on-surface-secondary max-w-[150px] truncate" title={a.cvFileName}>{a.cvFileName ?? '—'}</td>
                  <td className="px-3.5 py-3.5 font-mono text-mono-sm tabular-nums whitespace-nowrap">{a.matchingScore != null ? <span className="inline-flex items-center px-2.5 py-0.5 rounded-full bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-sm">{a.matchingScore} / 100</span> : <span className="text-on-surface-muted">—</span>}</td>
                  <td className="px-3.5 py-3.5"><StatusBadge status={a.applicationStatus} /></td>
                  <td className="px-3.5 py-3.5 font-body text-body-md text-on-surface-muted tabular-nums whitespace-nowrap">{fmtDate(a.submittedAt)}</td>
                  <td className="px-3.5 py-3.5 text-right"><Link to={`/student/applications/${a.applicationId}`} className="inline-flex items-center justify-center h-9 px-3 rounded bg-surface border border-border-steel text-on-surface-body font-label text-label-md hover:bg-surface-subtle whitespace-nowrap">{tr('Xem chi tiết', 'View details')}</Link></td>
                </tr>))}</tbody>
            </table>
          </div>)
      }}</Async>
    </section>
    {q.data && <Pagination page={q.data.page} totalPages={q.data.totalPages} onChange={setPage} />}
  </>
}

/* ================= SCR-09 Chi tiết đơn (timeline) ================= */
export function ApplicationDetailPage() {
  const { lang, tr } = useI18n()
  const { applicationId } = useParams()
  const q = useQuery({ queryKey: ['timeline', applicationId], queryFn: () => get<any>(`/applications/${applicationId}/timeline`) })
  const detailQ = useQuery({ queryKey: ['app-detail', applicationId], queryFn: () => get<any>(`/applications/${applicationId}`) })
  const profQ = useQuery({ queryKey: ['profile'], queryFn: () => get<any>('/students/me/profile') })
  const [wd, setWd] = useState(false)
  const withdraw = useAct(() => post(`/applications/${applicationId}/withdraw`, { reason: tr('Sinh viên chủ động rút đơn', 'Withdrawn by student') }), { ok: tr('Đã rút đơn', 'Application withdrawn'), invalidate: [['timeline', applicationId!], ['app-detail', applicationId!], ['my-apps']], onDone: () => setWd(false) })
  const cardShadow = 'shadow-[0_1px_2px_rgba(16,24,40,0.04),0_8px_24px_-6px_rgba(16,24,40,0.06)]'
  return <Async q={q}>{(t) => {
    const evs: any[] = t.events ?? []
    const next = (t.interviews ?? []).find((i: any) => ['PROPOSED', 'CONFIRMED'].includes(i.interviewStatus))
    const detail = detailQ.data
    const prof = profQ.data
    const studentCode = prof?.studentCode ?? detail?.student?.studentCode
    const extra = loadOjtExtra(studentCode)
    const cvUrl: string | undefined = detail?.cv?.signedUrl
    const cvName: string | undefined = detail?.cv?.originalFileName

    const submittedFormItems: [string, string][] = [
      [tr('Họ và tên', 'Full Name'), prof?.fullName ?? detail?.student?.fullName ?? '—'],
      ['MSSV', studentCode ?? '—'],
      [tr('Chuyên ngành', 'Major'), prof?.major?.majorName ?? '—'],
      ['Email', prof?.email ?? '—'],
      [tr('Doanh nghiệp đăng ký', 'Target Company'), t.organizationName ?? detail?.posting?.organizationName ?? '—'],
      [tr('Vị trí ứng tuyển', 'Target Position'), t.postingTitle ?? detail?.posting?.postingTitle ?? '—'],
      [tr('CV đính kèm', 'Attached CV'), cvName ?? '—'],
      [tr('Số điện thoại', 'Phone'), prof?.phoneNumber || '—'],
      [tr('Điểm GPA', 'GPA'), (prof?.gpaValue ?? detail?.student?.gpaValue) != null ? `${prof?.gpaValue ?? detail?.student?.gpaValue} / 4.0` : '—'],
      [tr('Trình độ ngoại ngữ', 'Languages'), prof?.languageProficiencyText ?? detail?.student?.languageProficiencyText ?? '—'],
      [tr('Nơi ở hiện tại (VNeID)', 'VNeID Address'), extra.vneidAddress || '—'],
      [tr('SĐT người thân khẩn cấp', 'Emergency Phone'), extra.emergencyPhone || '—'],
      ['Facebook / LinkedIn / GitHub', extra.socialLinks || '—'],
      [tr('Văn bằng / Chứng chỉ', 'Certificates'), extra.certificates || '—'],
      [tr('Giới thiệu ngắn về bản thân', 'Short Bio'), prof?.summaryText ?? detail?.student?.summaryText ?? '—'],
    ]

    return (
      <>
        <div><Link to="/student/applications" className="inline-flex items-center gap-1.5 font-label text-label-md text-on-surface-secondary hover:text-primary transition-colors duration-state-change"><Icon name="arrow_back" className="text-[18px]" />{tr('Quay lại danh sách đơn ứng tuyển', 'Back to applications')}</Link></div>
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-stretch">
          {/* Row 1 Left: Header + 15-field Submitted Form */}
          <div className="lg:col-span-6 flex flex-col gap-gutter-lg h-full">
            <section aria-label={tr('Thông tin đơn ứng tuyển', 'Application information')} className={`bg-surface border border-border-warm rounded-xl p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
              <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-gutter-sm">
                <div className="flex items-start gap-gutter-md">
                  <OrgAvatar name={t.organizationName ?? t.postingTitle ?? '?'} size="lg" />
                  <div>
                    <h1 className="font-headline text-headline-lg text-on-surface">{t.postingTitle ?? `${tr('Đơn', 'Application')} #${t.applicationId}`}</h1>
                    <p className="font-body text-body-md text-on-surface-secondary mt-gutter-xs">{t.organizationName ? `${t.organizationName} · ` : ''}{tr('Mã đơn', 'Application ID')} <span className="font-mono text-mono-sm text-on-surface">#{t.applicationId}</span></p>
                  </div>
                </div>
                <div className="self-start"><StatusBadge status={t.applicationStatus} /></div>
              </div>
            </section>

            <section aria-label={tr('Hồ sơ dữ liệu đã điền', 'Submitted Application Form')} className={`flex-1 bg-surface border border-border-warm rounded-xl p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
              <div className="flex items-center justify-between gap-2 pb-gutter-sm border-b border-border-hairline">
                <div className="flex items-center gap-2">
                  <Icon name="assignment_turned_in" className="text-[20px] text-primary" />
                  <h2 className="font-headline text-headline-sm text-on-surface">{tr('Thông tin hồ sơ đã nộp', 'Submitted Application Data')}</h2>
                </div>
                <Pill tone="success">{tr('15 mục đầy đủ', '15 fields')}</Pill>
              </div>
              {(detailQ.isLoading || profQ.isLoading) ? (
                <Skeleton rows={3} />
              ) : (
                <dl className="grid grid-cols-1 sm:grid-cols-2 gap-x-gutter-lg gap-y-3.5 text-body-sm">
                  {submittedFormItems.map(([label, val], idx) => {
                    const fullSpan = idx >= 10 && (label === tr('Nơi ở hiện tại (VNeID)', 'VNeID Address') || label === tr('Văn bằng / Chứng chỉ', 'Certificates') || label === tr('Giới thiệu ngắn về bản thân', 'Short Bio'))
                    return (
                      <div key={label} className={`flex flex-col gap-0.5 ${fullSpan ? 'sm:col-span-2' : ''}`}>
                        <dt className="font-bold text-[13px] uppercase tracking-wide text-on-surface">{idx + 1}. {label}</dt>
                        <dd className="font-body font-normal text-body-md text-on-surface-secondary leading-snug whitespace-pre-line break-words">{val}</dd>
                      </div>
                    )
                  })}
                </dl>
              )}
            </section>
          </div>

          {/* Row 1 Right: Submitted CV PDF */}
          <div className="lg:col-span-6 flex flex-col h-full">
            <section aria-label={tr('CV đã nộp (PDF)', 'Submitted CV (PDF)')} className={`flex-1 bg-surface border border-border-warm rounded-xl p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md h-full`}>
              <div className="flex items-center justify-between gap-2 pb-gutter-sm border-b border-border-hairline shrink-0">
                <div className="flex items-center gap-2 min-w-0">
                  <Icon name="picture_as_pdf" className="text-[20px] text-primary shrink-0" />
                  <div className="min-w-0">
                    <h2 className="font-headline text-headline-sm text-on-surface">{tr('CV đã nộp (.pdf)', 'Submitted CV (.pdf)')}</h2>
                    {cvName && <p className="font-mono text-mono-sm text-on-surface-muted truncate">{cvName}</p>}
                  </div>
                </div>
                {cvUrl && (
                  <a href={cvUrl} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 h-8 px-2.5 rounded border border-border-steel bg-surface text-on-surface-body font-label text-label-sm hover:bg-surface-subtle shrink-0 whitespace-nowrap">
                    <Icon name="open_in_new" className="text-[15px]" />{tr('Mở tab mới', 'Open')}
                  </a>
                )}
              </div>
              {detailQ.isLoading ? (
                <Skeleton rows={4} />
              ) : cvUrl ? (
                <div className="flex-1 w-full min-h-[620px] rounded-lg border border-border-hairline overflow-hidden bg-surface-subtle">
                  <iframe title={cvName ?? 'Submitted CV'} src={`${cvUrl}#view=FitH&navpanes=0`} className="w-full h-full border-0" />
                </div>
              ) : (
                <Empty icon="picture_as_pdf" text={tr('Không tải được bản xem trước CV', 'Could not load CV preview')} />
              )}
            </section>
          </div>

          {/* Row 2 Left: Status Timeline */}
          <div className="lg:col-span-6 flex flex-col h-full">
            <section aria-label={tr('Dòng thời gian trạng thái', 'Status timeline')} className={`flex-1 bg-surface border border-border-warm rounded-xl p-gutter-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col gap-gutter-lg h-full`}>
              <h2 className="font-headline text-headline-sm text-on-surface">{tr('Dòng thời gian trạng thái', 'Status timeline')}</h2>
              <ol className="flex flex-col gap-gutter-md">
                {evs.map((e, i) => {
                  const last = i === evs.length - 1
                  const isSubmitted = e.toStatus === 'SUBMITTED'
                  const iconWrapCls = isSubmitted || !last
                    ? 'bg-success-bg border-success-border text-success'
                    : 'bg-primary-tint border-primary-border text-on-primary-tint'
                  const textCls = isSubmitted
                    ? 'text-success'
                    : last ? 'text-primary' : 'text-on-surface'
                  const timeCls = isSubmitted
                    ? 'text-success'
                    : last ? 'text-primary' : 'text-on-surface-muted'
                  return (
                    <li key={i} className="flex items-start gap-gutter-md">
                      <span className={`inline-flex items-center justify-center w-8 h-8 rounded-full border shrink-0 ${iconWrapCls}`}><Icon name={isSubmitted ? 'check_circle' : last ? 'schedule' : 'check'} className="text-[16px]" /></span>
                      <div className={`flex-1 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-xs ${last ? '' : 'pb-gutter-md border-b border-border-hairline'}`}>
                        <div>
                          <p className={`font-label text-label-lg ${textCls}`}>{vi(e.toStatus, lang)} ({e.toStatus})</p>
                          {e.changeReason && <p className="font-body text-body-md text-on-surface-muted">{e.changeReason}</p>}
                        </div>
                        <span className={`font-body text-body-md tabular-nums shrink-0 ${timeCls}`}>{fmtDateTime(e.changedAt)}</span>
                      </div>
                    </li>)
                })}
              </ol>
            </section>
          </div>

          {/* Row 2 Right: Actions / Interview / Offer */}
          <aside aria-label={tr('Thao tác tiếp theo', 'Next steps')} className="lg:col-span-6 flex flex-col gap-gutter-lg h-full">
            {next && (
              <section className={`bg-surface border border-border-warm rounded-lg p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
                <h2 className="font-headline text-headline-sm text-on-surface">{tr('Lịch phỏng vấn sắp tới', 'Upcoming interview')}</h2>
                <div className="bg-primary-tint border border-primary-border rounded-md p-gutter-md flex flex-col gap-gutter-xs">
                  <span className="font-label text-label-lg text-on-primary-tint tabular-nums">{fmtDateTime(next.startsAt)} – {fmtDateTime(next.endsAt)}</span>
                  <StatusBadge status={next.interviewStatus} />
                </div>
                <Link to="/student/interviews"><Button full icon="event_available">{tr('Xem lịch & Xác nhận', 'View & Confirm')}</Button></Link>
              </section>)}
            {t.offer && (
              <section className={`bg-surface border border-border-warm rounded-lg p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
                <div className="flex items-center justify-between gap-gutter-sm"><h2 className="font-headline text-headline-sm text-on-surface">Offer</h2><StatusBadge status={t.offer.offerStatus} /></div>
                <Link to="/student/offers"><Button full variant="secondary">{tr('Xem Offer', 'View Offer')}</Button></Link>
              </section>)}
            {['SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED'].includes(t.applicationStatus) && (
              <section className="flex-1 bg-surface border border-border-warm rounded-xl p-gutter-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] flex flex-col justify-between gap-gutter-md h-full">
                <div className="flex flex-col gap-gutter-sm">
                  <h2 className="font-headline text-headline-sm text-on-surface">{tr('Quản lý đơn ứng tuyển', 'Manage application')}</h2>
                  <p className="font-body text-body-md text-on-surface-muted text-pretty">{tr('Bạn có thể rút đơn trước khi doanh nghiệp gửi lời mời Offer chính thức.', 'You can withdraw your application before receiving a formal Offer.')}</p>
                </div>
                <Button variant="danger" full icon="cancel" onClick={() => setWd(true)}>{tr('Rút đơn ứng tuyển', 'Withdraw application')}</Button>
              </section>)}
          </aside>
        </div>
        <Modal open={wd} title={tr('Rút đơn ứng tuyển', 'Withdraw Application')} onClose={() => setWd(false)} footer={<><Button variant="secondary" onClick={() => setWd(false)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" loading={withdraw.isPending} onClick={() => withdraw.mutate()}>{tr('Rút đơn', 'Withdraw')}</Button></>}>{tr('Bạn chắc chắn muốn rút đơn này?', 'Are you sure you want to withdraw this application?')}</Modal>
      </>)
  }}</Async>
}

/* ---- Tab chuyển Phỏng vấn / Offer (SCR-10, SCR-11) ---- */
function InterviewOfferTabs({ active, interviews, offers }: { active: 'interviews' | 'offers'; interviews?: number; offers?: number }) {
  const { tr } = useI18n()
  const tab = (to: string, id: string, label: string, n?: number) => (
    <Link to={to} role="tab" aria-selected={active === id}
      className={`px-3.5 py-1.5 rounded-full font-label text-label-md whitespace-nowrap transition-colors duration-state-change ${active === id ? 'bg-primary-tint border border-primary-border text-on-primary-tint' : 'border border-transparent text-on-surface-secondary hover:text-on-surface'}`}>
      {label}{n !== undefined ? ` (${n})` : ''}
    </Link>
  )
  return (
    <div role="tablist" aria-label={tr('Chuyển giữa Phỏng vấn và Offer', 'Switch between Interviews and Offers')} className="inline-flex items-center gap-gutter-xs p-1 rounded-full bg-surface border border-border-warm self-start sm:self-center">
      {tab('/student/interviews', 'interviews', tr('Lịch phỏng vấn', 'Interviews'), interviews)}{tab('/student/offers', 'offers', tr('Lời mời Offer', 'Offers'), offers)}
    </div>
  )
}
const fmtRange = (a: string, b: string, lang: 'vi' | 'en' = 'vi') => `${fmtDateTime(a)} – ${new Date(b).toLocaleTimeString(lang === 'en' ? 'en-US' : 'vi-VN', { hour: '2-digit', minute: '2-digit' })}`

/* ================= SCR-10 Phỏng vấn + đổi ca AI ================= */
function startOfWeekMon(d: Date) {
  const res = new Date(d.getFullYear(), d.getMonth(), d.getDate())
  const day = (res.getDay() + 6) % 7 // Mon = 0 .. Sun = 6
  res.setDate(res.getDate() - day)
  return res
}
function addDays(d: Date, n: number) {
  const res = new Date(d)
  res.setDate(res.getDate() + n)
  return res
}
function isSameDay(a: Date, b: Date) {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate()
}
function fmtDdMm(d: Date) {
  return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}`
}
function fmtHhMm(iso: string) {
  const d = new Date(iso)
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

export function InterviewsPage() {
  const { lang, tr } = useI18n()
  const q = useQuery({ queryKey: ['my-interviews'], queryFn: () => get<InterviewRow[] | Paged<InterviewRow>>('/interviews') })
  const appsQ = useQuery({ queryKey: ['my-apps', 1, ''], queryFn: () => get<Paged<AppRow>>('/students/me/applications', { page: 1, pageSize: 50 }) })
  const offersQ = useQuery({ queryKey: ['my-offers'], queryFn: () => get<OfferRow[] | Paged<OfferRow>>('/students/me/offers') })
  const [weekStart, setWeekStart] = useState<Date>(() => startOfWeekMon(new Date()))
  const [rs, setRs] = useState<InterviewRow | null>(null)
  const [text, setText] = useState('')
  const [sug, setSug] = useState<any>(null)
  const [slot, setSlot] = useState<number | null>(null)
  const confirm = useAct((id: number) => post(`/interviews/${id}/confirm`), { ok: tr('Đã xác nhận ca phỏng vấn', 'Interview slot confirmed'), invalidate: [['my-interviews'], ['my-apps']] })
  const ask = useAct((interviewId: number) => post<any>('/ai/reschedule-suggestions', { interviewId, availabilityText: text }), { onDone: (r) => { setSug(r); setSlot(r?.suggestions?.[0]?.itemOrder ?? null) } })
  const request = useAct(({ interviewId, reason }: { interviewId: number; reason: string }) => post(`/interviews/${interviewId}/reschedule-requests`, { reason }), { ok: tr('Đã gửi yêu cầu đổi ca', 'Reschedule request sent'), invalidate: [['my-interviews']], onDone: () => { setRs(null); setSug(null); setText(''); setSlot(null) } })
  const items = itemsOf(q.data ?? [])
  const orgByAppId = new Map<number, string>((appsQ.data?.items ?? []).map((a) => [a.applicationId, a.organizationName]))
  const cardShadow = 'shadow-[0_1px_2px_rgba(16,24,40,0.04),0_8px_24px_-6px_rgba(16,24,40,0.06)]'
  const chosen = sug?.suggestions?.find((x: any) => x.itemOrder === slot)

  const today = new Date()
  const weekDays = Array.from({ length: 7 }, (_, idx) => addDays(weekStart, idx))
  const dayNames = [tr('T2', 'Mon'), tr('T3', 'Tue'), tr('T4', 'Wed'), tr('T5', 'Thu'), tr('T6', 'Fri'), tr('T7', 'Sat'), tr('CN', 'Sun')]
  const weekEnd = weekDays[6]
  const dayHasItems = weekDays.map((d) => items.some((i) => isSameDay(new Date(i.startsAt), d)))
  const weekGridStyle = {
    gridTemplateColumns: ['68px', ...dayHasItems.map((has) => (has ? 'minmax(175px, 1.85fr)' : 'minmax(60px, 0.55fr)'))].join(' '),
  }
  const aiStudioRef = useRef<HTMLElement | null>(null)
  const proposedCount = items.filter((i) => i.interviewStatus === 'PROPOSED').length
  const confirmedCount = items.filter((i) => i.interviewStatus === 'CONFIRMED').length
  const activeTarget = rs ?? items.find((i) => i.interviewStatus === 'PROPOSED') ?? items.find((i) => i.interviewStatus === 'CONFIRMED') ?? null

  const selectForAi = (i: InterviewRow) => {
    setRs(i)
    setSug(null)
    setSlot(null)
    window.setTimeout(() => aiStudioRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }), 50)
  }

  const statusAccent = (st: string) => {
    if (st === 'COMPLETED') return 'border-t-[3px] border-t-success bg-surface'
    if (st === 'CONFIRMED') return 'border-t-[3px] border-t-fpt-blue bg-surface'
    if (st === 'PROPOSED') return 'border-t-[3px] border-t-warning bg-warning-bg/20'
    return 'border-t-[3px] border-t-border-steel bg-surface-subtle/70'
  }

  return <>
    <PageHeader title={tr('Lịch phỏng vấn & AI gợi ý đổi ca', 'Interviews & AI Reschedule')} subtitle={tr('Xác nhận lịch hẹn với doanh nghiệp hoặc chọn khung giờ thay thế không trùng lịch học.', 'Confirm your interview schedule or choose an alternative slot with no conflicts.')}
      action={<InterviewOfferTabs active="interviews" interviews={q.data ? items.length : undefined} offers={offersQ.data ? itemsOf(offersQ.data).length : undefined} />} />

    <section aria-label={tr('Lịch phỏng vấn', 'Interview schedule')} className="min-h-[calc(100vh-210px)] flex flex-col gap-gutter-md">
      <Async q={q}>{() => items.length === 0 ? <Empty text={tr('Chưa có lịch phỏng vấn', 'No interviews scheduled')} icon="event" /> : (
        <div className="flex-1 flex flex-col gap-gutter-md">
          {/* Toolbar */}
          <div className={`bg-surface border border-border-warm rounded-none px-gutter-md py-2.5 ${cardShadow} flex flex-wrap items-center justify-between gap-gutter-sm`}>
            <div className="inline-flex items-center border border-border-steel bg-surface-canvas p-0.5">
              <button type="button" onClick={() => setWeekStart((w) => addDays(w, -7))} aria-label={tr('Tuần trước', 'Previous week')} className="w-8 h-8 inline-flex items-center justify-center hover:bg-surface-subtle text-on-surface-body"><Icon name="chevron_left" className="text-[18px]" /></button>
              <span className="px-3 font-label text-label-md text-on-surface tabular-nums whitespace-nowrap">
                {tr('Tuần', 'Week')} {fmtDdMm(weekStart)} – {fmtDdMm(weekEnd)}/{weekEnd.getFullYear()}
              </span>
              <button type="button" onClick={() => setWeekStart((w) => addDays(w, 7))} aria-label={tr('Tuần sau', 'Next week')} className="w-8 h-8 inline-flex items-center justify-center hover:bg-surface-subtle text-on-surface-body"><Icon name="chevron_right" className="text-[18px]" /></button>
            </div>
            <Button icon="auto_awesome" onClick={() => activeTarget ? selectForAi(activeTarget) : aiStudioRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })}>
              {tr('Gợi ý đổi lịch thông minh bằng AI', 'Smart AI Reschedule')}
            </Button>
          </div>

          <div className={`flex-1 bg-surface border border-border-warm rounded-none overflow-hidden flex flex-col ${cardShadow}`}>
            <div className="overflow-x-auto flex-1 flex flex-col">
              <div className="min-w-[920px] flex-1 flex flex-col">
                {/* Day headers */}
                <div className="grid border-b border-border-warm bg-surface-subtle/60" style={weekGridStyle}>
                  <div className="py-2.5 px-2 text-center border-r border-border-hairline flex items-center justify-center">
                    <span className="font-label text-[11px] uppercase text-on-surface-muted">{tr('Ca', 'Shift')}</span>
                  </div>
                  {weekDays.map((d, idx) => {
                    const isToday = isSameDay(d, today)
                    return (
                      <div key={idx} className={`py-2.5 px-2 text-center border-r last:border-r-0 border-border-hairline flex items-center justify-center gap-1.5 ${isToday ? 'bg-primary-peach/50' : ''}`}>
                        <span className={`font-label text-[11px] uppercase ${isToday ? 'text-primary font-bold' : 'text-on-surface-muted'}`}>{dayNames[idx]}</span>
                        <span className={`inline-flex items-center justify-center w-6 h-6 rounded-full font-headline text-label-sm tabular-nums ${isToday ? 'bg-primary text-white' : 'text-on-surface'}`}>
                          {d.getDate()}
                        </span>
                      </div>
                    )
                  })}
                </div>

                {/* 2 rows: Sáng (07:00–12:00) & Chiều (13:00–17:00) */}
                {([
                  { id: 'am', label: tr('Sáng', 'Morning'), sub: '07:00–12:00', match: (h: number) => h < 12 },
                  { id: 'pm', label: tr('Chiều', 'Afternoon'), sub: '13:00–17:00', match: (h: number) => h >= 12 },
                ] as const).map((shift) => (
                  <div key={shift.id} className="grid flex-1 border-b last:border-b-0 border-border-warm" style={weekGridStyle}>
                    <div className="p-2 border-r border-border-hairline bg-surface-subtle/40 flex flex-col items-center justify-center text-center">
                      <span className="font-headline text-label-md text-on-surface">{shift.label}</span>
                      <span className="font-mono text-[10px] text-on-surface-muted tabular-nums mt-0.5">{shift.sub}</span>
                    </div>
                    {weekDays.map((d, dayIdx) => {
                      const isToday = isSameDay(d, today)
                      const isWeekend = dayIdx >= 5
                      const dayItems = items
                        .filter((i) => isSameDay(new Date(i.startsAt), d) && shift.match(new Date(i.startsAt).getHours()))
                        .sort((a, b) => new Date(a.startsAt).getTime() - new Date(b.startsAt).getTime())
                      return (
                        <div key={dayIdx} className={`min-h-[210px] p-2 border-r last:border-r-0 border-border-hairline flex flex-col gap-2 ${isToday ? 'bg-primary-peach/15' : isWeekend && dayItems.length === 0 ? 'bg-surface-subtle/45' : 'bg-surface'}`}>
                          {dayItems.length === 0 ? (
                            <div className="flex-1 flex items-center justify-center">
                              <span className="text-[11px] text-on-surface-muted/50">—</span>
                            </div>
                          ) : dayItems.map((i) => {
                            const orgName = (i as any).organizationName || orgByAppId.get(i.applicationId) || ''
                            const selected = rs?.interviewId === i.interviewId
                            return (
                              <div
                                key={i.interviewId}
                                className={`flex-1 rounded-none border border-border-warm p-2.5 flex flex-col justify-between gap-2 min-w-0 transition-all ${statusAccent(i.interviewStatus)} ${selected ? 'ring-2 ring-primary' : 'hover:shadow-sm'}`}
                              >
                                <div className="flex flex-col gap-1.5 min-w-0">
                                  <span className="font-mono text-[11px] font-bold text-on-surface tabular-nums whitespace-nowrap">
                                    {fmtHhMm(i.startsAt)} – {fmtHhMm(i.endsAt)}
                                  </span>

                                  <div className="flex items-center gap-2 min-w-0">
                                    <OrgAvatar name={orgName || i.postingTitle} websiteUrl={(i as any).websiteUrl} />
                                    <div className="min-w-0 flex-1">
                                      <p className="font-label text-[12px] text-on-surface truncate">{orgName || tr('Doanh nghiệp', 'Company')}</p>
                                      <p className="text-[11px] text-on-surface-muted">{tr('Vòng', 'Round')} {(i as any).roundNumber ?? 1}</p>
                                    </div>
                                  </div>

                                  <p className="font-label text-[13px] leading-snug text-on-surface line-clamp-2 break-words">{i.postingTitle}</p>

                                  <p className="text-[11px] text-on-surface-secondary truncate">
                                    <Icon name={i.interviewFormat === 'ONLINE' ? 'videocam' : 'location_on'} className="text-[13px] align-text-bottom mr-1 text-on-surface-muted" />
                                    {i.interviewFormat === 'ONLINE' ? 'Online' : `${tr('Trực tiếp', 'In-person')}${(i as any).locationText ? ` · ${(i as any).locationText}` : ''}`}
                                  </p>
                                </div>

                                <div className="flex flex-col gap-1.5 pt-2 border-t border-border-hairline/80 min-w-0">
                                  <div className="flex items-center justify-between gap-1 [&>span]:text-[11px] [&>span]:px-2 [&>span]:py-0.5">
                                    <StatusBadge status={i.interviewStatus} />
                                  </div>
                                  {['PROPOSED', 'CONFIRMED'].includes(i.interviewStatus) && (
                                    <div className="flex items-center gap-1.5 w-full pt-0.5">
                                      {i.interviewStatus === 'PROPOSED' && (
                                        <button type="button" disabled={confirm.isPending} onClick={() => confirm.mutate(i.interviewId)}
                                          className="flex-1 h-7 px-2 bg-primary text-white font-label text-[11px] hover:opacity-90 whitespace-nowrap">
                                          {tr('Xác nhận', 'Confirm')}
                                        </button>
                                      )}
                                      {i.interviewStatus === 'CONFIRMED' && i.interviewFormat === 'ONLINE' && i.meetingUrl && (
                                        <a href={i.meetingUrl} target="_blank" rel="noreferrer"
                                          className="flex-1 h-7 px-2 bg-fpt-blue text-white font-label text-[11px] inline-flex items-center justify-center gap-1 hover:opacity-90 whitespace-nowrap">
                                          <Icon name="videocam" className="text-[13px]" />{tr('Vào họp', 'Join')}
                                        </a>
                                      )}
                                      <button type="button" onClick={() => selectForAi(i)}
                                        className="flex-1 h-7 px-2 border border-primary-border bg-primary-peach/60 text-primary font-label text-[11px] hover:bg-primary-tint whitespace-nowrap inline-flex items-center justify-center gap-1">
                                        <Icon name="auto_awesome" className="text-[12px]" />{tr('Đổi ca AI', 'AI Swap')}
                                      </button>
                                    </div>
                                  )}
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      )
                    })}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}</Async>
    </section>

    {/* Dedicated Always-Visible AI Reschedule Studio (merged) */}
    <section ref={aiStudioRef} aria-label={tr('AI gợi ý đổi ca phỏng vấn', 'AI Interview Reschedule Studio')} className={`bg-surface border border-border-warm rounded-xl p-gutter-lg ${cardShadow} flex flex-col gap-gutter-md`}>
      <div className="flex flex-wrap items-center justify-between gap-2 pb-gutter-sm border-b border-border-hairline">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center justify-center w-9 h-9 rounded-lg bg-primary text-white shrink-0 shadow-sm">
            <Icon name="auto_awesome" className="text-[19px]" />
          </span>
          <div>
            <h2 className="font-headline text-headline-sm text-on-surface">{tr('AI Điều phối & Gợi ý đổi ca phỏng vấn', 'AI Interview Coordinator & Reschedule')}</h2>
            <p className="text-label-sm text-on-surface-muted">
              {items.length === 0
                ? tr('Nhập khung giờ bận/rảnh bằng ngôn ngữ tự nhiên — AI tự động lọc ca không trùng lịch học & lịch doanh nghiệp', 'Describe your busy/free hours in natural language — AI finds conflict-free slots')
                : tr(`Tuần này bạn có ${proposedCount} ca đề xuất cần phản hồi và ${confirmedCount} ca đã xác nhận. Nhập khung giờ bận/rảnh để AI lọc ca không trùng lịch học & doanh nghiệp.`, `You have ${proposedCount} proposed and ${confirmedCount} confirmed interviews. Describe your busy/free hours for conflict-free suggestions.`)}
            </p>
          </div>
        </div>
        <Chip>{tr('Kiểm trùng 2 chiều FAP & Doanh nghiệp', '2-way FAP & Company Conflict Check')}</Chip>
      </div>

      {!activeTarget ? (
        <p className="font-body text-body-md text-on-surface-muted">{tr('Hiện chưa có ca phỏng vấn nào đang chờ xác nhận hoặc cần đổi lịch.', 'No proposed or confirmed interviews available to reschedule.')}</p>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-start">
          <div className="lg:col-span-6 flex flex-col gap-gutter-sm">
            <div className="rounded-lg bg-surface-canvas border border-border-hairline px-gutter-md py-2.5 flex items-center justify-between gap-2">
              <div className="min-w-0">
                <span className="text-[11px] font-label uppercase text-on-surface-muted">{tr('Ca đang chọn để đổi lịch', 'Selected interview')}</span>
                <p className="font-label text-label-md text-on-surface truncate">{activeTarget.postingTitle}</p>
                <p className="text-[12px] text-on-surface-secondary tabular-nums">{fmtRange(activeTarget.startsAt, activeTarget.endsAt, lang)}</p>
              </div>
              <StatusBadge status={activeTarget.interviewStatus} />
            </div>

            <Field label={tr('Mô tả khung giờ bận / rảnh của bạn', 'Your busy / available times')}>
              <Textarea
                rows={3}
                placeholder={tr('VD: Chiều thứ Tư em bận thi ở trường, sáng thứ Năm và cả ngày thứ Sáu em rảnh', 'e.g. Busy Wednesday afternoon for an exam, free Thursday morning and Friday')}
                value={text}
                onChange={(e) => setText(e.target.value)}
              />
            </Field>
            <div className="flex flex-wrap items-center gap-1.5">
              {[
                tr('Sáng thứ 5 và thứ 6 rảnh', 'Free Thursday & Friday morning'),
                tr('Tránh chiều thứ 4 (bận lịch học)', 'Avoid Wednesday afternoon (class)'),
                tr('Ưu tiên khung giờ Online buổi sáng', 'Prefer morning Online slots'),
              ].map((preset) => (
                <button
                  key={preset}
                  type="button"
                  onClick={() => setText(preset)}
                  className="px-2.5 py-1 rounded-full border border-border-steel bg-surface-canvas text-[11px] font-label text-on-surface-secondary hover:border-primary-border hover:text-primary transition-colors"
                >
                  + {preset}
                </button>
              ))}
            </div>
            <div className="flex flex-wrap items-center gap-2 pt-1">
              <Button icon="auto_awesome" disabled={text.length < 5} loading={ask.isPending} onClick={() => { if (!rs) setRs(activeTarget); ask.mutate(activeTarget.interviewId) }}>
                {tr('AI phân tích & gợi ý ca', 'AI Analyze & Suggest Slots')}
              </Button>
              <Button variant="ghost" size="sm" disabled={text.length < 5} onClick={() => { if (!rs) setRs(activeTarget); request.mutate({ interviewId: activeTarget.interviewId, reason: text }) }}>
                {tr('Gửi yêu cầu trực tiếp', 'Send request directly')}
              </Button>
            </div>
          </div>

          <div className="lg:col-span-6 flex flex-col gap-gutter-sm">
            <span className="font-label text-label-md text-on-surface">{tr('Khung giờ AI đề xuất (không trùng lịch)', 'AI Conflict-Free Slot Suggestions')}</span>
            {!sug?.suggestions?.length ? (
              <div className="rounded-lg border border-dashed border-border-warm bg-surface-canvas/60 p-gutter-lg text-center flex flex-col items-center gap-2 text-on-surface-muted">
                <Icon name="event_available" className="text-[28px] text-primary/70" />
                <p className="text-body-sm max-w-[360px]">
                  {tr('Nhập khung giờ rảnh/bận bên trái rồi nhấn "AI phân tích & gợi ý ca" để xem các lựa chọn tối ưu.', 'Enter your availability on the left and click "AI Analyze & Suggest Slots" to view optimal options.')}
                </p>
              </div>
            ) : (
              <div className="flex flex-col gap-gutter-sm">
                {sug.suggestions.map((x: any) => (
                  <label key={x.itemOrder} className={`flex items-center gap-gutter-sm p-gutter-md rounded-lg border cursor-pointer transition-colors ${slot === x.itemOrder ? 'bg-primary-tint border-primary-border' : 'bg-surface-canvas border-border-hairline hover:border-border-warm'}`}>
                    <input type="radio" name="slot" checked={slot === x.itemOrder} onChange={() => setSlot(x.itemOrder)} className="text-fpt-orange focus:ring-fpt-orange" />
                    <div className="flex flex-col">
                      <span className="font-label text-label-md text-on-surface tabular-nums">{fmtRange(x.startsAt, x.endsAt, lang)}</span>
                      <span className="font-body text-body-sm text-success">{x.reason}</span>
                    </div>
                  </label>
                ))}
                <Button full icon="send" disabled={!chosen} loading={request.isPending} onClick={() => request.mutate({ interviewId: activeTarget.interviewId, reason: `${tr('Đề xuất ca', 'Suggested slot')} ${fmtDateTime(chosen.startsAt)}. ${text}` })}>
                  {tr('Gửi đề xuất đổi ca này cho Doanh nghiệp', 'Send Selected Proposal to Company')}
                </Button>
              </div>
            )}
          </div>
        </div>
      )}
    </section>
  </>
}

/* ================= SCR-11 Offer ================= */
export function OffersPage() {
  const { tr } = useI18n()
  const q = useQuery({ queryKey: ['my-offers'], queryFn: () => get<OfferRow[] | Paged<OfferRow>>('/students/me/offers') })
  const itvQ = useQuery({ queryKey: ['my-interviews'], queryFn: () => get<InterviewRow[] | Paged<InterviewRow>>('/interviews') })
  const [acting, setActing] = useState<{ o: OfferRow; kind: 'accept' | 'decline' } | null>(null)
  const [reason, setReason] = useState('')
  const inv = [['my-offers'], ['my-apps'], ['profile']]
  const accept = useAct((id: number) => post(`/offers/${id}/accept`), { ok: tr('Bạn đã chốt vị trí OJT', 'OJT position confirmed'), invalidate: inv, onDone: () => setActing(null), onError: (e) => { const er = apiError(e); if (er.statusCode === 410) { setActing(null); q.refetch() } } })
  const decline = useAct((id: number) => post(`/offers/${id}/decline`, { reason }), { ok: tr('Đã từ chối Offer', 'Offer declined'), invalidate: inv, onDone: () => { setActing(null); setReason('') } })
  const items = itemsOf(q.data ?? [])
  return <div className="w-full max-w-[960px] mx-auto flex flex-col gap-gutter-lg">
    <PageHeader title={tr('Lời mời thực tập (Offer)', 'Internship Offers')} subtitle={tr('Xem xét điều kiện thực tập và phản hồi trước khi hết thời hạn.', 'Review internship terms and respond before the deadline.')}
      action={<InterviewOfferTabs active="offers" interviews={itvQ.data ? itemsOf(itvQ.data).length : undefined} offers={q.data ? items.length : undefined} />} />
    <Async q={q}>{() => items.length === 0 ? <Empty text={tr('Chưa có Offer', 'No Offers yet')} icon="mail" /> : (
      <>{items.map((o) => {
        const open = o.offerStatus === 'OFFERED'
        const active = open && new Date(o.expiresAt).getTime() > Date.now()
        return (
          <section key={o.offerId} aria-label={tr('Chi tiết lời mời Offer', 'Offer details')} className="bg-surface border border-border-warm rounded-xl p-gutter-xl shadow-[0_1px_2px_rgba(16,24,40,0.04),0_8px_24px_-6px_rgba(16,24,40,0.06)] flex flex-col gap-gutter-lg">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md pb-gutter-md border-b border-border-hairline">
              <div className="flex items-center gap-gutter-md">
                <span className="inline-flex items-center justify-center w-12 h-12 rounded bg-primary-tint border border-primary-border text-on-primary-tint font-headline text-headline-sm shrink-0">{orgInitials(o.organizationName)}</span>
                <div><h2 className="font-headline text-headline-md text-on-surface">{o.postingTitle}</h2><p className="font-body text-body-md text-on-surface-secondary">{o.organizationName}</p></div>
              </div>
              <div className="self-start sm:self-center"><StatusBadge status={o.offerStatus} /></div>
            </div>
            {open && (
              <div className="bg-warning-bg border border-warning-border rounded-md p-gutter-md flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md">
                <div className="flex items-start gap-gutter-sm">
                  <Icon name="timer" className="text-[22px] text-warning shrink-0 mt-0.5" />
                  <div className="flex flex-col gap-gutter-xs">
                    <span className="font-label text-label-lg text-warning">{tr('Thời hạn xác nhận Offer', 'Offer confirmation deadline')}</span>
                    <span className="font-body text-body-md text-on-surface-secondary tabular-nums">{tr(`Hết hạn vào ${fmtDateTime(o.expiresAt)} — Sau thời hạn này Offer sẽ tự động hủy.`, `Expires at ${fmtDateTime(o.expiresAt)} — The Offer will automatically expire afterward.`)}</span>
                  </div>
                </div>
                <div className="shrink-0"><CountdownTimer expiresAt={o.expiresAt} onExpire={() => q.refetch()} large /></div>
              </div>)}
            {o.offerConditionText && (
              <dl><div className="p-gutter-md rounded bg-surface-canvas border border-border-hairline flex flex-col gap-gutter-xs">
                <dt className="font-label text-label-sm uppercase text-on-surface-muted">{tr('Điều kiện thực tập', 'Internship terms')}</dt>
                <dd className="font-label text-label-lg text-on-surface">{o.offerConditionText}</dd>
              </div></dl>)}
            {active && (
              <>
                <div className="p-gutter-md rounded bg-primary-tint border border-primary-border text-on-primary-tint"><p className="font-body text-body-md text-pretty">{tr('Lưu ý quy chế: Khi bạn chọn Chấp nhận Offer chính thức, tất cả các đơn ứng tuyển khác đang chờ xử lý sẽ tự động đóng.', 'Policy note: Once you accept an official Offer, all other pending applications will be automatically closed.')}</p></div>
                <div className="flex flex-col-reverse sm:flex-row items-stretch sm:items-center justify-end gap-gutter-md pt-gutter-sm border-t border-border-hairline">
                  <Button variant="danger" onClick={() => setActing({ o, kind: 'decline' })}>{tr('Từ chối Offer', 'Decline Offer')}</Button>
                  <Button icon="check_circle" className="px-gutter-xl" onClick={() => setActing({ o, kind: 'accept' })}>{tr('Chấp nhận Offer chính thức', 'Accept Official Offer')}</Button>
                </div>
              </>)}
          </section>)
      })}</>)}</Async>
    <Modal open={acting?.kind === 'accept'} title={tr('Chấp nhận Offer', 'Accept Offer')} onClose={() => setActing(null)}
      footer={<><Button variant="secondary" onClick={() => setActing(null)}>{tr('Hủy', 'Cancel')}</Button><Button loading={accept.isPending} onClick={() => accept.mutate(acting!.o.offerId)}>{tr('Xác nhận chốt', 'Confirm acceptance')}</Button></>}>
      <Banner>{tr(`Sau khi chấp nhận, bạn được chốt tại “${acting?.o.organizationName}”, các đơn khác sẽ bị vô hiệu và không thể hoàn tác (BR-01).`, `Once accepted, your placement at “${acting?.o.organizationName}” is finalized, other applications will be voided, and this action cannot be undone (BR-01).`)}</Banner>
    </Modal>
    <Modal open={acting?.kind === 'decline'} title={tr('Từ chối Offer', 'Decline Offer')} onClose={() => setActing(null)}
      footer={<><Button variant="secondary" onClick={() => setActing(null)}>{tr('Hủy', 'Cancel')}</Button><Button variant="danger" loading={decline.isPending} disabled={reason.length < 5} onClick={() => decline.mutate(acting!.o.offerId)}>{tr('Từ chối', 'Decline')}</Button></>}>
      <Field label={tr('Lý do', 'Reason')} required><Textarea value={reason} onChange={(e) => setReason(e.target.value)} /></Field>
    </Modal>
  </div>
}

/* ================= SCR-13 Thông báo (dùng chung 2 vai trò) ================= */
const ago = (iso: string, tr: (v: string, e: string) => string) => {
  const m = Math.floor((Date.now() - new Date(iso).getTime()) / 60000)
  if (m < 1) return tr('Vừa xong', 'Just now')
  if (m < 60) return tr(`${m} phút trước`, `${m}m ago`)
  if (m < 1440) return tr(`${Math.floor(m / 60)} giờ trước`, `${Math.floor(m / 60)}h ago`)
  if (m < 2880) return tr('Hôm qua', 'Yesterday')
  return fmtDateTime(iso)
}
export function NotificationsPage() {
  const { tr } = useI18n()
  const { user } = useAuth()
  const [tab, setTab] = useState<'all' | 'unread' | 'itv'>('all')
  const q = useQuery({ queryKey: ['notifs', tab === 'unread'], queryFn: () => get<any>('/notifications', { unreadOnly: tab === 'unread', pageSize: 50 }) })
  const read = useAct((id: number) => patch(`/notifications/${id}/read`), { invalidate: [['notifs'], ['notif-count']] })
  const readAll = useAct(async (ids: number[]) => { await Promise.all(ids.map((id) => patch(`/notifications/${id}/read`))) }, { ok: tr('Đã đánh dấu tất cả đã đọc', 'All marked as read'), invalidate: [['notifs'], ['notif-count']] })
  const isStudent = user?.role !== 'RECRUITER'
  const linkOf = (n: any): [string, string] => {
    const t = n.relatedEntityType
    if (isStudent) {
      if (t === 'PROPOSAL' && n.relatedEntityId) return [`/student/proposals/${n.relatedEntityId}`, tr('Xem đề xuất', 'View proposal')]
      if (t === 'OFFER' || /OFFER/.test(n.notificationType)) return ['/student/offers', tr('Xem Offer', 'View Offer')]
      if (t === 'INTERVIEW' || /INTERVIEW/.test(n.notificationType)) return ['/student/interviews', tr('Xem lịch', 'View schedule')]
      if (t === 'APPLICATION' && n.relatedEntityId) return [`/student/applications/${n.relatedEntityId}`, tr('Xem đơn', 'View application')]
      return ['/student/applications', tr('Xem đơn', 'View application')]
    }
    if (t === 'INTERVIEW' || /INTERVIEW/.test(n.notificationType)) return ['/recruiter/interviews', tr('Xem lịch', 'View schedule')]
    if (t === 'OFFER') return ['/recruiter/offers', tr('Xem Offer', 'View Offer')]
    if (t === 'APPLICATION' && n.relatedEntityId) return [`/recruiter/applications/${n.relatedEntityId}`, tr('Xem đơn', 'View application')]
    return ['/recruiter/postings', tr('Xem tin', 'View posting')]
  }
  const all: any[] = q.data?.items ?? []
  const itv = (n: any) => /INTERVIEW|OFFER/.test(`${n.notificationType} ${n.relatedEntityType}`)
  const list = tab === 'itv' ? all.filter(itv) : all
  const unreadIds = all.filter((n) => !n.readAt).map((n) => n.notificationId)
  const tabs: [typeof tab, string][] = [['all', tr('Tất cả', 'All')], ['unread', `${tr('Chưa đọc', 'Unread')}${q.data?.unreadCount != null ? ` (${q.data.unreadCount})` : ''}`], ['itv', tr('Phỏng vấn & Offer', 'Interviews & Offers')]]
  return <div className="w-full max-w-[960px] mx-auto flex flex-col gap-gutter-lg">
    <PageHeader title={tr('Thông báo', 'Notifications')} subtitle={tr('Cập nhật tức thì về đơn ứng tuyển, lịch phỏng vấn và lời mời Offer.', 'Instant updates on applications, interviews, and Offers.')}
      action={<button type="button" disabled={unreadIds.length === 0 || readAll.isPending} onClick={() => readAll.mutate(unreadIds)}
        className="inline-flex items-center justify-center gap-1.5 h-10 px-gutter-md rounded bg-primary-tint border border-primary-border text-on-primary-tint font-label text-label-md hover:bg-primary-peach disabled:opacity-50 transition-colors duration-state-change whitespace-nowrap"><Icon name="done_all" className="text-[18px]" />{tr('Đánh dấu tất cả đã đọc', 'Mark all as read')}</button>} />
    <div role="tablist" aria-label={tr('Lọc thông báo', 'Filter notifications')} className="flex flex-wrap items-center gap-gutter-sm">
      {tabs.map(([id, label]) => (
        <button key={id} type="button" role="tab" aria-selected={tab === id} onClick={() => setTab(id)}
          className={`px-3.5 py-2 rounded-full border font-label text-label-md whitespace-nowrap transition-colors duration-state-change ${tab === id ? 'bg-primary-tint border-primary-border text-on-primary-tint' : 'bg-surface border-border-hairline text-on-surface-secondary hover:bg-surface-subtle'}`}>{label}</button>))}
    </div>
    <Async q={q}>{() => list.length === 0 ? <Empty text={tr('Không có thông báo', 'No notifications')} icon="notifications_off" /> : (
      <section aria-label={tr('Danh sách thông báo', 'Notification list')} className="bg-surface border border-border-warm rounded-lg shadow-[0_1px_2px_rgba(16,24,40,0.04)] divide-y divide-border-hairline overflow-hidden">
        {list.map((n: any) => {
          const [to, label] = linkOf(n)
          const unread = !n.readAt
          return (
            <article key={n.notificationId} className={`p-gutter-lg flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md ${unread ? 'bg-primary-tint/40' : ''}`}>
              <div className="flex items-start gap-gutter-md">
                <span className={`mt-2 w-2.5 h-2.5 rounded-full shrink-0 ${unread ? 'bg-fpt-orange' : 'bg-border-steel'}`} aria-label={unread ? tr('Chưa đọc', 'Unread') : tr('Đã đọc', 'Read')} />
                <div className="flex flex-col gap-gutter-xs">
                  <h2 className={`font-headline text-headline-sm ${unread ? 'text-on-surface' : 'text-on-surface-body'}`}>{n.titleText}</h2>
                  <p className={`font-body text-body-md ${unread ? 'text-on-surface-secondary' : 'text-on-surface-muted'}`}>{n.bodyText}</p>
                  <span className="font-body text-body-md text-on-surface-muted tabular-nums">{ago(n.createdAt, tr)}</span>
                </div>
              </div>
              <Link to={to} onClick={() => unread && read.mutate(n.notificationId)}
                className={`inline-flex items-center justify-center h-10 px-gutter-md rounded font-label text-label-md shrink-0 self-start sm:self-center whitespace-nowrap transition-colors duration-state-change ${unread ? 'bg-fpt-orange text-on-primary hover:bg-fpt-orange-soft' : 'bg-surface border border-border-steel text-on-surface-body hover:bg-surface-subtle'}`}>{label}</Link>
            </article>)
        })}
      </section>)}</Async>
  </div>
}

export { Skeleton }
