import { get, http, post } from '../../../lib/api'

export type InterviewStage =
  | 'GREETING_WARMUP'
  | 'CV_DEEP_DIVE'
  | 'JD_TECHNICAL'
  | 'BEHAVIORAL_STAR'
  | 'CLOSING'

export type InterviewGender = 'female' | 'male'
export type InterviewDifficulty = 'basic' | 'standard' | 'deep'

export interface AcousticMetrics {
  durationSeconds: number
  wordCount: number
  wpm: number
  longPauseCount: number
  pauseRatio: number
  fillerWordCount: number
  acousticFluencyScore: number
}

export interface StartMockInterviewPayload {
  interviewId?: number | null
  applicationId?: number | null
  customRole?: string
  locale: 'vi' | 'en'
  gender?: InterviewGender
  difficultyLevel?: InterviewDifficulty
}

export interface StartMockInterviewResult {
  sessionId: number
  postingTitle: string
  currentStage: InterviewStage
  greetingText: string
  audioBase64: string | null
  audioMimeType: string | null
  ttsFallback: boolean
  cvSummary: string
  jdSummary: string
  skillGaps: string[]
}

export interface MockInterviewTurnResult {
  sessionId: number
  currentStage: InterviewStage
  turnCount: number
  studentTranscript: string
  acousticMetrics: AcousticMetrics
  decision: string
  aiText: string
  targetSkill: string
  audioBase64: string | null
  audioMimeType: string | null
  ttsFallback: boolean
  isEnded: boolean
}

export interface MockTurnBreakdown {
  turnOrder: number
  stage: InterviewStage
  question: string
  studentAnswer: string
  score: number
  feedback: string
  suggestedAnswer: string
}

export interface MockEvaluationReport {
  overallScore: number
  subScores: {
    fluency: number
    clarity: number
    technicalAccuracy: number
    cvConsistency: number
  }
  acousticSummary: {
    avgWpm: number
    totalFillerWords: number
    totalLongPauses: number
    avgAcousticFluency: number
  }
  summaryFeedback: string
  turnBreakdowns: MockTurnBreakdown[]
  improvementPlan: string[]
  skillUpdates: { skillName: string; newMasteryLevel: number; feedback: string }[]
  modelVersion: string
}

export interface MockInterviewSessionSummary {
  sessionId: number
  postingTitle: string
  currentStage: InterviewStage
  turnCount: number
  status: string
  locale: string
  startedAt: string
  endedAt: string | null
  overallScore: number | null
}

export interface MockInterviewSessionDetail {
  sessionId: number
  postingTitle: string
  currentStage: InterviewStage
  turnCount: number
  status: string
  locale: string
  startedAt: string
  endedAt: string | null
  turns: {
    turnId: number
    turnOrder: number
    stage: InterviewStage
    aiQuestionText: string
    studentTranscript: string | null
    acousticMetrics: AcousticMetrics | null
    createdAt: string
  }[]
  evaluation: MockEvaluationReport | null
}

export const mockInterviewApi = {
  listSessions: () => get<MockInterviewSessionSummary[]>('/student/mock-interviews/sessions'),
  getSessionDetail: (sessionId: number) => get<MockInterviewSessionDetail>(`/student/mock-interviews/sessions/${sessionId}`),
  startSession: (payload: StartMockInterviewPayload) =>
    post<StartMockInterviewResult>('/student/mock-interviews/sessions', payload),
  submitTurn: async (sessionId: number, audioBlob: Blob): Promise<MockInterviewTurnResult> => {
    const fd = new FormData()
    const ext = audioBlob.type.includes('mp4') ? 'm4a' : 'webm'
    fd.append('audio', audioBlob, `answer.${ext}`)
    const res = await http.post(`/student/mock-interviews/sessions/${sessionId}/turns`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    })
    return res.data.data as MockInterviewTurnResult
  },
  completeSession: (sessionId: number) =>
    post<MockEvaluationReport>(`/student/mock-interviews/sessions/${sessionId}/complete`),
}
