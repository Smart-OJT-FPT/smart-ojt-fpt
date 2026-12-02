---
name: docker-deploy-caddy
description: >-
  Use this skill during Hackathon Part 0 (Prepare) and Part 4 (Final Deployment) to configure
  multi-stage Docker builds for Next.js standalone, docker-compose orchestration, GCP Compute Engine VM,
  and Caddy reverse proxy with automatic HTTPS SSL in under 5 minutes.
---

# Docker, Cloud VM & Caddy HTTPS Deployment Skill

Dành cho **Giai đoạn 0 (Chuẩn bị hạ tầng trước 48h)** và **Giai đoạn 4 (Triển khai chính thức)** để đưa ứng dụng lên tên miền công khai với chứng chỉ bảo mật HTTPS màu xanh.

---

## 1. Kiến trúc Triển khai Sản phẩm

```
 [Trình duyệt / Điện thoại Người dùng]
                 │ HTTPS (Port 443)
                 ▼
          CADDY REVERSE PROXY
   (Tự động xin & cấp mới SSL Let's Encrypt)
                 │ HTTP (Port 8011)
                 ▼
       DOCKER CONTAINER NEXT.JS
   (Node 22 Standalone Runner <150MB)
```

---

## 2. File cấu hình Dockerfile đa tầng (`Dockerfile`)

Tối ưu dung lượng từ >1GB xuống còn dưới 150MB:

```dockerfile
# Stage 1: Build source
FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Production runner siêu nhẹ
FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV PORT=8011
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
EXPOSE 8011
CMD ["node", "server.js"]
```

---

## 3. File `docker-compose.yml`

```yaml
services:
  app:
    build: .
    ports:
      - "127.0.0.1:8011:8011"
    restart: always
    env_file:
      - .env.local
```

---

## 4. Cấu hình Caddy Reverse Proxy (`/etc/caddy/Caddyfile`)

Caddy tự động xử lý toàn bộ chứng chỉ HTTPS mà không cần cấu hình Certbot hay Nginx phức tạp:

```caddyfile
your-domain.com {
    reverse_proxy 127.0.0.1:8011
}
```

### Các lệnh quản trị Caddy nhanh trên máy chủ:
- Nạp lại cấu hình: `sudo systemctl reload caddy`
- Xem log truy cập: `sudo journalctl -u caddy -f`

---

## 5. Checklist Thiết lập GCP Compute Engine trước giờ thi (Part 0)
1. **Loại máy ảo**: `e2-standard-2` (2 vCPU, 8GB RAM, Debian 13, ổ đĩa 20GB SSD).
2. **Khu vực (Zone)**: `asia-southeast1` (Singapore) để đường truyền về Việt Nam có độ trễ thấp nhất.
3. **Cấu hình Mạng (VPC)**: Đổi External IP sang **Static IP** để tránh bị đổi IP khi restart.
4. **Tường lửa (Firewall)**: Tích chọn **Allow HTTP** (80) và **Allow HTTPS** (443).
5. **DNS**: Trỏ bản ghi `A` của tên miền về Static IP của máy ảo.
6. **Budget Alert**: Đặt cảnh báo ngân sách ở mức $8 (~200,000 VNĐ) để tránh rủi ro chi phí phát sinh.
