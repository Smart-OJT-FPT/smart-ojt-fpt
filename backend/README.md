# backend
ASP.NET Core 8 Web API, **3 lớp**, dùng **Entity Framework Core** (SQL Server).

| Project | Lớp | Nội dung |
|---|---|---|
| `SmartOjt.API` | Presentation | Controllers, SignalR Hubs, JWT/phân quyền, Middlewares, DTO, BackgroundJobs (HostedService) |
| `SmartOjt.BLL` | Business Logic | Services theo nghiệp vụ, Rules (BR-01…10), StateMachines, Interfaces, Integrations (Gmail, Cloudinary, Google, FAP, AI-Service) |
| `SmartOjt.DAL` | Data Access | Entities, Enums, `AppDbContext`, EF Configurations, Migrations, Seed, Repositories, Redis cache |

Phụ thuộc một chiều: `API → BLL → DAL`.
