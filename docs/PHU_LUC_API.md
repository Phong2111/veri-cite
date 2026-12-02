# Phụ lục C: Danh mục đặc tả API hệ thống (RESTful & SSE Endpoints)

Phụ lục này tổng hợp toàn bộ **38 điểm cuối API** (36 điểm cuối dưới tiền tố `/api/v1` và 2 điểm cuối hệ thống/SSE) của hệ thống **Veri-Cite**, tương thích hoàn toàn với tệp đặc tả OpenAPI 3.0.3 tại `docs/openapi.yaml` (có thể mở trực tiếp trên **Swagger Editor** hoặc truy cập `/docs` khi chạy backend).

---

## C.1. Quy ước chung và cơ chế xác thực

| Thành phần | Quy ước trong hệ thống Veri-Cite |
| :--- | :--- |
| **Base URL** | `http://localhost:8000` (tiền tố API v1: `/api/v1`) |
| **Giao thức truyền tải** | RESTful JSON (`application/json`), tải tệp (`multipart/form-data`), kết xuất báo cáo (`application/pdf`), luồng thời gian thực SSE (`text/event-stream`) |
| **Xác thực (JWT)** | Header `Authorization: Bearer <access_token>` (hoặc query `?token=<access_token>` dành cho kết nối `EventSource` SSE trên trình duyệt) |
| **Phân quyền (RBAC)** | **Public** (không cần token) • **User** (`student`, `lecturer`, `admin`) • **Admin** (bắt buộc `role = admin`, trả về `403 Forbidden` nếu không đủ quyền) |
| **Mã phản hồi HTTP** | `200 OK` (thành công) • `201 Created` (tạo mới) • `202 Accepted` (nhận job bất đồng bộ) • `204 No Content` (xóa/hủy thành công) • `401 Unauthorized` (lỗi JWT) • `403 Forbidden` (thiếu quyền) • `404 Not Found` • `413 Payload Too Large` (vượt giới hạn kích thước PDF) • `422 Unprocessable Entity` (sai tham số) |

---

## C.2. Danh sách API theo nhóm chức năng (38 Endpoints)

### 1. Nhóm Hệ thống (`System`) — 2 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 1 | `GET` | `/health` | Public | — | Kiểm tra nhanh trạng thái hoạt động của dịch vụ (`status: "healthy"`). |
| 2 | `GET` | `/api/v1/health/pipeline` | Public | — | Chẩn đoán sức khỏe từng mô-đun cốt lõi: PyMuPDF, SQLite cache, Sentence-BERT và NLI model. |

---

### 2. Nhóm Xác thực (`Auth`) — 3 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 3 | `POST` | `/api/v1/auth/login` | Public | JSON: `email`, `password` | Đăng nhập và nhận JWT `access_token` kèm thông tin người dùng (`UserResponse`). |
| 4 | `POST` | `/api/v1/auth/register` | Public | JSON: `name`, `email`, `password`, `role?`, `department?` | Đăng ký tài khoản mới (`201 Created`, tự động gán token; bị chặn nếu Admin tắt cho phép đăng ký). |
| 5 | `GET` | `/api/v1/auth/me` | User | Header Bearer Token | Lấy thông tin hồ sơ người dùng hiện tại đang đăng nhập. |

---

### 3. Nhóm Tài liệu & Phân tích (`Documents`) — 5 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 6 | `POST` | `/api/v1/documents/upload` | User | Form `file` (PDF), query `async_mode?` (`false`) | Tải lên tiểu luận PDF và chạy pipeline 4 tầng đồng bộ (trả về `AnalysisReportResponse`) hoặc bất đồng bộ nếu `async_mode=true`. |
| 7 | `POST` | `/api/v1/documents/upload-async` | User | Form `file` (PDF) | Tải lên PDF và khởi tạo job chạy nền (`202 Accepted`), trả về `job_id`, `stream_url` (SSE) và `poll_url`. |
| 8 | `GET` | `/api/v1/documents` | User | — | Liệt kê danh sách tài liệu đã phân tích thuộc quyền sở hữu của người dùng (`DocumentListItem[]`). |
| 9 | `GET` | `/api/v1/documents/stats` | User | — | Thống kê tổng hợp của người dùng (tổng tài liệu, điểm trung bình, số trích dẫn hợp lệ/nghi vấn/ảo giác). |
| 10 | `GET` | `/api/v1/documents/{document_id}` | User | Path `document_id` | Lấy thông tin tóm tắt của một tài liệu cụ thể theo ID. |

---

### 4. Nhóm Tiến trình Bất đồng bộ (`Jobs`) — 2 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 11 | `GET` | `/api/v1/jobs/{job_id}` | User | Path `job_id` | Kiểm tra trạng thái tiến trình (`pending` / `processing` / `completed` / `failed`), bước (`step`), `%` tiến độ và kết quả khi hoàn tất (Polling). |
| 12 | `GET` | `/api/v1/jobs/{job_id}/events` | User | Path `job_id`, query `token?` | Kết nối **Server-Sent Events (`text/event-stream`)** nhận tiến độ phân tích theo thời gian thực. |

---

### 5. Nhóm Báo cáo & Xuất PDF (`Reports`) — 2 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 13 | `GET` | `/api/v1/reports/{report_id}` | User | Path `report_id` | Truy xuất báo cáo kiểm chứng chi tiết (`AnalysisReportResponse`: điểm liêm chính, bằng chứng đối soát, điểm NLI, giải thích XAI). |
| 14 | `GET` | `/api/v1/reports/{report_id}/export-pdf` | User | Path `report_id`, query `mode?` (`summary` \| `full`) | Kết xuất và tải xuống báo cáo kiểm toán định dạng **`application/pdf`** hỗ trợ đầy đủ Unicode tiếng Việt. |

---

### 6. Nhóm Lịch sử & Cấu hình cá nhân (`History`, `Settings`) — 3 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 15 | `GET` | `/api/v1/history` | User | — | Lấy danh sách lịch sử các lần phân tích tài liệu của người dùng hiện tại. |
| 16 | `GET` | `/api/v1/settings` | User | — | Đọc cấu hình phân tích hiện hành (`citationStyle`, `similarityThreshold`, `notifyOnComplete`, `emailNotification`). |
| 17 | `PUT` | `/api/v1/settings` | User | JSON: `SettingsUpdateRequest` | Cập nhật cấu hình ngưỡng phân tích và tùy chọn thông báo. |

---

### 7. Nhóm Thông báo (`Notifications`) — 2 endpoints

| STT | Phương thức | Đường dẫn (Endpoint) | Quyền | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 18 | `GET` | `/api/v1/notifications` | User | Query `unreadOnly?`, `limit?` (1–100) | Lấy danh sách thông báo trong ứng dụng và số lượng chưa đọc (`NotificationListResponse`). |
| 19 | `POST` | `/api/v1/notifications/read` | User | JSON: `ids?` (`string[]` hoặc `null`) | Đánh dấu đã đọc các thông báo theo danh sách `ids` (hoặc toàn bộ nếu bỏ trống `ids`). |

---

### 8. Nhóm Quản trị Hệ thống (`Admin`) — 19 endpoints *(Bắt buộc quyền `admin`)*

| STT | Phương thức | Đường dẫn (Endpoint) | Tham số / Dữ liệu vào | Mô tả chức năng & Phản hồi |
| :---: | :---: | :--- | :--- | :--- |
| 20 | `GET` | `/api/v1/admin/stats` | — | Thống kê KPI toàn hệ thống cho Admin Dashboard (tổng user, tài liệu, tỷ lệ ảo giác, job đang chạy). |
| 21 | `GET` | `/api/v1/admin/analytics` | Query `range?` (`7d` \| `30d` \| `90d` \| `all`) | Dữ liệu phân tích chuyên sâu: xu hướng ảo giác, phân bố điểm liêm chính, thống kê theo khoa & top người dùng. |
| 22 | `GET` | `/api/v1/admin/users` | Query `search?`, `role?`, `status?`, `page?`, `pageSize?` | Danh sách tài khoản có tìm kiếm, lọc theo vai trò/trạng thái và phân trang. |
| 23 | `POST` | `/api/v1/admin/users` | JSON: `CreateUserPayload` (`name`, `email`, `password`, `role`, `department`) | Tạo tài khoản người dùng mới (`201 Created`) với mật khẩu băm `bcrypt`. |
| 24 | `GET` | `/api/v1/admin/users/{user_id}` | Path `user_id` | Hồ sơ chi tiết người dùng kèm danh sách tài liệu, thống kê cá nhân và nhật ký audit. |
| 25 | `PUT` | `/api/v1/admin/users/{user_id}` | Path `user_id`, JSON: `UpdateUserPayload` | Cập nhật thông tin, phòng ban, vai trò hoặc khóa/mở khóa tài khoản (`active`/`locked`). |
| 26 | `DELETE` | `/api/v1/admin/users/{user_id}` | Path `user_id`, query `transfer_to?` | Xóa tài khoản (`204 No Content`), tùy chọn chuyển quyền sở hữu tài liệu sang `transfer_to`. |
| 27 | `POST` | `/api/v1/admin/users/{user_id}/reset-password` | Path `user_id` | Sinh mật khẩu tạm ngẫu nhiên và đặt lại mật khẩu cho người dùng. |
| 28 | `GET` | `/api/v1/admin/documents` | Query `search?`, `status?`, `ownerId?`, `integrityMin?`, `integrityMax?`, `page?`, `pageSize?` | Liệt kê toàn bộ tài liệu trong hệ thống (bao gồm tài liệu mồ côi `orphan`) với bộ lọc đa tiêu chí. |
| 29 | `DELETE` | `/api/v1/admin/documents/{document_id}` | Path `document_id` | Xóa tài liệu và tự động xóa dây chuyền (`CASCADE`) các báo cáo liên quan (`204 No Content`). |
| 30 | `PUT` | `/api/v1/admin/documents/{document_id}/owner` | Path `document_id`, JSON: `userId` | Chuyển quyền sở hữu tài liệu cho người dùng khác. |
| 31 | `GET` | `/api/v1/admin/citations/flagged` | Query `status?`, `override?`, `search?` | Liệt kê tất cả trích dẫn bị gắn cờ nghi vấn hoặc ảo giác trên toàn hệ thống. |
| 32 | `POST` | `/api/v1/admin/citations/{citation_id}/override` | Path `citation_id`, JSON: `newStatus`, `reason` | Ghi đè kết quả thẩm định thủ công cho trích dẫn (lưu vết vào bảng `citation_overrides` và `audit_logs`). |
| 33 | `GET` | `/api/v1/admin/pipeline` | — | Giám sát sức khỏe mô-đun cốt lõi, các API học thuật ngoài (CrossRef, OpenAlex, S2, DOAJ, CORE, VJOL) và danh sách jobs. |
| 34 | `POST` | `/api/v1/admin/jobs/{job_id}/cancel` | Path `job_id` | Hủy tác vụ phân tích nền đang chạy hoặc bị treo (`204 No Content`). |
| 35 | `GET` | `/api/v1/admin/settings` | — | Đọc cấu hình toàn hệ thống (`SystemSettingsResponse`, các API key nhạy cảm được che mờ). |
| 36 | `PUT` | `/api/v1/admin/settings` | JSON: `object` (cập nhật 1 phần hoặc toàn phần) | Cập nhật cấu hình toàn hệ thống và áp dụng nóng (`runtime_config`) không cần khởi động lại server. |
| 37 | `GET` | `/api/v1/admin/events` | Query `token?` | Luồng **SSE (`text/event-stream`)** thông báo thay đổi dữ liệu thời gian thực cho Admin Panel. |
| 38 | `GET` | `/api/v1/admin/audit-logs` | Query `search?`, `action?`, `page?`, `pageSize?` | Tra cứu nhật ký kiểm toán mọi thao tác nhạy cảm trong hệ thống. |

---

## C.3. Minh họa dữ liệu trao đổi (Payload tiêu biểu)

### 1. Đăng nhập (`POST /api/v1/auth/login`)
**Request:**
```json
{
  "email": "lecturer@university.edu",
  "password": "password123"
}
```
**Response (`200 OK`):**
```json
{
  "id": "user-002",
  "name": "Lecturer Test",
  "email": "lecturer@university.edu",
  "role": "lecturer",
  "department": "Faculty of Information Technology",
  "status": "active",
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### 2. Tải lên bất đồng bộ (`POST /api/v1/documents/upload-async`)
**Response (`202 Accepted`):**
```json
{
  "job_id": "job-8a1f2c9d",
  "status": "pending",
  "filename": "student_essay.pdf",
  "stream_url": "/api/v1/jobs/job-8a1f2c9d/events",
  "poll_url": "/api/v1/jobs/job-8a1f2c9d"
}
```

### 3. Ghi đè kết quả trích dẫn (`POST /api/v1/admin/citations/{citation_id}/override`)
**Request:**
```json
{
  "newStatus": "verified",
  "reason": "Sinh viên đã cung cấp bản PDF bài báo gốc và đối chiếu khớp."
}
```
**Response (`200 OK`):** Trả về đối tượng `CitationOverrideItem` kèm thông tin người thẩm định (`reviewerId`, `reviewerName`, `createdAt`).
