import { Navigate, Route, Routes } from 'react-router-dom'
import { PublicOnly, RequireAuth, RequireRole } from './guards/guards'
import { AppShell } from '../components/layout/Shells'
import { Empty, PageHeader } from '../components/ui'
import { ChangePasswordPage, LoginPage } from '../features/auth/pages'
import * as S from '../features/student/pages'
import * as SP from '../features/student/proposals'
import * as R from '../features/recruiter/pages'
import * as A from '../features/admin/pages'
import * as A2 from '../features/admin/pages2'
import * as A3 from '../features/admin/pages3'
import * as A4 from '../features/admin/pages4'
import { ChatbotPage } from '../features/student/chatbot'
import { useAuth } from './auth'
import { homeOf } from '../lib/api'
import { useI18n } from '../lib/i18n'

const Placeholder = ({ title }: { title: string }) => {
  const { tr } = useI18n()
  return <><PageHeader title={title} /><Empty text={tr('Màn hình này sẽ có ở giai đoạn sau', 'This screen will be available in a later phase')} icon="construction" /></>
}

export function App() {
  const { user } = useAuth()
  const { tr } = useI18n()
  return (
    <Routes>
      <Route element={<PublicOnly />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register-organization" element={<Navigate to="/login" replace />} />
      </Route>
      <Route element={<RequireAuth />}>
        <Route path="/change-password" element={<ChangePasswordPage />} />

        <Route element={<RequireRole roles={['STUDENT']} />}>
          <Route element={<AppShell role="STUDENT" />}>
            <Route path="/student" element={<S.StudentDashboard />} />
            <Route path="/student/profile" element={<S.ProfilePage />} />
            <Route path="/student/cvs" element={<S.CvsPage />} />
            <Route path="/student/documents" element={<S.OjtDocumentsPage />} />
            <Route path="/student/jobs" element={<S.JobSearchPage />} />
            <Route path="/student/jobs/:postingId" element={<S.JobDetailPage />} />
            <Route path="/student/applications" element={<S.ApplicationsPage />} />
            <Route path="/student/applications/:applicationId" element={<S.ApplicationDetailPage />} />
            <Route path="/student/proposals" element={<SP.ProposalsPage />} />
            <Route path="/student/proposals/new" element={<SP.ProposalEditorPage />} />
            <Route path="/student/proposals/:proposalId" element={<SP.ProposalDetailPage />} />
            <Route path="/student/proposals/:proposalId/edit" element={<SP.ProposalEditorPage />} />
            <Route path="/student/interviews" element={<S.InterviewsPage />} />
            <Route path="/student/offers" element={<S.OffersPage />} />
            <Route path="/student/chatbot" element={<ChatbotPage />} />
            <Route path="/student/notifications" element={<S.NotificationsPage />} />
          </Route>
        </Route>

        <Route element={<RequireRole roles={['RECRUITER']} />}>
          <Route element={<AppShell role="RECRUITER" />}>
            <Route path="/recruiter/organization" element={<R.OrgProfilePage />} />
            <Route path="/recruiter/postings" element={<R.PostingsPage />} />
            <Route path="/recruiter/postings/new" element={<R.PostingEditorPage />} />
            <Route path="/recruiter/postings/:postingId" element={<R.PostingEditorPage />} />
            <Route path="/recruiter/postings/:postingId/edit" element={<R.PostingEditorPage />} />
            <Route path="/recruiter/postings/:postingId/applicants" element={<R.ApplicantsPage />} />
            <Route path="/recruiter/applications/:applicationId" element={<R.ApplicantDetailPage />} />
            <Route path="/recruiter/interviews" element={<R.InterviewSchedulePage />} />
            <Route path="/recruiter/offers" element={<R.RecruiterOffersPage />} />
            <Route path="/recruiter/notifications" element={<S.NotificationsPage />} />
          </Route>
        </Route>

        <Route element={<RequireRole roles={['ADMIN']} />}>
          <Route element={<AppShell role="ADMIN" />}>
            <Route path="/admin" element={<A2.AdminDashboardPage />} />
            <Route path="/admin/students" element={<A3.AdminStudentsPage />} />
            <Route path="/admin/organizations" element={<A.AdminOrganizationsPage />} />
            <Route path="/admin/proposals" element={<A3.AdminProposalsPage />} />
            <Route path="/admin/postings" element={<A.AdminPostingsPage />} />
            <Route path="/admin/quotas" element={<A3.AdminQuotasPage />} />
            <Route path="/admin/ai-screening" element={<A4.AdminAiScreeningPage />} />
            <Route path="/admin/wishes" element={<A4.AdminWishesPage />} />
            <Route path="/admin/interviews" element={<A4.AdminInterviewsPage />} />
            <Route path="/admin/users" element={<A.AdminUsersPage />} />
            <Route path="/admin/catalogs" element={<A2.AdminCatalogsPage />} />
            <Route path="/admin/terms" element={<A2.AdminTermsPage />} />
            <Route path="/admin/terms/:termId/eligible-students" element={<A2.AdminEligiblePage />} />
            <Route path="/admin/terms/:termId/fap-export" element={<A2.AdminFapExportPage />} />
            <Route path="/admin/system-config" element={<A2.AdminSystemConfigPage />} />
            <Route path="/admin/knowledge-base" element={<A2.AdminKnowledgePage />} />
            <Route path="/admin/skill-gap" element={<A2.AdminSkillGapPage />} />
            <Route path="/admin/*" element={<Placeholder title={tr('Không tìm thấy', 'Not Found')} />} />
          </Route>
        </Route>
      </Route>
      <Route path="*" element={<Navigate to={user ? homeOf(user.role) : '/login'} replace />} />
    </Routes>
  )
}
