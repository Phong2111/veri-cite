# **Tài liệu Đặc tả Chức năng Giao diện Quản trị (Admin Panel)**

Tài liệu này mô tả chi tiết các tính năng, giao diện và luồng xử lý dữ liệu cho các phân hệ dành riêng cho quyền Quản trị viên (Administrator).

## **1\. Bảng điều khiển (Admin Dashboard) – `/admin`**

Trang tổng quan cung cấp cái nhìn toàn cảnh về hoạt động của toàn bộ hệ thống bằng các chỉ số và biểu đồ trực quan.

**Các thành phần chính:**

* **KPI toàn hệ thống:** Các thẻ hiển thị tổng số người dùng, tổng số tài liệu đã tải lên, tổng số trích dẫn được phân tích và điểm số toàn vẹn (integrity) trung bình của hệ thống.  
* **Thống kê chất lượng trích dẫn:** Biểu đồ thể hiện tỷ lệ phân bổ các trạng thái trích dẫn: Đã xác thực (Verified), Đáng ngờ (Suspicious) và Ảo giác (Hallucinated).  
* **Biểu đồ hoạt động:** Biểu đồ xu hướng (trend chart) thể hiện số lượng tài liệu được tải lên theo từng ngày.  
* **Theo dõi sự cố/chất lượng:** Danh sách các tài liệu gần đây gặp lỗi trong quá trình phân tích hoặc có điểm số toàn vẹn thấp cần chú ý.  
* **Trạng thái hệ thống:** Thẻ hiển thị trạng thái hiện tại của pipeline phân tích (lấy dữ liệu từ `/health/pipeline`) và số lượng các tác vụ (jobs) đang chạy ngầm.

**Yêu cầu kỹ thuật:**

* **API Data Source:** Bổ sung endpoint `GET /admin/stats`. Hàm `aggregate_stats()` cần hỗ trợ chế độ tổng hợp toàn cục (không truyền `user_id`).  
* **Tái sử dụng UI Components:** Tận dụng các component có sẵn như `StatCard`, `IntegrityRing`, và `CitationBadge` để đảm bảo tính đồng nhất giao diện.

## **2\. Quản lý Người dùng (User Management) – `/admin/users`**

Phân hệ quản lý toàn bộ tài khoản người dùng trong hệ thống với các công cụ tìm kiếm, lọc và thao tác dữ liệu.

**Các tính năng chính:**

* **Danh sách tài khoản:** Bảng dữ liệu hỗ trợ phân trang, tìm kiếm theo tên hoặc email, và lọc theo vai trò (Role) hoặc trạng thái (Status).  
* **Tạo mới:** Cung cấp form tạo tài khoản mới (mật khẩu được mã hóa an toàn qua `hash_password`).  
* **Cập nhật thông tin:** Sửa đổi tên người dùng, khoa trực thuộc, và phân quyền (`admin`, `lecturer`, `student`).  
* **Kiểm soát truy cập:** Chức năng khóa (Lock) và mở khóa (Unlock) tài khoản.  
* **Bảo mật:** Chức năng Reset mật khẩu (hệ thống tự động sinh và cấp mật khẩu tạm).  
* **Xóa tài khoản:** Khi xóa người dùng, admin có quyền lựa chọn xóa vĩnh viễn các tài liệu liên quan hoặc chuyển quyền sở hữu (transfer ownership) sang tài khoản khác.  
* **Ràng buộc an toàn:** Quản trị viên không được phép tự khóa tài khoản hoặc tự hạ quyền của chính mình.

**Yêu cầu kỹ thuật:**

* **APIs mới:** `GET /admin/users`, `POST /admin/users`, `PUT /admin/users/{id}`, `DELETE /admin/users/{id}`, `POST /admin/users/{id}/reset-password`.  
* **Schema Database:** Cập nhật bảng `users`, bổ sung các cột `status` và `last_login`.

## **3\. Chi tiết Người dùng (User Profile Detail) – `/admin/users/:id`**

Giao diện hiển thị thông tin chuyên sâu của một cá nhân cụ thể.

**Các thông tin hiển thị:**

* **Hồ sơ cá nhân:** Thông tin cơ bản, khoa trực thuộc, ngày tạo tài khoản, thời gian đăng nhập gần nhất.  
* **Thống kê cá nhân:** Các chỉ số tổng hợp riêng của người dùng này (sử dụng hàm `aggregate_stats(user_id)`).  
* **Kho tài liệu:** Danh sách toàn bộ tài liệu người dùng này đã tải lên.  
* **Nhật ký hoạt động:** Danh sách lịch sử các thao tác của người dùng trích xuất từ Audit Log.

## **4\. Quản lý Tài liệu (Document Management) – `/admin/documents`**

Phân hệ quản lý tập trung toàn bộ tài liệu có trong hệ thống, không phân biệt người sở hữu.

**Các tính năng chính:**

* **Danh sách tài liệu:** Hiển thị danh sách tổng hợp, bổ sung cột hiển thị tên "Chủ sở hữu".  
* **Công cụ tìm kiếm & lọc:** Lọc theo trạng thái xử lý, người dùng sở hữu, khoảng thời gian tải lên, khoảng điểm integrity; tìm kiếm tương đối theo tên file.  
* **Thao tác cơ bản:** Xem báo cáo phân tích chi tiết, tải xuống bản báo cáo PDF (tính năng `export-pdf`), xóa tài liệu (xóa cascade cả báo cáo liên quan).  
* **Quản lý tài liệu mồ côi:** Tính năng gán lại chủ sở hữu cho các tài liệu đang không thuộc về ai (trường hợp `user_id IS NULL`).  
* **Thao tác hàng loạt (Bulk Actions):** Cho phép chọn nhiều tài liệu để xóa hoặc xuất PDF cùng lúc.

**Yêu cầu kỹ thuật:**

* **APIs mới:** `GET /admin/documents` (hỗ trợ filter và phân trang), `DELETE /admin/documents/{id}`, `PUT /admin/documents/{id}/owner`.

## **5\. Giám sát Báo cáo & Trích dẫn (Citation Reports) – `/admin/reports`**

Công cụ rà soát chất lượng ở mức độ chi tiết (ngữ cảnh hệ thống) đối với các trích dẫn nghi ngờ.

**Các tính năng chính:**

* **Duyệt trích dẫn:** Danh sách tập hợp tất cả các trích dẫn bị đánh dấu là Suspicious (Đáng ngờ) hoặc Hallucinated (Ảo giác) trên toàn hệ thống.  
* **Xem chi tiết:** Sử dụng component `CitationDetailDrawer` để hiển thị ngữ cảnh chi tiết.  
* **Gắn cờ (Flagging):** Cho phép đánh dấu các trích dẫn cần review thủ công sau.  
* **Ghi đè kết quả (Override):** Admin có quyền thay đổi trạng thái đánh giá (ví dụ: đánh dấu là false positive). Yêu cầu nhập lý do ghi đè và hệ thống tự động ghi nhận người thực hiện.

**Yêu cầu kỹ thuật:**

* **Lưu ý thiết kế Database:** Trường `report_json` trong bảng `reports` là một JSON blob. Để bảo toàn tính nguyên vẹn của kết quả gốc từ AI, tính năng Override phải được thiết kế bằng một bảng riêng biệt (ví dụ: `citation_overrides`) để áp dụng rules ghi đè lên kết quả hiển thị thay vì sửa trực tiếp vào file JSON gốc.

## **6\. Trạng thái Job & Pipeline (Pipeline Monitor) – `/admin/pipeline`**

Giao diện giám sát kỹ thuật cho các quy trình xử lý nền (background jobs) và luồng phân tích.

**Các tính năng chính:**

* **Quản lý Jobs:** Danh sách các tác vụ đang chạy, đã hoàn thành hoặc đang bị lỗi. Hiển thị chi tiết thời gian xử lý và phần trăm tiến độ.  
* **Thao tác Jobs:** Cung cấp tính năng hủy (cancel) các job bị treo và xem log chi tiết nguyên nhân lỗi.  
* **Trạng thái Modules:** Hiển thị tình trạng hoạt động (health status) của 4 module lõi: `parser`, `validator`, `neuro_checker`, `decision_engine` và trạng thái đã nạp (loaded) của các AI models.  
* **Trạng thái Nguồn ngoại:** Giám sát tình trạng kết nối tới các dịch vụ bên ngoài (CrossRef, OpenAlex, Semantic Scholar) và trạng thái của bộ đệm cache (`api_cache`).

**Yêu cầu kỹ thuật:**

* **APIs mới:** `GET /admin/jobs`, `POST /admin/jobs/{id}/cancel`. Mở rộng thêm dữ liệu trả về cho API `/health/pipeline` hiện có.  
* **Thành phần cần xây dựng thêm:** Xây dựng module `job_manager` có khả năng tracking và can thiệp (hủy) các background jobs.

## **7\. Cấu hình Hệ thống (System Settings) – `/admin/settings`**

Quản lý các tham số thiết lập ảnh hưởng đến toàn bộ hệ thống.

**Các hạng mục cấu hình:**

* **Chính sách Upload:** Giới hạn dung lượng tối đa cho mỗi file và định dạng file cho phép (mặc định PDF).  
* **Ngưỡng phân tích:** Thiết lập mặc định cho độ tương đồng (similarity threshold) và chuẩn trích dẫn (citation style).  
* **Hệ thống thông báo:** Bật/tắt các luồng email thông báo và thông báo hoàn tất phân tích.  
* **Bảo mật & Truy cập:** Bật/tắt tính năng đăng ký tài khoản tự do (`/auth/register`), cấu hình thời gian sống của token JWT (`ACCESS_TOKEN_EXPIRE_MINUTES`).  
* **Tích hợp (Integrations):** Cấu hình các API Keys hoặc endpoint cho nguồn tra cứu ngoại (ví dụ: `OPENALEX_MAILTO`, API key Semantic Scholar). Dữ liệu này phải được hiển thị dưới dạng che khuất (masked).

**Yêu cầu kỹ thuật:**

* **Lưu trữ:** Tạo bảng `system_settings` trong DB để lưu cấu hình bền vững.  
* **Bảo mật API:** Endpoint `PUT /settings` phải được bảo vệ nghiêm ngặt, chỉ cấp quyền cho role `admin`.

## **8\. Nhật ký Hệ thống (Audit Logs) – `/admin/audit-logs`**

Ghi vết toàn bộ các sự kiện quan trọng trong hệ thống nhằm mục đích bảo mật và tuân thủ.

**Các tính năng chính:**

* **Ghi nhận sự kiện:** Tự động log các hành động: Đăng nhập (thành công/thất bại), Đăng ký tài khoản, Upload tài liệu, Xóa dữ liệu, Thay đổi cấu hình hệ thống, Thay đổi role người dùng, Khóa tài khoản, và Ghi đè (override) trích dẫn.  
* **Truy xuất & Lọc:** Tìm kiếm log theo người thực hiện, loại hành động, khoảng thời gian.  
* **Báo cáo:** Hỗ trợ xuất dữ liệu log ra định dạng CSV.

**Yêu cầu kỹ thuật:**

* **Schema Database Mới:** Tạo bảng `audit_logs` với cấu trúc: `id`, `user_id`, `action`, `target_type`, `target_id`, `detail`, `ip`, `created_at`.  
* 

## **9\. Phân tích & Báo cáo (Analytics) – `/admin/analytics`**

Cung cấp các báo cáo chuyên sâu giúp ban quản lý đánh giá tình hình sử dụng và chất lượng tra cứu toàn hệ thống.

**Các tính năng chính:**

* **Phân tích chất lượng:** Biểu đồ xu hướng về tỷ lệ lỗi ảo giác (hallucination rate) thay đổi theo thời gian hoặc phân loại theo từng Khoa/Phòng ban.  
* **Xếp hạng người dùng:** Danh sách "Top Users" dựa trên số lượng tài liệu đã tải lên.  
* **Phân bổ điểm số:** Biểu đồ phân bổ điểm số toàn vẹn (integrity scores) của tất cả tài liệu.  
* **Xuất bản:** Khả năng trích xuất các báo cáo thống kê ra định dạng CSV hoặc PDF để phục vụ báo cáo nội bộ.

