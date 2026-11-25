# Trang Admin – VeriCite (`/admin`)

Khu vực quản trị dành cho tài khoản có `role = admin`. Route được bọc bởi `AdminGuard` và `AdminLayout` (sidebar riêng) trong `frontend/src/App.tsx`. Phía backend dùng `get_current_admin_user` trong `backend/app/api/deps.py` và trả 403 nếu không phải admin.

## Tài khoản mặc định (Dev / Demo)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| `admin` | `admin@vericite.edu` | `admin123` |
| `admin` | `phong.vo@university.edu` | `password123` |
| `lecturer` | `lecturer@university.edu` | `password123` |
| `student` | `student.a@university.edu` | `password123` |

Đây là mật khẩu mặc định chỉ dùng cho môi trường phát triển/demo (`scripts/seed_users.py`). Bắt buộc đổi trước khi triển khai thực tế.

## Danh sách trang

| # | Trang | Đường dẫn | File |
|---|---|---|---|
| 1 | Admin Dashboard | `/admin` | `AdminDashboard.tsx` |
| 2 | Analytics | `/admin/analytics` | `AdminAnalytics.tsx` |
| 3 | Users | `/admin/users` | `AdminUsers.tsx` |
| 4 | User Detail | `/admin/users/:id` | `AdminUserDetail.tsx` |
| 5 | Documents | `/admin/documents` | `AdminDocuments.tsx` |
| 6 | Reports | `/admin/reports` | `AdminReports.tsx` |
| 7 | Pipeline | `/admin/pipeline` | `AdminPipeline.tsx` |
| 8 | Audit Logs | `/admin/audit-logs` | `AdminAuditLogs.tsx` |
| 9 | Settings | `/admin/settings` | `AdminSettings.tsx` |

## Đồng bộ thời gian thực

Toàn bộ dữ liệu lấy từ backend, **không còn mock data** (đã xóa `adminMockData.ts` và cờ `VITE_USE_MOCK`).

Cơ chế (hook `frontend/src/hooks/useLiveData.ts`):

1. **Push qua SSE (chính)**: backend phát `GET /api/v1/admin/events` (chỉ admin, xác thực bằng `?token=` vì `EventSource` không gửi được header). Mỗi khi dữ liệu thay đổi, server phát danh sách *topic*; trang nào đăng ký topic đó sẽ tải lại ngay (debounce 300 ms). Một `EventSource` dùng chung cho mọi trang (`services/adminEvents.ts`), tự reconnect.
2. **Polling dự phòng**: vẫn poll theo chu kỳ bên dưới, tạm dừng khi tab bị ẩn và tải lại khi quay lại tab.
3. **Nút Refresh** (`RefreshControl`) trên mọi trang: tải lại thủ công, hiển thị "Live (push)" khi SSE đang kết nối, "Live" khi chỉ polling, "Offline" khi lỗi, cùng "Updated x ago".

| Trang | Topic SSE | Polling dự phòng |
|---|---|---|
| Dashboard | documents, users, pipeline | 15s |
| Analytics | documents | 30s |
| Users | users | 15s |
| User Detail | users, documents, audit | 15s |
| Documents | documents, users | 15s |
| Reports | documents | 15s |
| Pipeline | pipeline | 3s khi có job chạy, 10s khi rảnh |
| Audit Logs | audit | 10s |
| Settings | – | chỉ nút Refresh (tránh ghi đè thay đổi chưa lưu; hỏi xác nhận nếu đang sửa dở) |

Topic được phát tự động bởi lớp bọc `DocumentStore` (mọi hàm ghi như `save_document`, `update_user`, `log_audit`, `update_system_settings`…) và `JobManager` (khi job đổi trạng thái).

## Chức năng từng trang

### 1. Admin Dashboard – `/admin`
Tổng quan toàn hệ thống.
- 4 thẻ KPI: Total Users, Total Documents, Citations Analyzed, Avg Integrity Score.
- Biểu đồ tròn Citation Quality Breakdown (Verified, Suspicious, Hallucinated, Unverifiable).
- Biểu đồ vùng Upload Activity 7 ngày gần nhất.
- Khối System Status lấy **sức khỏe thật** từ `/admin/pipeline`; số job đang chạy là số thật.
- Recent Issues: tài liệu có vấn đề, kèm điểm integrity.
- Liên kết nhanh sang `/admin/pipeline` và `/admin/documents`.

### 2. Analytics – `/admin/analytics`
Biểu đồ recharts về hoạt động hệ thống, chọn khoảng thời gian (range) và tính từ dữ liệu thật.

### 3. Users – `/admin/users`
- Danh sách, tìm kiếm, lọc, phân trang.
- Tạo user, sửa (tên, khoa, role, trạng thái), reset mật khẩu (sinh mật khẩu tạm).
- Xóa user, có thể **chuyển tài liệu sang user khác** (`transfer_to`) hoặc xóa luôn tài liệu.
- Admin không thể tự khóa, tự xóa hoặc tự hạ quyền của chính mình.

### 4. User Detail – `/admin/users/:id`
- Thông tin, thống kê, tài liệu và hoạt động của user.
- Khóa/mở khóa, sửa thông tin, đổi role, reset mật khẩu.
- Xóa user: modal có ô chọn **"Transfer documents to"** (danh sách user đang active, trừ chính user bị xóa). Để trống = xóa luôn tài liệu và report, có cảnh báo đỏ.

### 5. Documents – `/admin/documents`
- Danh sách có lọc, tìm kiếm, phân trang.
- Xóa từng tài liệu hoặc hàng loạt (xóa luôn report liên quan).
- Gán lại chủ sở hữu (Assign Owner).

### 6. Reports – `/admin/reports`
- Danh sách flagged citations, lọc theo trạng thái/mức độ.
- Ghi đè (override) kết quả đánh giá của một citation. Tạm dừng tự làm mới khi đang mở một citation.

### 7. Pipeline – `/admin/pipeline`
- **Sức khỏe thật**: kiểm tra từng module (PDF Parser, Reference Validator, Neuro Checker, Decision Engine) và ping nguồn ngoài (Crossref, OpenAlex, Semantic Scholar), cache 60 giây.
- Danh sách job và hủy job (Cancel).
- Job được **lưu bền vững** (xem phần Job bền vững).

### 8. Audit Logs – `/admin/audit-logs`
Nhật ký hành động của admin và hệ thống, có tìm kiếm, lọc theo action và phân trang.

### 9. Settings – `/admin/settings`
Lưu vào bảng `system_settings` và **áp dụng ngay không cần restart** (`services/runtime_config.py`):

| Cài đặt | Tác dụng thực tế |
|---|---|
| Max file size | Upload vượt quá bị từ chối 413 |
| Allow public registration | Tắt thì `/auth/register` bị chặn |
| JWT lifespan | Áp dụng cho token cấp mới |
| Similarity threshold (0.2–0.9) | Cập nhật `similarity_checker` và rule engine của pipeline đang chạy |
| Default citation style | Dùng làm style dự phòng khi không tự nhận diện được (`UNKNOWN` = tự động) |
| OpenAlex mailto | Áp dụng cho client OpenAlex và Crossref (polite pool); để trống = dùng giá trị `.env` |
| Semantic Scholar API key | Áp dụng cho client S2; API chỉ trả bản **che (mask)**, gửi lại bản che sẽ không ghi đè key thật |
| Notifications | `notifyOnComplete`: tạo thông báo trong app khi job xong/lỗi. `emailNotificationsEnabled`: gửi email nếu server cấu hình SMTP |

Backend kiểm tra giá trị (ngưỡng ngoài khoảng, style không hợp lệ, mailto sai định dạng → 422). Trang hiển thị cảnh báo khi `smtpConfigured = false`.

## Job bền vững và thông báo

- Job pipeline được ghi vào bảng SQLite `jobs`. Khi backend khởi động lại, các job đang dở được đánh dấu `failed` (interrupted) thay vì mất; lưu giữ 7 ngày.
- Bảng `notifications` + API cho người dùng thường: `GET /api/v1/notifications`, `POST /api/v1/notifications/read`.
- Email: chỉ gửi khi bật `emailNotificationsEnabled` **và** có biến môi trường `SMTP_HOST` (cùng `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_USE_TLS`). Gửi ở thread nền, không chặn pipeline.

## API backend

Endpoint nằm ở `backend/app/api/v1/endpoints/admin.py`, prefix `/api/v1/admin`; frontend gọi qua `frontend/src/services/adminApi.ts`. Bao gồm cả `GET /admin/events` (SSE).

## Test

`backend/tests/test_admin.py` (~25 test mới) bao phủ: áp dụng settings runtime, validation, `smtpConfigured`, reconfigure pipeline và các API client, migration giá trị seed cũ, lưu/khôi phục job, hủy job, thông báo (in-app, bật/tắt, email gating), event bus và sự kiện từ store, xác thực `/admin/events`, bật/tắt đăng ký, giới hạn upload 413, lọc orphan, analytics theo range, lọc flagged, xóa user kèm chuyển tài liệu.

Chạy: `docker exec vericite-backend python -m pytest backend/tests -q --ignore-glob=*benchmark* -k "not slow"` → 284 passed, 2 skipped. Kiểm tra kiểu frontend: `docker exec vericite-frontend npx tsc --noEmit`.

## Hạn chế còn lại

- Email cần tự cấu hình SMTP qua biến môi trường; không có thì chỉ có thông báo trong app.
- Job bị gián đoạn khi restart chỉ được đánh dấu failed, **không tự chạy lại**.
- Kết quả đã cache trong `CacheManager` không bị xóa khi đổi ngưỡng/key; tài liệu mới mới dùng cấu hình mới.
- Semantic Scholar API key lưu dạng văn bản thường trong SQLite.
- Giao diện người dùng cuối chưa có chuông hiển thị thông báo (API đã sẵn sàng).
- Trang Settings không tự cập nhật qua SSE để tránh ghi đè chỉnh sửa chưa lưu.
- SSE dùng chung 1 tiến trình backend (event bus trong bộ nhớ); chạy nhiều worker cần Redis/pub-sub.
