# SmartOJT Database (Database-First · SQL Server)

Thư mục này chứa kịch bản DDL (`schema/`) và dữ liệu khởi tạo (`seed/`) bám sát 1:1 với tài liệu đặc tả:
- `docs/06. Logical Data Model Specification.docx` (28 bảng, 273 cột, 36 quan hệ, 3NF)
- `plan/4. Data Modeling/2. Logical ERD/model_data.py` (nguồn sự thật của cấu trúc bảng/cột)
- `docs/05. Architecture and Deployment.docx` (`Database=SmartOjt`)
- `plan/8. Docs Generators/appendix_data_01.py` (`APPX_A` 40 khóa cấu hình động)
- `plan/0. Current Bussiness/` (`EXTRACTED_TIMELINE.md`, `EXTRACTED_50_ENTERPRISES.md`, `EXTRACTED_GUIDE_FAQ_EVAL.md`)

## Cấu trúc thư mục

```text
database/
├── README.md
├── setup.ps1                          # Tool 1 lệnh cho Windows (tự nhận diện SQL local hoặc Docker)
├── setup.sh                           # Tool 1 lệnh cho macOS / Linux / Git Bash
├── schema/
│   ├── 00_create_database.sql         # Tạo DB [SmartOjt] (Vietnamese_CI_AS)
│   ├── 01_create_tables.sql           # 28 bảng (273 cột, PK, 35 FK, CHECK, DEFAULT)
│   └── 02_constraints_and_indexes.sql # FK vòng thứ hai (D2), Filtered Unique Indexes, Query Indexes
├── seed/
│   ├── 01_seed_system_and_catalog.sql # Admin seed, SystemConfig (25), Major, Skill, OjtTerm, TermMilestone, TermSetting (15)
│   ├── 02_seed_accounts_and_orgs.sql  # Accounts (FEID/Google), StudentProfile, Organization, OrganizationMember, TermEnrollment, CV, JobPosting
│   └── 03_seed_workflow_and_ai.sql    # Application, ApplicationStatusHistory, Interview, Offer, AiAnalysis/Item, KnowledgeDocument, Chat, Notification
└── scripts/
    └── deploy_and_verify.ps1          # Script gốc gọi sqlcmd trực tiếp
```

## Cách chạy 1 lệnh sau khi pull code

### Windows (PowerShell)

```powershell
# Tự động nhận diện Docker 'sqlserver' hoặc SQL Server local (., .\SQLEXPRESS, LocalDB):
.\database\setup.ps1

# Hoặc ép dùng Docker (đọc SA_PASSWORD từ .env):
.\database\setup.ps1 -Docker

# Hoặc xóa tạo lại sạch từ đầu trên SQL Server local:
.\database\setup.ps1 -Server "." -Recreate
```

### macOS / Linux / Git Bash

```bash
chmod +x ./database/setup.sh

# Tự động nhận diện Docker 'sqlserver' (không cần cài sqlcmd trên máy host) hoặc host sqlcmd:
./database/setup.sh

# Hoặc xóa tạo lại sạch từ đầu với Docker:
./database/setup.sh --docker --recreate
```

## Tài khoản doanh nghiệp do admin cấp

Admin tạo doanh nghiệp và nhập email, mật khẩu ban đầu cho người phụ trách. Tài khoản được kích hoạt ngay và không bắt buộc đổi mật khẩu lần đầu; người dùng có thể tự đổi mật khẩu khi đã đăng nhập. Thành viên mới chỉ được liên kết với tài khoản doanh nghiệp đã tồn tại, không tự động được cấp tài khoản.

Với database đã có, chạy các cập nhật schema trước đó theo thứ tự, rồi chạy `schema/06_allow_recruiter_password.sql` trên database `SmartOjt`. Script này mở rộng ràng buộc tài khoản dùng mật khẩu cho vai trò doanh nghiệp, không xóa hoặc thay đổi dữ liệu hiện có và có thể chạy lại. Với database tạo mới, `schema/01_create_tables.sql` đã bao gồm ràng buộc này. Sao lưu database trước khi cập nhật theo quy trình của môi trường triển khai.

Ví dụ dùng sqlcmd (kết nối và xác thực theo cấu hình của môi trường):

```powershell
sqlcmd -S <server> -d SmartOjt -E -b -i database/schema/06_allow_recruiter_password.sql
```

Đăng nhập Google và khôi phục mật khẩu khi quên cần được xác định và kiểm thử riêng; thay đổi này không bổ sung luồng quên mật khẩu.

## Reverse-Engineer cho Backend (Database-First EF Core 8)

Sau khi database `SmartOjt` đã được tạo trên SQL Server, `backend/src/SmartOjt.DAL` có thể scaffold entity & `AppDbContext` bằng:

```bash
dotnet ef dbcontext scaffold "Server=.;Database=SmartOjt;Trusted_Connection=True;TrustServerCertificate=True" Microsoft.EntityFrameworkCore.SqlServer -o Entities -c AppDbContext --context-dir Data --use-database-names --force
```
