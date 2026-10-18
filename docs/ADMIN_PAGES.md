# Trang Admin – VeriCite (`/admin`)

Khu vực quản trị dành cho tài khoản có `role = admin`. Route được bọc bởi `AdminGuard` và `AdminLayout` (sidebar riêng) trong `frontend/src/App.tsx`. Phía backend dùng `require_admin` trong `backend/app/api/deps.py` và trả 403 nếu không phải admin.

## Đăng nhập

| Email | Mật khẩu |
|---|---|
| `admin@vericite.edu` | `admin123` |
| `phong.vo@university.edu` | `password123` (được nâng lên admin khi khởi động) |

Đây là mật khẩu mặc định chỉ dùng cho demo. Cần đổi trước khi triển khai thật.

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

## Chức năng từng trang

### 1. Admin Dashboard – `/admin`
Tổng quan toàn hệ thống, tự làm mới mỗi 30 giây và có nút Refresh.
- 4 thẻ KPI: Total Users, Total Documents, Citations Analyzed, Avg Integrity Score.
- Biểu đồ tròn Citation Quality Breakdown (Verified, Suspicious, Hallucinated, Unverifiable).
- Biểu đồ vùng Upload Activity trong 7 ngày gần nhất.
- Khối System Status của các module: PDF Parser, Reference Validator, Neuro Checker, Decision Engine. Khối này đang là dữ liệu cố định, chưa lấy từ backend.
- Danh sách Recent Issues: tài liệu có vấn đề, kèm điểm integrity.
- Liên kết nhanh sang `/admin/pipeline` và `/admin/documents`.

### 2. Analytics – `/admin/analytics`
Thống kê và biểu đồ (dùng recharts) về hoạt động hệ thống, theo thiết kế gồm cả xuất báo cáo.

### 3. Users – `/admin/users`
Quản lý người dùng.
- Xem danh sách, tìm kiếm và lọc.
- Tạo user (Create User).
- Sửa user (Edit User): tên, khoa, role, trạng thái.
- Reset mật khẩu (Reset Password): sinh mật khẩu tạm thời.
- Xóa user (Delete User).
- Admin không thể tự khóa, tự xóa hoặc tự hạ quyền của chính mình.

### 4. User Detail – `/admin/users/:id`
Chi tiết một người dùng.
- Xem thông tin và hoạt động.
- Khóa hoặc mở khóa tài khoản.
- Sửa thông tin, đổi role.
- Reset mật khẩu.
- Xóa user.
- Có nút quay lại danh sách.

### 5. Documents – `/admin/documents`
Quản lý tài liệu của mọi người dùng.
- Danh sách có lọc và phân trang.
- Xóa từng tài liệu hoặc xóa hàng loạt (chọn nhiều dòng). Xóa tài liệu sẽ xóa luôn report liên quan.
- Gán lại chủ sở hữu (Assign Owner).
- Nút xuất PDF (cần backend hỗ trợ).

### 6. Reports – `/admin/reports`
Rà soát trích dẫn bị gắn cờ.
- Xem danh sách flagged citations.
- Ghi đè (override) kết quả đánh giá của một citation.

### 7. Pipeline – `/admin/pipeline`
Giám sát pipeline xử lý và các job.
- Xem trạng thái pipeline và các job đang chạy.
- Hủy job (Cancel).
- Nút Refresh now để làm mới.

### 8. Audit Logs – `/admin/audit-logs`
Nhật ký hành động của admin và hệ thống, có lọc và phân trang.

### 9. Settings – `/admin/settings`
Cấu hình hệ thống, lưu bền vững vào bảng `system_settings`.
- Upload policy: dung lượng tối đa, định dạng cho phép.
- Analysis defaults: ngưỡng similarity, kiểu trích dẫn.
- Notifications.
- Security: cho phép đăng ký công khai, thời hạn JWT.
- Integrations: OpenAlex mailto, Semantic Scholar API key.

## API backend

Các endpoint nằm ở `backend/app/api/v1/endpoints/admin.py`, prefix `/api/v1/admin`. Frontend gọi qua `frontend/src/services/adminApi.ts`.

## Ghi chú
- Nhóm Users, Documents, Reports, Pipeline, Audit Logs, Settings đều gọi API backend.
- Khối System Status và dòng "1 active job running" trên Dashboard đang là giá trị cố định.
- Một số trang có thể dùng dữ liệu giả từ `frontend/src/mocks/adminMockData.ts` khi `VITE_USE_MOCK=true`.
