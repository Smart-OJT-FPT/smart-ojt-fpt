# SmartOJT – Quản lý ứng tuyển và xác nhận vị trí OJT

| Thư mục | Vai trò |
|---|---|
| `frontend/` | React SPA cho Sinh viên, Đơn vị tiếp nhận, Admin |
| `backend/` | ASP.NET Core 8 Web API (3 lớp + Background Jobs) |
| `ai-service/` | FastAPI: CV Coach, Matching, NL Reschedule, RAG Chat, Interview Assistant |
| `database/` | SQL Server Database-First: `schema/` (28 bảng, 273 cột), `seed/`, tool `setup.ps1` / `setup.sh` |
| `plan/` | Phân tích, ERD, kiến trúc, cấu trúc source |

Chạy hạ tầng local: `cp .env.example .env && docker compose up -d` (SQL Server, Redis, Qdrant).  
Dựng database & đổ seed SQL Server: `.\database\setup.ps1` (Windows) hoặc `./database/setup.sh` (macOS/Linux).
