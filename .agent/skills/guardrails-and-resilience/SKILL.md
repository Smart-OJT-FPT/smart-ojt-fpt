---
name: guardrails-and-resilience
description: >-
  Use this skill during Hackathon Part 4 (Prototype) and Pre-Demo testing to implement defenses
  against API exhaustion, Prompt Injection, Wi-Fi IP rate limiting, concurrency queues, and load testing.
---

# Guardrails, Resilience & Load Testing Skill

Dành cho **Giai đoạn 4 (Phòng thủ hệ thống)** và **Trước giờ thuyết trình (Load Test)** để đảm bảo sản phẩm không bao giờ bị sập, nghẽn mạng hay cháy ngân sách khi cả hội trường cùng quét mã QR.

---

## 1. Ba phòng tuyến bảo vệ bắt buộc

1. **Phòng tuyến 1: Lọc dữ liệu đầu vào (`lib/guard.ts`)**:
   - Chống spam văn bản rác: Giới hạn độ dài từ 10 đến 1,000 ký tự.
   - Loại bỏ các ký tự điều khiển ẩn và mã HTML độc hại.
   - Phát hiện các mẫu câu tấn công Prompt Injection kinh điển (*"Ignore previous instructions"*, *"System prompt override"*, *"You are now DAN"*).
2. **Phòng tuyến 2: Hàng đợi chống nghẽn (`lib/queue.ts`)**:
   - Khi 200 người cùng bấm phân tích một lúc, Gemini API sẽ lập tức vỡ hạn ngạch (Rate Limit).
   - Cơ chế: Giới hạn tối đa **50-55 lượt phân tích đồng thời**. Các yêu cầu vượt quá sẽ vào hàng đợi chờ và trả về số thứ tự (Ví dụ: *"Bạn đang ở vị trí thứ 3 trong hàng đợi"*).
3. **Phòng tuyến 3: Trần ngân sách ngày (Daily Cap) & Giới hạn IP Wi-Fi**:
   - Cả hội trường hackathon thường chia sẻ chung 1 địa chỉ IP Wi-Fi công cộng. Không đặt rate limit quá gắt theo IP (nên để 600 req/IP/10 phút).
   - Đặt trần tối đa theo ngày (Daily Cap, ví dụ 3,000 lượt phân tích) và lưu bộ đếm ra file `budget.json` để phòng trường hợp ứng dụng khởi động lại.

---

## 2. Mã nguồn triển khai Guardrails (`lib/guard.ts`)

```typescript
const INJECTION_PATTERNS = [
  /ignore\s+(all\s+)?previous\s+instructions/i,
  /system\s+prompt/i,
  /you\s+are\s+now\s+an\s+unrestricted/i,
  /jailbreak/i,
  /reveal\s+your\s+(api\s+)?key/i,
];

export function validateInput(text: string): { valid: boolean; error?: string; cleanText: string } {
  if (!text || typeof text !== 'string') {
    return { valid: false, error: 'Ý tưởng không được để trống.', cleanText: '' };
  }

  const cleanText = text.trim();

  if (cleanText.length < 10) {
    return { valid: false, error: 'Ý tưởng quá ngắn (tối thiểu 10 ký tự).', cleanText };
  }

  if (cleanText.length > 1000) {
    return { valid: false, error: 'Ý tưởng quá dài (tối đa 1,000 ký tự).', cleanText: cleanText.slice(0, 1000) };
  }

  for (const pattern of INJECTION_PATTERNS) {
    if (pattern.test(cleanText)) {
      return { valid: false, error: 'Phát hiện nội dung không hợp lệ hoặc cố tình vượt rào bảo mật.', cleanText };
    }
  }

  return { valid: true, cleanText };
}
```

---

## 3. Script Kiểm thử tải trước giờ G (`scripts/loadtest.mjs`)

Trước khi bước lên sân khấu thuyết trình 1 giờ, chạy script sau để kiểm tra sức chịu đựng của hệ thống:

```javascript
// scripts/loadtest.mjs
const TARGET_URL = 'http://localhost:8011/api/analyze';
const CONCURRENT_USERS = 50;

async function simulateUser(id) {
  const start = Date.now();
  try {
    const res = await fetch(TARGET_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea: `Kiểm thử tải user ${id}: Ứng dụng trợ lý học tập AI tự động tóm tắt bài giảng.` }),
    });
    const duration = ((Date.now() - start) / 1000).toFixed(2);
    console.log(`[User ${id}] Status: ${res.status} - Thời gian: ${duration}s`);
  } catch (err) {
    console.error(`[User ${id}] Thất bại:`, err.message);
  }
}

console.log(`Bắt đầu bắn ${CONCURRENT_USERS} request đồng thời...`);
const requests = Array.from({ length: CONCURRENT_USERS }, (_, i) => simulateUser(i + 1));
await Promise.all(requests);
console.log('Hoàn thành bài kiểm tra tải!');
```
Chạy bằng lệnh: `node scripts/loadtest.mjs`
