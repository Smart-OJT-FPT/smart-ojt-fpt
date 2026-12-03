# SmartOJT Frontend — chạy nhanh

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173 (nếu bận, Vite tự đổi cổng); proxy /api -> http://localhost:5000
npm run build        # tsc --noEmit + vite build
npm run gen:types    # sinh src/types/api.d.ts từ openapi/openapi.yaml (bản copy docs/08)
```

- Backend khác cổng: `API_TARGET=http://localhost:5099 npm run dev`. Gọi thẳng API: đặt `VITE_API_URL` (xem `.env.example`).
- Đăng nhập Google cần `VITE_GOOGLE_CLIENT_ID`. Dev-login (chỉ `npm run dev`) gọi `POST /api/v1/auth/dev-login` `{ "email": "..." }`
  với tài khoản seed: `sv.se180001@fpt.edu.vn`, `recruiter.org02@ojt-partner.vn`, `qhdn.admin@fe.edu.vn`. Backend cần cung cấp endpoint này khi `ASPNETCORE_ENVIRONMENT=Development` (BR-AUTH-007) và trả cùng dạng với `/auth/feid/login`.
- Phiên: access/refresh token lưu localStorage; 401 → gọi `/auth/refresh` đúng 1 lần.
- Route theo docs/09: `/student/*`, `/recruiter/*`, `/admin/*`; logic ở `src/features/<vai trò>/pages.tsx`, component chung `src/components/ui.tsx`.

## Màn hình đã có (bổ sung)
- Sinh viên: SCR-12 Chatbot (`features/student/chatbot.tsx`): phiên chat RAG, trích dẫn, 👍/👎, 429 khóa nút 30s, 503 banner "Trợ lý AI tạm gián đoạn".
- Admin (`features/admin/pages2.tsx`): SCR-22 `/admin`, SCR-26 `/admin/catalogs`, SCR-27 `/admin/terms`, SCR-28 `/admin/system-config`, SCR-29 `/admin/terms/:termId/eligible-students`, SCR-30 `/admin/knowledge-base`, SCR-31 `/admin/skill-gap`, SCR-32 `/admin/terms/:termId/fap-export`. SCR-23..25 nằm ở `admin/pages.tsx`.
- Thông báo: `lib/signalr.ts` nối `/api/v1/hubs/notifications` (token qua `access_token`); mất kết nối thì polling 30s, đang kết nối vẫn quét nền 120s (backend hiện chưa đẩy sự kiện).
- SCR-21: OpenAPI không có endpoint liệt kê offer của đơn vị nên màn chỉ liệt kê SV đã chốt.
- Sinh viên cần tài khoản FEID trực tiếp qua UI: dùng tab FEID với MSSV và mật khẩu seed `Demo@12345`.
