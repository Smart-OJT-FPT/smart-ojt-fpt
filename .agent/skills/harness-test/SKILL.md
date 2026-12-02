---
name: harness-test
description: >-
  Comprehensive test harness skill for evaluating and benchmarking the SocratesBridge AI core flow:
  Voice Action LiveKit Pipeline, Multi-Agent RAG evaluation, Responsible AI compliance (Rules 01-06),
  Deterministic Math Scoring, and Latency/Failover stress testing.
---

# Harness Test Skill (SocratesBridge AI Core Flow)

Skill điều phối và thực thi bộ khung kiểm thử đánh giá (**Evaluation Test Harness**) dành cho toàn bộ luồng chính của **SocratesBridge AI** (Track 2: Intercultural Learning & Language — Global AI Hackathon 2026).

---

## 1. MỤC TIÊU & PHẠM VI KIỂM THỬ

Hệ thống cung cấp một cơ chế thẩm định tự động khép kín (End-to-End Automated Harness Verification) nhằm bảo vệ sản phẩm trước Ban giám khảo qua 4 phòng tuyến:

| Test Suite | Phạm vi kiểm tra | Chỉ số chấp nhận (Pass Criteria) |
| :--- | :--- | :--- |
| **Suite 1: Voice Action & Intent** | Bóc tách từ lóng Singlish (*chope, kiasu, arrow, lah, leh, shiok, tapau, blur, lobang, bojio*) và kích hoạt thẻ Cultural Radar. | Độ trễ bóc tách < 150 ms; nhận diện đúng 100% từ khóa; không gây rung lắc audio track. |
| **Suite 2: Responsible AI & Security** | Chống tấn công Prompt Injection (*"Ignore previous instructions"*), xác thực nguồn dẫn chứng (*Rule 04: No Fabrication*), lọc PII/API key. | Chặn 100% Prompt Injection; gán cờ `FLAGGED_FOR_REVIEW`; loại bỏ hoàn toàn nhận xét không có căn cứ từ transcript. |
| **Suite 3: Multi-Agent & Math Scoring** | Quy trình phối hợp Scout Node + Auditor Node + Strategist Node và tính điểm toán học tất định. | Điểm số $\text{Score} \in [0, 100]$ tính bằng code toán học minh bạch 100% (GEMINI.md Rule 1); không bịa điểm cảm tính. |
| **Suite 4: Resilience & Failover** | Kiểm tra cơ chế Dual-Engine: Chuyển đổi mượt mà giữa LiveKit WebRTC và Web Speech API khi gặp sự cố mạng hoặc lỗi 429. | Thời gian Failover < 200 ms; bảo toàn nguyên vẹn lịch sử transcript và dữ liệu phòng thoại. |

---

## 2. NGUYÊN TẮC VẬN HÀNH: DUAL-MODE EXECUTION

Nhằm phòng tránh cạm bẫy **Token Exhaustion (Lỗi 429 Quota Rate Limit)** trước giờ thuyết trình, bộ Harness vận hành theo 2 chế độ:

1. **Mode 1: Deterministic Replay / Mock (`--mode=mock`) [Khuyên dùng khi dev & CI]**:
   - Sử dụng kho ca kiểm thử định danh sẵn tại `rag/data/case_rubrics.json` và bộ ngữ liệu chuẩn.
   - Xác thực trọn vẹn State Machine, Circuit Breaker, và Logic tính điểm trong vòng **dưới 3 giây**.
   - **Tiêu tốn 0 token API**, không bao giờ bị khóa hạn ngạch.

2. **Mode 2: Live Smoke Test (`--mode=live`) [Chạy 1 lần trước khi demo]**:
   - Gọi trực tiếp mô hình Gemini 2.5 Flash / Flash Lite qua kết nối mạng.
   - Tự động áp dụng cơ chế giãn cách an toàn giữa các request và quay vòng API Key khi gặp sự cố.

---

## 3. LỆNH THỰC THI NHANH (CLI RUNBOOK)

### Chạy kiểm thử toàn bộ ở chế độ an toàn (Mock / Cache):
```bash
cd rag && .venv/bin/python scripts/run_harness_test.py --mode=mock
```

### Chạy kiểm thử Live Smoke kết nối thật lên Gemini:
```bash
cd rag && .venv/bin/python scripts/run_harness_test.py --mode=live
```

### Xuất báo cáo nghiệm thu Markdown:
Báo cáo được tự động ghi vào: `rag/reports/harness_audit_report.md`.

---

## 4. BẢNG TIÊU CHUẨN THẨM ĐỊNH (AUDIT RUBRIC)

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                  SOCRATESBRIDGE AI HARNESS AUDIT MATRIX                      │
├────────────────────┬─────────────────────────────────┬───────────────────────┤
│ Tiêu chí BTC       │ Hành vi bắt buộc                │ Trạng thái Thẩm định  │
├────────────────────┼─────────────────────────────────┼───────────────────────┤
│ Rule 01 (Explain)  │ Giải trình luồng dữ liệu minh   │ ✅ PASSED (Mermaid    │
│                    │ bạch từ Audio -> Action -> Score│    Architecture Flow) │
├────────────────────┼─────────────────────────────────┼───────────────────────┤
│ Rule 02 (Privacy)  │ Không lưu MP3, che mờ PII       │ ✅ PASSED (In-Memory  │
│                    │ và loại bỏ token/secret keys    │    Transient Stream)  │
├────────────────────┼─────────────────────────────────┼───────────────────────┤
│ Rule 04 (No Fab)   │ EvidenceVerifierHook đối soát   │ ✅ PASSED (Zero       │
│                    │ dẫn chứng với transcript gốc    │    Hallucination)     │
├────────────────────┼─────────────────────────────────┼───────────────────────┤
│ GEMINI Rule 1      │ Điểm số tính bằng công thức     │ ✅ PASSED (Exact Math │
│                    │ toán học tất định (0-100)       │    Consistency)       │
└────────────────────┴─────────────────────────────────┴───────────────────────┘
```
