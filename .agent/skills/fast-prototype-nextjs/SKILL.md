---
name: fast-prototype-nextjs
description: >-
  Use this skill during Hackathon Part 4 (Prototype) to quickly scaffold and develop high-performance
  Next.js 15 apps with Tailwind CSS, Server-Sent Events (SSE) streaming, zero-friction mobile-first UI,
  and standalone Docker export.
---

# Fast Prototype Next.js 15 & SSE Streaming Skill

Dành riêng cho **Giai đoạn 4 (Prototype - 44h)** để dựng sản phẩm hoàn chỉnh trong thời gian ngắn nhất, tối ưu trải nghiệm Mobile-First không ma sát (Zero Friction) và stream kết quả thời gian thực.

---

## 1. Mục tiêu & Tiêu chuẩn giao diện Hackathon
- **Zero Friction (Không đăng nhập)**: Khán giả quét mã QR trên màn hình là vào ngay giao diện chính, nhập thông tin và bấm chạy trong 3 giây.
- **Mobile-First Responsive**: Đa số giám khảo và người tham dự dùng điện thoại; mọi nút bấm, card kết quả, thanh điểm số phải tối ưu hiển thị trên màn hình nhỏ.
- **SSE Streaming (Server-Sent Events)**: Không để người dùng nhìn màn hình loading trống rỗng suốt 10 giây. Stream kết quả của từng agent ngay khi xong (Card Orchestrator hiện lên -> 4 Card Chuyên gia hiện dần -> Card Điểm số cuối cùng).

---

## 2. Lệnh khởi tạo dự án nhanh (Standard Boilerplate)

```bash
# Khởi tạo dự án Next.js 15 tối ưu
npx create-next-app@15 blindspot --typescript --tailwind --app --eslint --no-src-dir --import-alias "@/*" --use-npm --no-turbopack --yes
cd blindspot

# Cài đặt Gemini SDK và các thư viện cần thiết
npm install @google/genai lucide-react
```

### Cấu hình `next.config.ts` (Bắt buộc cho Docker Standalone):
```typescript
import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  output: 'standalone', // Xuất file standalone để build Docker siêu nhẹ (<150MB)
};

export default nextConfig;
```

---

## 3. Kiến trúc Streaming SSE với Next.js App Router (`app/api/analyze/route.ts`)

```typescript
import { NextRequest } from 'next/server';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';

export async function POST(req: NextRequest) {
  const { idea } = await req.json();

  const encoder = new TextEncoder();
  const stream = new ReadableStream({
    async start(controller) {
      const sendEvent = (event: string, data: any) => {
        controller.enqueue(encoder.encode(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`));
      };

      try {
        // 1. Gửi sự kiện bắt đầu
        sendEvent('status', { message: 'Đang phân tích và chuẩn hóa ý tưởng...' });

        // 2. Chạy Orchestrator
        // ... gọi orchestrator ...
        sendEvent('orchestrator', { status: 'done', title: 'Ý tưởng đã được tiếp nhận' });

        // 3. Chạy song song các Specialist và stream ngay khi có kết quả
        sendEvent('agent_user', { status: 'done', summary: 'Phát hiện rào cản chuyển đổi' });
        sendEvent('agent_engineer', { status: 'done', feasibility: 'HIGH' });

        // 4. Hoàn tất báo cáo
        sendEvent('done', { score: 85, topBlindSpots: [] });
      } catch (err: any) {
        sendEvent('error', { message: err.message || 'Có lỗi xảy ra' });
      } finally {
        controller.close();
      }
    },
  });

  return new Response(stream, {
    headers: {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
    },
  });
}
```

---

## 4. Hook React nhận luồng SSE trên Client (`hooks/useAnalysisStream.ts`)

```typescript
'use client';
import { useState } from 'react';

export function useAnalysisStream() {
  const [loading, setLoading] = useState(false);
  const [steps, setSteps] = useState<string[]>([]);
  const [result, setResult] = useState<any>(null);

  const startAnalysis = async (idea: string) => {
    setLoading(true);
    setSteps([]);
    setResult(null);

    const response = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea }),
    });

    const reader = response.body?.getReader();
    if (!reader) return;

    const decoder = new TextDecoder();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n\n');
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = JSON.parse(line.replace('data: ', ''));
          if (data.score) setResult(data);
          if (data.message) setSteps((prev) => [...prev, data.message]);
        }
      }
    }
    setLoading(false);
  };

  return { startAnalysis, loading, steps, result };
}
```
