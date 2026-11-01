# Thiết kế trang Admin – VeriCite

> Phiên bản 2 – viết lại theo code mới trên `master` (JWT, bảng `users`, job SSE, export PDF).

## 1. Hiện trạng dự án

### 1.1 Những gì đã có

| Thành phần                 | Hiện trạng                                                                                                                                                                                          |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Xác thực                   | JWT thật (`core/security.py`, bcrypt + PyJWT), `/auth/login`, `/auth/register`, `/auth/me`, dependency `get_current_user`                                                                  |
| Người dùng                | Bảng`users` (id, name, email, hashed_password, avatar, **role**, department, created_at). Role mặc định `lecturer`. Có `list_users()`, `create_user()`, `get_user_by_id/email()` |
| Dữ liệu theo người dùng | `documents.user_id`; `/documents`, `/history`, `/documents/stats` lọc theo user hiện tại                                                                                                   |
| Tài liệu và báo cáo     | Bảng`documents`, `reports` (JSON blob) trong SQLite, WAL mode, volume Docker bền vững                                                                                                          |
| Phân tích bất đồng bộ  | `POST /documents/upload-async`, `GET /jobs/{job_id}`, `GET /jobs/{job_id}/events` (SSE), `job_manager.py`                                                                                     |
| Báo cáo                    | `GET /reports/{id}`, `GET /reports/{id}/export-pdf`                                                                                                                                               |
| Health                       | `GET /health/pipeline`                                                                                                                                                                              |
| Cài đặt                   | `GET/PUT /settings` – dùng chung toàn hệ thống (biến trong bộ nhớ, `get_mutable_settings`)                                                                                                |
| Thống kê                   | `DocumentStore.aggregate_stats(user_id)` – tổng tài liệu, trích dẫn, verified/suspicious/hallucinated, điểm integrity trung bình                                                           |
| Frontend                     | Login, Register, Dashboard, Documents, AnalysisReport, History, Settings; UI kit`Card`, `StatCard`, `Badge`, `Modal`, `Toast`, `Input`, `Button`, `ProgressBar`, `EmptyState`       |

### 1.2 Khoảng trống cần bổ sung cho admin

| Khoảng trống                                    | Chi tiết                                                                                                                                                                           |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Chưa có phân quyền                            | Cột`role` có nhưng chưa endpoint nào kiểm tra role. Chưa có `require_admin`.                                                                                            |
| Chưa có tài khoản admin                       | Chỉ seed 2 user role`lecturer`.                                                                                                                                                  |
| Không khóa được tài khoản                  | Bảng`users` thiếu cột `status`, `last_login`.                                                                                                                              |
| Không xem được dữ liệu toàn hệ thống     | `list_documents` luôn lọc theo user; `aggregate_stats` có nhánh không lọc nhưng chưa có endpoint. Lưu ý: `user_id IS NULL` hiện được coi là tài liệu chung. |
| Chưa có audit log                               | Không ghi lại ai làm gì.                                                                                                                                                        |
| Chưa quản lý được job                       | `job_manager` chỉ có get và SSE, chưa liệt kê, hủy, chạy lại.                                                                                                            |
| Settings dùng chung nhưng ai cũng sửa được | `PUT /settings` chưa kiểm tra quyền và chưa lưu bền vững.                                                                                                                 |
| Chưa xóa tài liệu                             | `documents` có `ON DELETE CASCADE` sang `reports` nhưng chưa có endpoint xóa.                                                                                            |
| Seed mật khẩu cố định                        | `password123` trong `document_store.py`, cần bỏ khi triển khai thật.                                                                                                        |

## 2. Danh sách trang admin (prefix `/admin`)

| #  | Trang                          | Route                  | Ưu tiên |
| -- | ------------------------------ | ---------------------- | --------- |
| 1  | Admin Dashboard                | `/admin`             | P0        |
| 2  | Quản lý người dùng        | `/admin/users`       | P0        |
| 3  | Chi tiết người dùng        | `/admin/users/:id`   | P2        |
| 4  | Quản lý tài liệu           | `/admin/documents`   | P0        |
| 5  | Báo cáo và trích dẫn      | `/admin/reports`     | P1        |
| 6  | Giám sát job và pipeline    | `/admin/pipeline`    | P1        |
| 7  | Cấu hình hệ thống          | `/admin/settings`    | P0        |
| 8  | Audit log                      | `/admin/audit-logs`  | P1        |
| 9  | Lưu trữ và bảo trì        | `/admin/maintenance` | P2        |
| 10 | Thống kê và xuất báo cáo | `/admin/analytics`   | P2        |

## 3. Chức năng chi tiết từng trang

### 3.1 Admin Dashboard – `/admin`

- Thẻ KPI toàn hệ thống: tổng người dùng, tổng tài liệu, tổng trích dẫn, điểm integrity trung bình.
- Tỷ lệ Verified / Suspicious / Hallucinated.
- Biểu đồ số tài liệu upload theo ngày.
- Danh sách tài liệu có trạng thái lỗi hoặc điểm thấp gần đây.
- Thẻ trạng thái pipeline (từ `/health/pipeline`) và số job đang chạy.
- **Nguồn dữ liệu:** `aggregate_stats()` không truyền `user_id`, thêm endpoint `GET /admin/stats`.
- **Tái dùng:** `StatCard`, `IntegrityRing`, `CitationBadge`.

### 3.2 Quản lý người dùng – `/admin/users`

- Bảng có tìm kiếm theo tên hoặc email, lọc theo role và trạng thái, phân trang.
- Tạo người dùng (băm mật khẩu bằng `hash_password`).
- Sửa tên, khoa, role (`admin`, `lecturer`, `student`).
- Khóa và mở khóa tài khoản.
- Reset mật khẩu (sinh mật khẩu tạm).
- Xóa người dùng (chọn: xóa kèm tài liệu hoặc chuyển tài liệu sang user khác).
- Chặn admin tự khóa hoặc tự hạ quyền của chính mình.
- **API mới:** `GET/POST /admin/users`, `PUT/DELETE /admin/users/{id}`, `POST /admin/users/{id}/reset-password`.
- **DB:** thêm cột `status`, `last_login` vào `users`.

### 3.3 Chi tiết người dùng – `/admin/users/:id`

- Hồ sơ, khoa, ngày tạo, lần đăng nhập cuối.
- Thống kê riêng của user (dùng `aggregate_stats(user_id)`).
- Danh sách tài liệu của user.
- Lịch sử hoạt động từ audit log.

### 3.4 Quản lý tài liệu – `/admin/documents`

- Xem tài liệu của mọi người dùng, thêm cột chủ sở hữu.
- Lọc theo trạng thái, người dùng, khoảng ngày, khoảng điểm integrity; tìm theo tên file.
- Xem báo cáo, tải PDF (`export-pdf`), xóa tài liệu và báo cáo (cascade).
- Gán lại chủ sở hữu cho tài liệu `user_id IS NULL`.
- Thao tác hàng loạt: xóa, xuất PDF.
- **API mới:** `GET /admin/documents` (filter, phân trang), `DELETE /admin/documents/{id}`, `PUT /admin/documents/{id}/owner`.

### 3.5 Báo cáo và trích dẫn – `/admin/reports`

- Duyệt các trích dẫn Suspicious / Hallucinated trên toàn hệ thống.
- Xem chi tiết bằng `CitationDetailDrawer`.
- Override kết quả (ví dụ đánh dấu false positive) kèm lý do và người thực hiện.
- Gắn cờ để review thủ công.
- **Lưu ý:** `reports.report_json` là JSON blob. Override cần bảng `citation_overrides` riêng để không sửa trực tiếp báo cáo gốc.

### 3.6 Giám sát job và pipeline – `/admin/pipeline`

- Danh sách job: đang chạy, hoàn thành, lỗi; thời gian xử lý, tiến độ.
- Hủy job treo, xem log lỗi.
- Trạng thái 4 module: `parser`, `validator`, `neuro_checker`, `decision_engine`; model đã nạp chưa.
- Trạng thái nguồn tra cứu ngoài (CrossRef, OpenAlex, Semantic Scholar) và cache `api_cache`.
- **API mới:** `GET /admin/jobs`, `POST /admin/jobs/{id}/cancel`; mở rộng `/health/pipeline`.
- **Cần thêm:** `job_manager` hỗ trợ liệt kê và hủy job.

### 3.7 Cấu hình hệ thống – `/admin/settings`

- Giới hạn upload: dung lượng tối đa, định dạng (PDF).
- Mặc định: ngưỡng similarity, citation style.
- Thông báo: bật/tắt email và thông báo hoàn tất.
- Bật/tắt đăng ký tài khoản mới (`/auth/register`).
- Thời hạn token JWT (`ACCESS_TOKEN_EXPIRE_MINUTES`).
- Cấu hình nguồn tra cứu (`OPENALEX_MAILTO`, API key Semantic Scholar) – chỉ hiển thị dạng che.
- **Cần làm:** lưu settings bền vững (bảng `system_settings`) và giới hạn `PUT /settings` cho admin.

### 3.8 Audit log – `/admin/audit-logs`

- Ghi nhận: đăng nhập thành công và thất bại, đăng ký, upload, xóa, đổi settings, đổi role, khóa tài khoản, override.
- Lọc theo người dùng, hành động, khoảng thời gian; xuất CSV.
- **Bảng mới:** `audit_logs(id, user_id, action, target_type, target_id, detail, ip, created_at)`.

### 3.9 Thống kê và xuất báo cáo – `/admin/analytics`

- Xu hướng tỷ lệ hallucination theo thời gian, theo khoa.
- Top người dùng upload nhiều nhất.
- Phân bố điểm integrity.
- Xuất CSV hoặc PDF.

## 4. Thay đổi kỹ thuật

### 4.1 Backend

| Hạng mục          | Mô tả                                                                                                                        |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `require_admin`   | Dependency trong`api/deps.py`, dựa trên `get_current_user` và kiểm tra `role == "admin"`, trả 403 nếu không phải |
| Router admin        | `backend/app/api/v1/endpoints/admin.py`, đăng ký prefix `/admin`                                                        |
| Migration`users`  | Thêm cột`status` (active/locked), `last_login` theo kiểu `ALTER TABLE` như migration `user_id` hiện có           |
| Chặn đăng nhập  | `/auth/login` từ chối tài khoản `locked`, cập nhật `last_login`                                                    |
| Seed admin          | Tạo admin đầu tiên từ biến môi trường (`ADMIN_EMAIL`, `ADMIN_PASSWORD`), không hard-code                         |
| `audit_logs`      | Bảng mới và hàm`log_action()` gọi từ các endpoint nhạy cảm                                                          |
| `DocumentStore`   | Thêm`list_all_documents(filter)`, `delete_document`, `update_user`, `delete_user`                                     |
| `system_settings` | Bảng key-value lưu cấu hình bền vững                                                                                     |
| Job manager         | Thêm`list_jobs()` và `cancel_job()`                                                                                      |
| Tính nhất quán   | Thêm`user_id` vào truy vấn có chủ ý, tránh admin vô tình bị lọc theo user                                         |

### 4.2 Frontend

| Hạng mục      | Mô tả                                                                                        |
| --------------- | ---------------------------------------------------------------------------------------------- |
| Route           | `/admin/*` trong `App.tsx`                                                                 |
| `AdminRoute`  | Guard: chưa đăng nhập về`/login`, không phải admin về `/dashboard`                 |
| `AdminLayout` | Sidebar riêng, tái dùng phong cách`MainLayout`                                           |
| Thư mục       | `pages/admin/` cho các trang                                                                |
| Service         | `services/adminApi.ts`; cập nhật `types/index.ts`                                        |
| Component mới  | `DataTable` (lọc, phân trang), `ConfirmDialog`, `RoleBadge`, `StatusBadge`           |
| Tái dùng      | `Card`, `StatCard`, `Modal`, `Toast`, `Input`, `Button`, `Badge`, `EmptyState` |

### 4.3 Bảo mật

- Mọi route `/admin/*` bắt buộc JWT và role admin; kiểm tra ở backend, frontend chỉ ẩn menu.
- Admin không thể tự khóa, tự xóa hoặc tự hạ quyền.
- Không bao giờ trả `hashed_password` qua API (dùng `UserResponse`, không dùng `UserInDB`).
- Ghi audit log cho mọi thao tác ghi.
- Đổi `JWT_SECRET_KEY` mặc định và bỏ mật khẩu seed trước khi triển khai thật.

## 5. Phân quyền (RBAC)

| Hành động                         | admin |          lecturer          | student |
| ------------------------------------ | :---: | :------------------------: | :-----: |
| Upload và xem tài liệu của mình |  ✅  |             ✅             |   ✅   |
| Xem tài liệu của người khác    |  ✅  |             ❌             |   ❌   |
| Xóa tài liệu bất kỳ             |  ✅  |             ❌             |   ❌   |
| Quản lý người dùng              |  ✅  |             ❌             |   ❌   |
| Override kết quả trích dẫn       |  ✅  | ✅ (tài liệu của mình) |   ❌   |
| Đổi cấu hình hệ thống          |  ✅  |             ❌             |   ❌   |
| Xem audit log                        |  ✅  |             ❌             |   ❌   |
| Quản lý job và pipeline           |  ✅  |             ❌             |   ❌   |

## 6. Lộ trình triển khai

| Giai đoạn   | Nội dung                                                                                                                                | Kết quả kiểm chứng                                                                   |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| 1. Nền tảng | `require_admin`, migration `users`, seed admin, chặn login tài khoản khóa, bảng `audit_logs`, `AdminRoute`, `AdminLayout` | User thường gọi`/admin/*` nhận 403; admin vào được                             |
| 2. Cốt lõi  | Trang 1, 2, 4, 7                                                                                                                         | Tạo, khóa user; xem và xóa tài liệu mọi user; settings giữ nguyên sau restart   |
| 3. Vận hành | Trang 5, 6, 8                                                                                                                            | Override có lưu vết; hủy được job; mọi thao tác ghi xuất hiện trong audit log |
| 4. Mở rộng  | Trang 3, 9, 10                                                                                                                           | Backup/restore chạy được; xuất CSV đúng số liệu                                 |

> **Phạm vi gợi ý cho đồ án:** trang 1, 2, 4, 7, 8. Giai đoạn 1 là bắt buộc.

## 7. Kiểm thử cần có

- Unit test `require_admin`: không token (401), user thường (403), admin (200).
- Test tạo, khóa, đổi role, xóa user; test chặn admin tự khóa.
- Test tài khoản bị khóa không đăng nhập được.
- Test lọc và phân trang `/admin/documents`; xóa tài liệu cascade sang `reports`.
- Test audit log được ghi cho từng thao tác ghi.
- Test `UserResponse` không chứa `hashed_password`.
