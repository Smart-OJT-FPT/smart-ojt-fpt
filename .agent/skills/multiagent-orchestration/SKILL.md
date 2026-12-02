---
name: multiagent-orchestration
description: >-
  Use this skill during Hackathon Part 4 (Prototype) to architect and implement multi-agent pipelines
  using Gemini 2.5 Flash Lite, parallel execution of specialist agents, synthesizer aggregation,
  exponential backoff retry mechanisms, and deterministic mathematical scoring.
---

# Multi-Agent Orchestration & Pipeline Skill

Dành riêng cho **Giai đoạn 4 (Prototype - 44h)** để thiết kế và triển khai kiến trúc điều phối Đa Agent (Multi-Agent Architecture) tốc độ cao, ổn định và không sập khi demo.

---

## 1. Mô hình Kiến trúc 6 Agents chuẩn Hackathon

Hệ thống hoạt động theo mô hình **Orchestrator - Parallel Specialists - Synthesizer - Deterministic Logic**:

```
           [Người dùng gửi Ý tưởng thô]
                       │
                       ▼
             1. ORCHESTRATOR AGENT
        (Chuẩn hóa ý tưởng, Check High-Risk)
                       │
        ┌──────────────┼──────────────┬──────────────┐
        ▼              ▼              ▼              ▼
  2. USER AGENT  3. MARKET AGENT 4. ENGINEER AGENT 5. RESPONSIBLE AGENT
  (Rào cản dùng) (Đối thủ cạnh   (Khả thi 48h,     (Rủi ro đạo đức,
                 tranh & Thay thế) Điểm dễ vỡ)     Cần Human review)
        │              │              │              │
        └──────────────┼──────────────┴──────────────┘
                       │ (Chạy song song Promise.allSettled)
                       ▼
              6. SYNTHESIS AGENT
        (Lọc Top 3 Blind spots & Đề xuất kế hoạch 48h)
                       │
                       ▼
             LOGIC CODE (Tất định)
      (Tính điểm Idea Health Score bằng hàm toán học)
```

---

## 2. Nguyên tắc "Vàng" trong Multi-Agent Hackathon

1. **Chạy song song (Parallelism)**: Các Specialist Agents (User, Market, Engineer, Responsible) không phụ thuộc nhau. Bắt buộc dùng `Promise.allSettled()` hoặc luồng bất đồng bộ để chạy đồng thời, rút ngắn thời gian xử lý tổng thể xuống dưới **7 giây**.
2. **Deterministic Scoring (Không để LLM chấm điểm)**:
   - *Sai lầm lớn nhất*: Hỏi LLM *"Hãy chấm điểm ý tưởng này từ 0 đến 100"*. LLM sẽ bịa ra con số ngẫu nhiên không có căn cứ.
   - *Cách làm đúng*: LLM chỉ xuất ra các sự thật có cấu trúc (ví dụ: `feasibility48h: 'LOW'`, `highRiskDomain: true`, `highSeveritySpotsCount: 2`). Một hàm TypeScript cố định sẽ trừ/cộng điểm cụ thể.
3. **Cơ chế Retry với Exponential Backoff**:
   - Khi có 200 người cùng bấm trong hội trường, Gemini API có thể trả về lỗi `429 Too Many Requests` hoặc `503 Service Unavailable`.
   - Bắt buộc bọc hàm gọi API bằng vòng lặp Retry (tối đa 3 lần) với thời gian chờ tăng dần: 1s -> 2s -> 4s kèm độ lệch ngẫu nhiên (jitter).
4. **Structured JSON Output**:
   - Sử dụng `responseSchema` của Gemini SDK để ép kiểu JSON tuyệt đối, không để AI sinh text tự do gây crash hệ thống parse JSON.

---

## 3. Mã nguồn mẫu TypeScript chuẩn (`lib/orchestrator.ts`)

```typescript
import { GoogleGenAI, Type } from '@google/genai';

// 1. Schema định nghĩa đầu ra của Orchestrator
export const orchestratorSchema = {
  type: Type.OBJECT,
  properties: {
    productName: { type: Type.STRING },
    normalizedIdea: { type: Type.STRING },
    isValidIdea: { type: Type.BOOLEAN },
    highRiskDomain: { type: Type.BOOLEAN },
    targetUser: { type: Type.STRING },
  },
  required: ['productName', 'normalizedIdea', 'isValidIdea', 'highRiskDomain', 'targetUser'],
};

// 2. Hàm gọi Gemini với Exponential Backoff
export async function callWithRetry<T>(fn: () => Promise<T>, retries = 3, delay = 1000): Promise<T> {
  try {
    return await fn();
  } catch (error: any) {
    if (retries <= 0) throw error;
    const isRateLimit = error?.status === 429 || error?.message?.includes('RESOURCE_EXHAUSTED');
    const waitTime = isRateLimit ? delay * 2 : delay;
    console.warn(`[Gemini API Warning] Thử lại sau ${waitTime}ms... Còn ${retries} lần.`);
    await new Promise((res) => setTimeout(res, waitTime + Math.random() * 500));
    return callWithRetry(fn, retries - 1, waitTime);
  }
}

// 3. Hàm tính điểm tất định (Deterministic Score Function)
export function computeScore(
  highRiskDomain: boolean,
  feasibility: 'HIGH' | 'MEDIUM' | 'LOW',
  highSpotsCount: number
): { total: number; breakdown: { label: string; points: number }[] } {
  let total = 80; // Điểm xuất phát cơ sở
  const breakdown: { label: string; points: number }[] = [];

  if (highRiskDomain) {
    total -= 10;
    breakdown.push({ label: 'Thuộc lĩnh vực rủi ro cao (Cần Human-in-the-loop)', points: -10 });
  }

  if (feasibility === 'LOW') {
    total -= 15;
    breakdown.push({ label: 'Độ khả thi kỹ thuật trong 48h thấp', points: -15 });
  } else if (feasibility === 'HIGH') {
    total += 10;
    breakdown.push({ label: 'Độ khả thi kỹ thuật trong 48h cao', points: 10 });
  }

  if (highSpotsCount > 0) {
    const penalty = highSpotsCount * 6;
    total -= penalty;
    breakdown.push({ label: `Có ${highSpotsCount} điểm mù mức độ nghiêm trọng (HIGH)`, points: -penalty });
  }

  total = Math.max(0, Math.min(100, total));
  return { total, breakdown };
}
```
