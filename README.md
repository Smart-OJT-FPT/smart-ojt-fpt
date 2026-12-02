# SmartOJT – Quản lý ứng tuyển và xác nhận vị trí OJT

| Thư mục | Vai trò |
|---|---|
| `frontend/` | React SPA cho Sinh viên, Đơn vị tiếp nhận, Admin |
| `backend/` | ASP.NET Core 8 Web API (3 lớp + Background Jobs) |
| `ai-service/` | FastAPI: CV Coach, Matching, NL Reschedule, RAG Chat, Interview Assistant |
| `plan/` | Phân tích, ERD, kiến trúc, cấu trúc source |

Chạy hạ tầng local: `cp .env.example .env && docker compose up -d` (SQL Server, Redis, Qdrant).
