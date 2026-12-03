# Kế hoạch Triển khai: Luyện Phỏng vấn Giọng nói 2 chiều với AI (Voice-to-Voice Mock Interview)

- **Nhánh phát triển:** `feat/nvmtamm/interview-ai`
- **Điểm tích hợp Frontend:** `/student/interviews` (và luồng phòng phỏng vấn ảo chuyên biệt)
- **Dịch vụ liên quan:** `frontend` (React/Vite) ↔ `backend` (.NET Core API) ↔ `ai-service` (FastAPI + Google GenAI + STT/TTS + Fluency Scorer)

---

## 1. Mục tiêu & Yêu cầu Cốt lõi

Xây dựng tính năng **Luyện phỏng vấn trực tiếp bằng giọng nói với AI** cho sinh viên FPT trước kỳ OJT, đáp ứng 4 trụ cột bắt buộc:

1. **Giao tiếp giọng nói 2 chiều trực tiếp (Voice-to-Voice):** Tích hợp 2 model **Speech-to-Text (STT)** và **Text-to-Speech (TTS)** để sinh viên nói trực tiếp qua microphone và nghe AI Interviewer phản hồi lại bằng giọng nói tự nhiên với độ trễ thấp.
2. **Interviewer Agent bám sát CV & JD:** Mọi câu hỏi mở đầu, câu hỏi chuyên môn và câu hỏi đào sâu (follow-up) phải được sinh động dựa trên **CV của sinh viên** (dự án, kỹ năng, kinh nghiệm) và **JD của vị trí ứng tuyển** (yêu cầu công việc, tech stack, mô tả vai trò).
3. **Evaluator Agent độc lập cuối buổi:** Sau khi kết thúc cuộc phỏng vấn, một **Agent riêng biệt** (tách khỏi Interviewer Agent) đọc toàn bộ lịch sử hội thoại (transcript), đối chiếu lại với CV & JD để đưa ra nhận xét khách quan, chỉ ra điểm mạnh, lỗ hổng kiến thức và gợi ý cải thiện từng câu.
4. **Model chấm Độ trôi chảy (Fluency) & Độ rành mạch (Clarity):** Đánh giá định lượng tốc độ nói, nhịp ngắt nghỉ, từ ngập ngừng (acoustic/temporal) kết hợp với độ logic, mạch lạc của câu trả lời (discourse coherence).

---

## 2. Đề xuất & Lựa chọn Model (STT, TTS, Fluency & Clarity)

### 2.1. Model Speech-to-Text (STT) — Nhận diện giọng nói sinh viên
Đặc thù phỏng vấn IT tại Việt Nam là **code-switching** (nói tiếng Việt xen lẫn thuật ngữ tiếng Anh như *RESTful API, JWT, React Query, Docker, SQL Index*).

| Tiêu chí | Lựa chọn Khuyến nghị 1: **Deepgram Nova-2 / Nova-3** | Lựa chọn Khuyến nghị 2: **Groq / OpenAI `whisper-large-v3-turbo`** | Dự phòng Self-host: **`faster-whisper` (`large-v3-turbo`)** |
| :--- | :--- | :--- | :--- |
| **Độ trễ** | Rất thấp (~150–300ms via WebSocket streaming) | Thấp (~300–600ms theo từng lượt nói) | Phụ thuộc GPU server |
| **Tiếng Việt + Thuật ngữ IT** | Tốt (hỗ trợ multi-language & custom keywords) | Rất tốt (Whisper nhận diện song ngữ Việt–Anh rất chuẩn) | Rất tốt |
| **Word-level Timestamps** | **Có sẵn** (bắt buộc để tính WPM & pause) | **Có sẵn** (`verbose_json` / `timestamp_granularities=["word"]`) | Có (kết hợp `whisperX`) |
| **Chi phí / Triển khai** | Pay-as-you-go (có free credit $200) | Rất rẻ / Groq có tier miễn phí tốc độ cao | Tốn hạ tầng GPU |

> **Đề xuất chốt:** Dùng **Groq `whisper-large-v3-turbo`** (hoặc **OpenAI `whisper-1` / `gpt-4o-transcribe`**) cho giai đoạn đầu vì API đơn giản, nhận diện Việt–Anh cực chuẩn và trả về **word-level timestamps** phục vụ trực tiếp cho model chấm độ trôi chảy. Nếu cần streaming real-time từng chữ khi đang nói, nâng cấp lên **Deepgram Nova-2/3 WebSocket**.

### 2.2. Model Text-to-Speech (TTS) — Giọng nói AI Interviewer
| Tiêu chí | Lựa chọn Khuyến nghị 1: **ElevenLabs (`eleven_flash_v2_5`)** | Lựa chọn Khuyến nghị 2: **Azure Neural TTS (`vi-VN-NamMinhNeural` / `HoaiMyNeural`)** | Phương án Dev/Tiết kiệm: **Edge-TTS / OpenAI `gpt-4o-mini-tts`** |
| :--- | :--- | :--- | :--- |
| **Độ tự nhiên** | Xuất sắc, ngữ điệu như người thật | Tự nhiên, chuẩn phát âm tiếng Việt & từ mượn IT | Khá tốt (`edge-tts` miễn phí cho dev) |
| **Độ trễ (TTFB)** | ~75–150ms (hỗ trợ WebSocket audio stream) | ~150–250ms | ~300–500ms |
| **Phù hợp** | Production trải nghiệm cao cấp | Production ổn định, chi phí tối ưu cho tiếng Việt | MVP / Demo / Staging |

> **Đề xuất chốt:** Thiết kế `TtsProvider` theo **Strategy Pattern** trong `ai-service`: dùng **Azure Neural TTS** (hoặc **ElevenLabs `eleven_flash_v2_5`**) cho Production và **Edge-TTS** làm fallback/dev mode không tốn phí.

### 2.3. Model chấm Độ trôi chảy (Fluency) & Độ rành mạch (Clarity) — *Kiến trúc Hybrid 2 Tầng*

Không nên dùng một LLM đọc text thuần để chấm "độ trôi chảy", vì text thuần làm mất thông tin về **nhịp nói, ngập ngừng, khoảng lặng**. Hệ thống nên dùng **kiến trúc Hybrid 2 tầng**:

1. **Tầng 1 — Acoustic & Temporal Fluency Analyzer (Định lượng từ Audio + Timestamps):**
   - **Công cụ / Model đề xuất:**
     - **Silero VAD** (nhẹ, chạy CPU < 1ms/frame) + **Whisper Word-level Timestamps** (hoặc **WhisperX + Wav2Vec2 Forced Alignment** cho độ chính xác cấp độ âm vị/từ).
     - *(Tùy chọn nếu phỏng vấn 100% tiếng Anh)*: Có thể bổ sung **Wav2Vec2-based Fluency/Pronunciation Scorer** hoặc **SpeechAce API**.
   - **Các chỉ số tính toán tự động sau mỗi lượt trả lời:**
     - `wpm` (Words Per Minute): Tốc độ nói trung bình (ngưỡng lý tưởng phỏng vấn tiếng Việt: `120 – 160 từ/phút`; quá chậm < 90 hoặc quá nhanh > 190 bị trừ điểm).
     - `long_pause_count`: Số lần ngắt quãng giữa câu `> 1.5 giây`.
     - `pause_ratio`: Tổng thời gian im lặng giữa các từ / tổng thời lượng trả lời.
     - `filler_word_count`: Đếm tần suất từ đệm/ngập ngừng (*"ờ", "à", "ừm", "kiểu", "thì là", "um", "uh", "like"*).
     - Quy đổi ra **Acoustic Fluency Score (0 – 10)**.

2. **Tầng 2 — Discourse Clarity & Coherence Judge (LLM Rubric Scorer):**
   - **Model đề xuất:** **Gemini 2.5 Flash** (hoặc **Gemini 2.5 Pro** cho Evaluator Agent cuối buổi) với **Structured JSON Output**.
   - **Đầu vào:** Transcript có gắn nhãn thời gian + Vector chỉ số từ Tầng 1 (`wpm`, `long_pause_count`, `filler_word_count`) + Câu hỏi + CV & JD.
   - **Tiêu chí chấm Độ rành mạch (Clarity & Coherence):**
     - Có đi thẳng vào trọng tâm câu hỏi trong 1–2 câu đầu không?
     - Cấu trúc trình bày có rõ ràng không (ví dụ: Luận điểm → Giải thích kỹ thuật → Ví dụ thực tế / mô hình STAR)?
     - Có bị lặp ý, chuyển ý đột ngột hoặc câu văn rời rạc không?

---

## 3. Kiến trúc Multi-Agent & Luồng Dữ liệu

### 3.0. Tổng quan Kiến trúc Supervisor Multi-Agent (Đồng bộ với `OJT_System_Architecture.drawio`)

Khối `AI-Service Layer` được tổ chức theo mô hình **Supervisor – Worker Multi-Agent** gồm **7 Agents chính** (1 `Supervisor Agent` + 6 `Worker Agents`) và **3 Shared Tools/Pipelines**:

- **Điều phối trung tâm (`Supervisor Agent`):** Tiếp nhận request từ Backend (.NET), quản lý state và điều phối 2 chiều tới các Worker Agents (hoặc chuyển tiếp tuần tự giữa các Agent).
- **6 Worker Agents chuyên biệt:**
  1. **`CV & Profile Agent`** *(từ `cv_coach` + `github_verify`)*: Phân tích CV, trích xuất kỹ năng và xác minh GitHub repo.
  2. **`Matching & JD Agent`** *(từ `evidence_matching` + `jd_review`)*: Đối chiếu bằng chứng CV–JD và đánh giá chất lượng JD.
  3. **`Retrieve Agent`** *(từ `rag_chat` + Qdrant)*: Truy xuất quy chế OJT từ Vector DB kèm trích dẫn nguồn.
  4. **`Recruiter Copilot`** *(từ `interview_assistant`)*: Sinh câu hỏi phỏng vấn cho Recruiter và soạn nháp Rubric/Email.
  5. **`Interviewer Agent` *(Mới)***: Giao tiếp giọng nói 2 chiều trực tiếp (STT ↔ LLM ↔ TTS) dựa trên CV & JD.
  6. **`Evaluator Agent` *(Mới)***: Đọc toàn bộ Transcript từ `Interviewer Agent` + chỉ số Acoustic/Fluency + CV & JD để chấm điểm độc lập cuối buổi.
- **3 Shared Tools & Pipelines:** `PII Masking · Embedding`, `Voice & Fluency Scorer` (STT · TTS · WPM/Clarity), và `LLM Client` (Gemini SDK).

### 3.1. Sơ đồ Luồng Tổng thể (End-to-End Flow)

```text
[1. Khởi tạo phiên]
Frontend (/student/interviews)
  └─ POST /api/interview-practice/sessions { interviewId | applicationId }
       └─ Backend (.NET) lấy:
            - CV đã parse của sinh viên (CvContent + Skills)
            - JD của doanh nghiệp (PostingTitle, Description, RequiredSkills)
          gọi ai-service tạo Session Context + Câu hỏi chào & câu 1
          trả về: sessionId + greetingText + greetingAudio (TTS)

[2. Vòng lặp Phỏng vấn Trực tiếp (Real-time Turn Loop)]
Sinh viên bấm Mic (Push-to-Talk hoặc Auto-VAD) nói câu trả lời
  └─ Audio (WebM/WAV) gửi lên Backend / AI-Service (WebSocket hoặc REST Multipart)
       ├─ STT Model (Whisper / Deepgram) -> Transcript + Word Timestamps
       ├─ Fluency Analyzer (Tầng 1) -> { wpm, pause_ratio, filler_count }
       └─ Interviewer Agent (Gemini 2.5 Flash):
            Đọc: [CV + JD + Lịch sử hội thoại + Câu trả lời mới]
            Quyết định hành động:
              - FOLLOW_UP (đào sâu điểm mờ trong CV hoặc câu trả lời chưa rõ)
              - NEXT_TOPIC (chuyển sang phần tiếp theo theo State Machine)
              - END_INTERVIEW (đã đủ 5–7 câu)
            Sinh câu phản hồi ngắn gọn tự nhiên (giọng văn nói)
       └─ TTS Model (ElevenLabs / Azure / Edge-TTS) -> Audio stream trả về Frontend
Frontend hiển thị phụ đề live + tự động phát giọng nói Interviewer Agent

[3. Kết thúc & Đánh giá Độc lập (Post-Interview Evaluation)]
Khi sinh viên nhấn "Kết thúc phỏng vấn" hoặc Interviewer Agent phát tín hiệu END_INTERVIEW:
  └─ Evaluator Agent (Agent độc lập - Gemini 2.5 Pro / Flash):
       Đọc toàn bộ: [Full Transcript + Acoustic Metrics từng lượt + CV + JD]
       Thực hiện:
         1. Chấm 4 trụ cột: Fluency, Clarity, Technical Fit (JD), CV Grounding
         2. Phân tích chi tiết từng cặp Hỏi–Đáp (Question-by-Question Review)
         3. Chỉ ra lỗ hổng kiến thức & gợi ý câu trả lời mẫu tốt hơn
       Lưu DB & trả về Báo cáo Tổng kết cho sinh viên
```

### 3.2. Thiết kế 2 Agent Tách biệt

1. **`Interviewer Agent` (Vai trò: Nhà tuyển dụng kỹ thuật / HR):**
   - **State Machine 5 giai đoạn:**
     1. `GREETING_WARMUP` (1 câu): Chào hỏi theo tên sinh viên & vị trí ứng tuyển, hỏi giới thiệu nhanh.
     2. `CV_DEEP_DIVE` (2 câu): Nhắm thẳng vào 1–2 dự án hoặc kỹ năng nổi bật ghi trong **CV**, kiểm tra sinh viên có thực sự làm không.
     3. `JD_TECHNICAL` (2–3 câu): Hỏi kiến thức chuyên môn/kỹ thuật bắt buộc trong **JD** (đặc biệt các skill có trong JD mà CV chưa thể hiện rõ).
     4. `BEHAVIORAL_STAR` (1 câu): Tình huống làm việc nhóm / giải quyết vấn đề.
     5. `CLOSING` (1 câu): Cho sinh viên đặt câu hỏi ngược lại hoặc kết thúc chuyên nghiệp.
   - **Nguyên tắc Prompt:** Câu trả lời của Interviewer Agent phải **ngắn gọn (2–4 câu), tự nhiên như văn nói**, không dùng bullet point hay markdown vì đầu ra sẽ được đọc thành tiếng qua TTS.

2. **`Evaluator Agent` (Vai trò: Hội đồng đánh giá độc lập cuối buổi):**
   - Chạy **tách biệt hoàn toàn** với context sinh câu hỏi của Interviewer để tránh thiên vị.
   - Đọc toàn bộ `transcript` + chỉ số `fluency_metrics` từ Tầng 1 + `CV` + `JD`.
   - Xuất báo cáo có cấu trúc JSON gồm:
     - `overallScore` (0–10)
     - `subScores`: `{ fluency, clarity, technicalAccuracy, cvConsistency }`
     - `acousticSummary`: `{ avgWpm, totalFillerWords, longPausesCount }`
     - `turnFeedbacks[]`: Nhận xét riêng cho từng câu trả lời của sinh viên + gợi ý cách trả lời rành mạch hơn.
     - `actionPlan[]`: 3–5 đầu mục cần ôn tập trước buổi phỏng vấn thật với doanh nghiệp.

---

## 4. Thiết kế Database, Backend (.NET) & AI-Service (FastAPI)

### 4.1. Database Schema (`SmartOjt.DAL`)
Thêm 3 bảng mới (Migration mới trên PostgreSQL/EF Core):
- `MockInterviewSessions`: `SessionId`, `StudentProfileId`, `InterviewId` (nullable), `ApplicationId` (nullable), `TargetRole`, `CvSnapshotJson`, `JdSnapshotJson`, `Status` (`IN_PROGRESS`, `COMPLETED`, `ABANDONED`), `CurrentStage`, `StartedAt`, `EndedAt`.
- `MockInterviewTurns`: `TurnId`, `SessionId`, `TurnOrder`, `Speaker` (`AI` | `STUDENT`), `TranscriptText`, `AudioUrl` (nullable), `DurationMs`, `Wpm`, `PauseCount`, `FillerCount`, `FluencyScore`, `CreatedAt`.
- `MockInterviewEvaluations`: `EvaluationId`, `SessionId`, `OverallScore`, `FluencyScore`, `ClarityScore`, `TechnicalScore`, `CvConsistencyScore`, `SummaryFeedback`, `TurnBreakdownsJson`, `ImprovementPlanJson`, `ModelVersion`, `CreatedAt`.

### 4.2. Endpoints Backend (.NET — `MockInterviewController.cs`)
- `POST /api/student/mock-interviews/sessions`: Tạo phiên mới từ `interviewId` hoặc `applicationId` (tự động load CV & JD từ DB), trả về `sessionId`, câu chào đầu tiên và audio TTS.
- `POST /api/student/mock-interviews/sessions/{sessionId}/turns` (`multipart/form-data`): Nhận file audio trả lời của sinh viên → gọi `ai-service` (STT + Fluency + Interviewer Agent + TTS) → lưu turn vào DB → trả về transcript của sinh viên, chỉ số fluency nhanh, câu hỏi tiếp theo của AI (text + audio base64/stream).
- `POST /api/student/mock-interviews/sessions/{sessionId}/complete`: Kích hoạt **Evaluator Agent** đọc toàn bộ phiên → lưu `MockInterviewEvaluations` → trả về báo cáo chi tiết.
- `GET /api/student/mock-interviews/sessions/{sessionId}`: Xem lại chi tiết phiên & báo cáo đánh giá.

### 4.3. Endpoints AI-Service (`ai-service/app/api/mock_interview.py`)
- `POST /internal/mock-interview/start`: Nhận `cv_text`, `jd_text`, `student_name`, `role_title` → sinh lời chào + câu hỏi đầu tiên + audio TTS.
- `POST /internal/mock-interview/turn`: Nhận `audio_bytes` + `history` + `cv_text` + `jd_text` + `current_stage`:
  1. Chạy **STT** (`stt_client.py`) → lấy text + word timestamps.
  2. Chạy **Fluency Analyzer** (`fluency_scorer.py`) → tính WPM, pause, filler words.
  3. Chạy **Interviewer Agent** (`interviewer_agent.py`) → sinh câu hỏi tiếp theo + stage mới.
  4. Chạy **TTS** (`tts_client.py`) → tổng hợp giọng nói cho câu hỏi tiếp theo.
- `POST /internal/mock-interview/evaluate`: Nhận toàn bộ `turns[]` (kèm acoustic metrics) + `cv_text` + `jd_text` → chạy **Evaluator Agent** (`evaluator_agent.py`) → trả về JSON báo cáo đánh giá.

---

## 5. Thiết kế Giao diện Người dùng (Frontend `/student/interviews`)

1. **Tại trang `/student/interviews`:**
   - Giữ nguyên lịch tuần để sinh viên xem và xác nhận lịch phỏng vấn thật.
   - Nút **"Luyện phỏng vấn với AI"** trên toolbar (và nút **"Luyện PV AI"** trên từng thẻ lịch phỏng vấn) sẽ mở **Phòng Phỏng vấn Ảo (Voice Interview Room)** (dạng Fullscreen Modal hoặc route `/student/interviews/practice/:sessionId`).
2. **Trong Phòng Phỏng vấn Ảo:**
   - **Pre-flight Check:** Kiểm tra quyền Microphone, chọn ngôn ngữ phỏng vấn (`Tiếng Việt` / `English`), hiển thị tóm tắt CV & JD đang dùng làm ngữ cảnh.
   - **Khu vực Giao tiếp Trực tiếp:**
     - Avatar AI Interviewer với hiệu ứng sóng âm khi đang nói (TTS playback).
     - Nút **Micro (Giữ để nói / Bấm để bắt đầu-dừng)** kèm bộ đếm thời gian và sóng âm đầu vào của sinh viên.
     - **Live Transcript (Phụ đề hội thoại):** Hiển thị luân phiên câu hỏi của AI và câu trả lời vừa nhận diện được từ STT.
     - Thanh tiến trình giai đoạn (`Chào hỏi → Hỏi CV → Chuyên môn JD → Tình huống → Tổng kết`).
   - **Màn hình Báo cáo Cuối buổi (Evaluator Agent Output):**
     - Radar/Bar chart 4 chỉ số: **Độ trôi chảy (Fluency)**, **Độ rành mạch (Clarity)**, **Chuyên môn (Technical)**, **Khớp CV (CV Alignment)**.
     - Thông số giọng nói: Tốc độ nói trung bình (`WPM`), số lần ngập ngừng/ngắt quãng dài.
     - Danh sách **Phân tích từng câu hỏi** (Câu hỏi AI ↔ Câu trả lời của bạn ↔ Nhận xét & Gợi ý trả lời rành mạch hơn).

---

## 6. Lộ trình Triển khai (Implementation Roadmap)

- **Phase 1 — Hạ tầng Voice & Fluency trong `ai-service` (2–3 ngày):**
  - Xây dựng `stt_client.py` (Groq/OpenAI Whisper với word timestamps) và `tts_client.py` (Azure Neural TTS / ElevenLabs + Edge-TTS fallback).
  - Xây dựng `fluency_scorer.py` (tính WPM, pause ratio, filler words từ word timestamps).
- **Phase 2 — Multi-Agent Pipeline (`Interviewer` & `Evaluator`) (2–3 ngày):**
  - Viết prompt & state machine cho `Interviewer Agent` (grounded trên CV + JD, văn phong nói tự nhiên).
  - Viết `Evaluator Agent` độc lập đọc toàn bộ transcript + acoustic metrics và xuất JSON rubric.
  - Viết unit test mock audio/transcript trong `ai-service/tests/`.
- **Phase 3 — Backend .NET Persistence & Orchestration (1–2 ngày):**
  - Thêm 3 bảng `MockInterview*` + EF Core migration.
  - Tạo `MockInterviewController` & `MockInterviewService` kết nối DB (lấy CV, JD) với `ai-service`.
- **Phase 4 — Frontend Voice Room & Report UI (2–3 ngày):**
  - Xây dựng `MediaRecorder` / Web Audio API hook thu âm từ mic (WebM/WAV) + Audio player phát TTS tự động.
  - Xây dựng giao diện Phòng phỏng vấn trực tiếp & Màn hình Báo cáo đánh giá cuối buổi, nối với nút **"Luyện phỏng vấn với AI"** trên `/student/interviews`.

---

## 7. Rủi ro Kỹ thuật & Biện pháp Kiểm soát

- **Độ trễ khứ hồi (Round-trip Latency):** Chuỗi `STT → LLM → TTS` có thể mất 2–4 giây nếu xử lý tuần tự. *Giải pháp:* Dùng Groq Whisper (siêu nhanh < 0.5s), Gemini 2.5 Flash cho Interviewer Agent, và giới hạn câu hỏi Interviewer ngắn gọn để TTS sinh audio nhanh.
- **Môi trường không có Mic / Trình duyệt chặn quyền:** *Giải pháp:* Kiểm tra `navigator.mediaDevices` ở bước Pre-flight và cung cấp thông báo hướng dẫn cấp quyền rõ ràng (kèm fallback nhập text chỉ khi thiết bị không có mic).
- **Ngưỡng chi phí & Rate Limit API TTS/STT:** *Giải pháp:* Giới hạn tối đa số lượt/phiên (ví dụ 8–10 lượt), giới hạn thời lượng ghi âm mỗi lượt (tối đa 90 giây), và lưu cache audio câu chào mặc định.
