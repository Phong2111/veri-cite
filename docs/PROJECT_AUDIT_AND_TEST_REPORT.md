# Báo Cáo Kiểm Toán & Kiểm Thử Toàn Dự Án VeriCite

- **Ngày thực hiện:** 2026-12-15
- **Phạm vi:** Toàn bộ kho mã nguồn `d:\veri-cite` (Backend FastAPI/Pipeline, Frontend React/Vite/TypeScript, Cơ sở dữ liệu SQLite, Hạ tầng Docker/Azure/Caddy/CI, Tài liệu OpenAPI)
- **Phương pháp:** Chạy bộ test tự động, build production, kiểm tra lỗ hổng npm, đối chiếu route thực tế vs đặc tả, kiểm tra tái hiện lỗi biên và rà soát tĩnh mã nguồn (không chỉnh sửa mã nguồn ứng dụng trong bước audit).

---

## 1. Tóm tắt kết quả Kiểm thử & Build

| Hạng mục | Lệnh / Phạm vi kiểm tra | Kết quả | Chi tiết quan sát thực tế |
|---|---|---|---|
| **Backend Pytest Suite** | `python -m pytest -v --tb=short` (`ENABLE_LIVE_API_TEST=false`, `PREWARM_MODELS=false`, `TOKENIZERS_PARALLELISM=false`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`) | **446 passed, 1 skipped**, 3 warnings (`140.83s`) | Test bị skip duy nhất: `backend/tests/test_compliance_and_provenance.py::TestGatedLiveAPICall::test_live_single_doi_crossref_lookup` (do tắt cờ gọi API thật). |
| **API Suite (isolated)** | `python -m pytest backend/tests/test_api.py -v --tb=short` (cùng env offline) | **62 passed** (`28.88s`) | Xác nhận chạy sạch khi bật `HF_HUB_OFFLINE=1` / `TRANSFORMERS_OFFLINE=1`. |
| **Frontend TypeCheck & Build** | `npm run build` (`tsc && vite build`) trong `frontend/` | **PASS** (`6.55s`) | Transform `2676` modules thành công, không có lỗi TypeScript/Vite. Bundle chính `dist/assets/index-DoL0a_7Z.js` có kích thước **980.80 kB** (gzip `256.58 kB`). |
| **Frontend Security Audit** | `npm audit --offline` trong `frontend/` | **0 vulnerabilities** | Không phát hiện lỗ hổng dependency trong `package-lock.json`. |
| **Frontend Test Runner** | Kiểm tra `frontend/package.json` | **Chưa cấu hình** | Hiện chỉ có `dev`, `build`, `preview`; chưa có Vitest/Jest/Playwright test tự động cho UI. |
| **Git Tracked Hygiene** | `git ls-files` lọc `.env`, `.db`, `.sqlite`, `secret`, `key`, `baocao`, `scratch` | **Sạch** | Không có file bí mật, database runtime hay file nháp nào bị theo dõi trong Git. |

---

## 2. Phát hiện mức độ Nghiêm trọng / Cao (High)

### [HIGH-01] Lỗ hổng IDOR — Thiếu kiểm tra quyền sở hữu tại các endpoint Jobs, Documents và Reports
- **Vị trí:**
  - `backend/app/api/v1/endpoints/jobs.py` (`get_job_status` dòng 19–44; `stream_job_events` dòng 47–75)
  - `backend/app/api/v1/endpoints/analysis.py` (`get_document` dòng 69–107)
  - `backend/app/api/v1/endpoints/reports.py` (`get_analysis_report` dòng 17–51; `export_analysis_report_pdf` dòng 54–115)
- **Hiện trạng:**
  - Khi tạo job (`upload.py` dòng 188–199) và lưu tài liệu (`document_store.py` dòng 450–485), hệ thống đều lưu `user_id` của người tải lên. Các endpoint danh sách (`GET /api/v1/documents`, `GET /api/v1/documents/stats`, `GET /api/v1/history`) đều lọc theo `user_id=current_user.id`.
  - Tuy nhiên, 5 endpoint truy xuất theo ID (`GET /jobs/{job_id}`, `GET /jobs/{job_id}/events`, `GET /documents/{document_id}`, `GET /reports/{report_id}`, `GET /reports/{report_id}/export-pdf`) chỉ phụ thuộc `Depends(get_current_user)` mà **không kiểm tra `owner_id == current_user.id or current_user.role == "admin"`**.
- **Tác động:** Bất kỳ người dùng nào đã đăng nhập (role `student` hoặc `lecturer`) chỉ cần có `job_id`, `document_id` hoặc `report_id` đều có thể xem trạng thái job, đọc báo cáo chi tiết và xuất PDF tài liệu của người dùng khác.
- **Khuyến nghị khắc phục:**
  - Bổ sung phương thức tra `owner_id` theo `document_id`/`report_id` trong `DocumentStore` và helper kiểm tra quyền trong `deps.py` (`owner_id == current_user.id or current_user.role == "admin"`), trả về `403 Forbidden` (hoặc `404` nhất quán) nếu không hợp quyền; đồng thời kiểm tra `job.user_id` trong `jobs.py`.

---

### [HIGH-02] Crash HTTP 500 khi xuất PDF có tên tệp chứa tiếng Việt (`UnicodeEncodeError`)
- **Vị trí:** `backend/app/api/v1/endpoints/reports.py` dòng 97–115 (`export_analysis_report_pdf`)
- **Hiện trạng:**
  ```python
  safe_filename = "".join(
      c for c in safe_filename if c.isalnum() or c in ("-", "_", " ")
  ).strip()
  ...
  headers={
      "Content-Disposition": f'attachment; filename="{download_name}"',
      "Cache-Control": "no-cache",
  }
  ```
- **Kiểm chứng thực tế:** Trong Python 3, `str.isalnum()` trả về `True` với các ký tự Unicode tiếng Việt nằm ngoài bảng mã `latin-1` (ví dụ: `á`, `đ`, `ồ`, `ệ`, `ư`, `ơ`). Khi thử nghiệm trực tiếp với `starlette.responses.Response` cho tên `"VeriCite_Báo_cáo_đồ_Summary.pdf"`, Starlette ném ngoại lệ:
  `UnicodeEncodeError: 'latin-1' codec can't encode characters in position 38-39: ordinal not in range(256)`.
- **Tác động:** Mọi tài liệu PDF có tên tệp tiếng Việt (như `"Đồ án tốt nghiệp.pdf"`, `"Báo cáo.pdf"`) đều gây lỗi **500 Internal Server Error** khi người dùng bấm xuất PDF (`GET /api/v1/reports/{report_id}/export-pdf`).
- **Khuyến nghị khắc phục:** Chuẩn hóa tên file ASCII cho thuộc tính `filename="..."` bằng `fold_diacritics()` (từ `backend/app/core/text_utils.py`) và bổ sung `filename*=UTF-8''{urllib.parse.quote(download_name)}` theo RFC 5987.

---

### [HIGH-03] Dùng khóa JWT mặc định và tự động seed/nâng quyền tài khoản demo trong `_init_db()`
- **Vị trí:**
  - `backend/app/core/config.py` dòng 99 (`JWT_SECRET_KEY`)
  - `backend/main.py` dòng 35–42
  - `backend/app/db/document_store.py` dòng 333–389
  - `backend/.env` cục bộ
- **Hiện trạng:**
  1. `JWT_SECRET_KEY` có sẵn chuỗi mặc định công khai trong mã nguồn (`"vericite-super-secret-jwt-key-for-academic-integrity-2026"`). `main.py` chỉ ghi cảnh báo log khi `DEBUG=False` chứ không chặn khởi động. File `backend/.env` cục bộ hiện không định nghĩa `JWT_SECRET_KEY` nên đang chạy bằng khóa mặc định.
  2. `DocumentStore._init_db()` luôn chèn các tài khoản demo với mật khẩu yếu (`admin123`, `password123`) khi khởi tạo DB, và có câu lệnh `ON CONFLICT(email) DO UPDATE SET role = CASE WHEN users.email = 'phong.vo@university.edu' THEN 'admin' ELSE users.role END` tự động ép quyền `admin` cho email này mỗi lần khởi động lại backend.
- **Tác động:** Nếu triển khai production mà quên cấu hình `JWT_SECRET_KEY` hoặc dùng chung DB khởi tạo mặc định, kẻ tấn công có thể giả mạo JWT hoặc đăng nhập tài khoản seed mặc định.
- **Khuyến nghị khắc phục:**
  - Khi `DEBUG=False` (production), fail-fast nếu `JWT_SECRET_KEY` còn là giá trị mặc định hoặc ngắn hơn 32 ký tự.
  - Chỉ chạy seed tài khoản mẫu khi bật biến môi trường riêng (ví dụ `SEED_DEMO_USERS=true`) hoặc chạy thủ công qua `scripts/seed_users.py`.

---

## 3. Phát hiện mức độ Trung bình (Medium)

### [MED-01] Lệch giới hạn kích thước upload giữa Caddy (25 MB) và Backend (50–200 MB)
- **Vị trí:** `deploy/azure/Caddyfile` dòng 10–12 vs `backend/app/api/v1/endpoints/upload.py` dòng 34–45 & `backend/app/api/v1/endpoints/admin.py` dòng 755
- **Hiện trạng:** `Caddyfile` giới hạn `max_size 25MB`, trong khi backend mặc định `maxFileSizeMB = 50` và cho phép Admin cấu hình từ `1` đến `200 MB`.
- **Tác động:** Trên môi trường Azure VM dùng Caddy, mọi PDF có dung lượng 25–50 MB (hoặc tới 200 MB theo cấu hình Admin) sẽ bị Caddy từ chối ở lớp reverse proxy trước khi chạm tới FastAPI.
- **Khuyến nghị:** Đồng bộ `max_size` trong `Caddyfile` lên `200MB` (để lớp nghiệp vụ trong `upload.py` kiểm soát chính xác theo `uploadPolicy.maxFileSizeMB` trong Admin Settings).

---

### [MED-02] Endpoint upload đồng bộ (`POST /api/v1/documents/upload`) chặn event loop FastAPI
- **Vị trí:** `backend/app/api/v1/endpoints/upload.py` dòng 217–273
- **Hiện trạng:** `upload_and_analyze` được khai báo là `async def`, nhưng khi `async_mode=False` lại gọi trực tiếp `pipeline.process_pdf_bytes(...)` (chạy PyMuPDF, ThreadPool gọi API ngoài, PyTorch SBERT & NLI đồng bộ) ngay trên event loop chính.
- **Tác động:** Vì production (`backend/Dockerfile.prod`) chạy single-worker Uvicorn để giữ nhất quán `JobManager` in-memory, một request upload đồng bộ sẽ làm đóng băng toàn bộ SSE stream, healthcheck và các API khác trong suốt thời gian xử lý.
- **Khuyến nghị:** Bọc lời gọi `pipeline.process_pdf_bytes(...)` trong `await run_in_threadpool(...)` (tương tự `admin.py`).

---

### [MED-03] Chức năng hủy job (`cancel_job`) không ngắt được pipeline đang chạy
- **Vị trí:** `backend/app/services/job_manager.py` dòng 245–246, 423–455 vs `backend/app/services/pipeline_service.py` dòng 208–213
- **Hiện trạng:** `JobManager.update_progress()` kiểm tra `if state.status == "cancelled": raise JobCancelled(job_id)` để dừng worker sớm. Tuy nhiên trong `DocumentPipelineService.process_extracted_document()`, hàm `_emit` lại bắt toàn bộ `except Exception as exc:` và chỉ ghi warning, nuốt mất `JobCancelled`.
- **Tác động:** Khi admin bấm hủy một job đang chạy, pipeline vẫn tiếp tục thực thi hết cả Tầng 1–3 và Decision Engine cho tới khi xong mới kiểm tra lại `self.is_cancelled(job_id)` ở dòng 454 của `job_manager.py`, gây lãng phí tài nguyên CPU/API.
- **Khuyến nghị:** Trong `pipeline_service.py`, cho phép ngoại lệ `JobCancelled` (hoặc subclass `BaseException` / kiểm tra tên/type) truyền thẳng ra ngoài thay vì bị nuốt bởi `except Exception`.

---

### [MED-04] Endpoint public `/api/v1/health/pipeline` lộ stack trace & test chưa mock `NLIChecker`
- **Vị trí:**
  - `backend/app/api/v1/endpoints/upload.py` dòng 114–168 (`pipeline_health`)
  - `backend/tests/test_api.py` dòng 619–637 (`test_pipeline_health_degraded_when_embedder_fails`)
- **Hiện trạng:**
  1. `GET /api/v1/health/pipeline` là endpoint `Public` nhưng trả về `"trace": traceback.format_exc()` khi các thành phần gặp lỗi, làm lộ cấu trúc đường dẫn/thư viện nội bộ.
  2. Test `test_pipeline_health_degraded_when_embedder_fails` chỉ mock `TextEmbedder` mà quên mock `NLIChecker`, dẫn đến việc test unit vẫn cố khởi tạo `NLIChecker` thật (tải hoặc kiểm tra HuggingFace hub từ mạng nếu chưa bật `HF_HUB_OFFLINE=1`).
- **Khuyến nghị:** Loại bỏ `trace` khỏi response JSON của endpoint public (chỉ log nội bộ ở `logger.warning/error`), và bổ sung patch `NLIChecker` (hoặc set `NLI_ENABLED=False`) trong test case bị thiếu.

---

### [MED-05] Frontend thiếu route guard cho user app & xử lý HTTP 401 trong `api.ts`
- **Vị trí:**
  - `frontend/src/App.tsx` dòng 40–46
  - `frontend/src/layouts/MainLayout.tsx` dòng 34–36
  - `frontend/src/services/api.ts` dòng 71–102 (`fetchWithRetry`)
- **Hiện trạng:** Trong khi nhánh `/admin/*` có `<AdminGuard>` và `adminApi.ts` tự động xóa `auth_token` + điều hướng về `/login` khi gặp HTTP `401`, thì nhánh user (`MainLayout`, `Dashboard`, `Documents`, `AnalysisReport`, `History`, `Settings`) không có guard tương ứng và `MainLayout` nuốt lỗi `api.getCurrentUser().catch(() => {})`.
- **Tác động:** Khi token hết hạn hoặc người dùng chưa đăng nhập truy cập `/` hay `/dashboard`, giao diện hiển thị trạng thái rỗng/lỗi (`...` ở lời chào Dashboard) thay vì chuyển về `/login`.
- **Khuyến nghị:** Thêm `<AuthGuard>` cho `<MainLayout />` (trừ khi `IS_MOCK_MODE=true`) và xử lý `401` thống nhất trong `api.ts`.

---

### [MED-06] Một số lỗ hổng validation và rà soát logic ở Backend / Admin / Store
- **`POST /api/v1/auth/register` (`analysis.py` dòng 351–398):** Chưa kiểm tra định dạng email hợp lệ và tên chỉ gồm khoảng trắng (trong khi `PUT /api/v1/auth/me` đã kiểm tra chặt chẽ).
- **`POST /api/v1/admin/citations/{citation_id}/override` (`admin.py` dòng 522–533):** Tìm thông tin document gốc thông qua `store.get_flagged_citations()` (mặc định giới hạn `max_reports=300`, `limit=1000` và chỉ quét `SUSPICIOUS`/`HALLUCINATED`). Nếu trích dẫn thuộc report cũ hơn mốc 300 hoặc ở trạng thái khác (`METADATA_MISMATCH`), override vẫn lưu với `document_id = "doc-unknown"` và `document_filename = "unknown.pdf"`, dẫn đến `DocumentStore.get_report()` không ghép được override này lên báo cáo gốc (`WHERE document_id IN (?, ?)`).
- **`DocumentStore.list_documents()` & `aggregate_stats(strict=False)` (`document_store.py` dòng 516–519, 781):** Câu truy vấn dùng `WHERE user_id = ? OR user_id IS NULL`. Nếu tồn tại tài liệu mồ côi (`user_id IS NULL`), mọi tài khoản người dùng đều nhìn thấy tài liệu đó.

---

## 4. Sai lệch Tài liệu, Cấu hình & Tối ưu (Low)

1. **`docs/openapi.yaml` chưa cập nhật 2 endpoint Auth mới:**
   - Đối chiếu live FastAPI (`backend.main.app`) cho thấy hệ thống đang có **40** API operations nghiệp vụ (cộng 4 route `/docs`, `/redoc`, `/openapi.json`, `/docs/oauth2-redirect` = 44 routes), trong khi `docs/openapi.yaml` hiện có **38** operations.
   - Hai endpoint đang thiếu trong `docs/openapi.yaml` (và Phụ lục A):
     - `PUT /api/v1/auth/me` (`update_current_user_profile`)
     - `PUT /api/v1/auth/password` (`change_current_user_password`)
2. **Cấu hình `backend/.env` cục bộ:**
   - `CROSSREF_MAILTO` và `OPENALEX_MAILTO` đang để giá trị mẫu `your-email@example.com`.
   - `SEMANTIC_SCHOLAR_RATE_LIMIT=1.0` trong khi `SEMANTIC_SCHOLAR_API_KEY` trống (cấu hình mặc định cho shared pool không key trong `config.py` là `0.5 req/s`).
3. **Cảnh báo deprecation trong Pytest:**
   - `backend/app/modules/neuro_checker/embedder.py:89`: `self._model.get_sentence_embedding_dimension()` phát `FutureWarning` (đã đổi tên thành `get_embedding_dimension()` ở `sentence-transformers` mới).
   - `backend/tests/test_neuro.py`: `@pytest.fixture(scope="class")` dùng instance method trong `TestIntegrationWithRealModel` phát `PytestRemovedIn10Warning`.
4. **Hiệu năng & Tệp thừa:**
   - Bundle frontend build đơn khối `980.80 kB` (chưa tách chunk bằng `React.lazy` cho `/admin/*` và `recharts`).
   - Tồn tại file rỗng 0 byte tên `#` tại thư mục gốc `d:\veri-cite\#`.
   - Trong `backend/app/modules/validator/oai_pmh_harvester.py` đang dùng `xml.etree.ElementTree.fromstring` trên XML từ OAI-PMH; tuy stdlib Python 3.x không giải phân giải external DTD theo mặc định (tránh XXE kinh điển), vẫn nên cân nhắc `defusedxml` để chống XML bomb (`billion laughs`) khi harvest nguồn ngoài.

---

## 5. Đề xuất thứ tự ưu tiên xử lý

1. **Ưu tiên 1 (Bảo mật & Lỗi crash người dùng):**
   - Vá IDOR cho `jobs.py`, `analysis.py` (`GET /documents/{document_id}`), và `reports.py` (`GET /reports/{report_id}`, `export-pdf`).
   - Sửa `Content-Disposition` trong `reports.py` hỗ trợ tên tệp tiếng Việt an toàn (không crash 500 `UnicodeEncodeError`).
   - Ép kiểm tra `JWT_SECRET_KEY` mạnh khi `DEBUG=False` và đưa auto-seed tài khoản mẫu về cơ chế opt-in (`SEED_DEMO_USERS`).
2. **Ưu tiên 2 (Ổn định vận hành & Tính đúng đắn):**
   - Sửa `_emit` trong `pipeline_service.py` để `JobCancelled` dừng job ngay lập tức; đưa `upload_and_analyze` đồng bộ vào `run_in_threadpool`.
   - Sửa `override_citation` tra cứu `document_id`/`document_filename` trực tiếp từ bảng `reports` thay vì phụ thuộc `get_flagged_citations(max_reports=300)`.
   - Đồng bộ `Caddyfile` `max_size 200MB`, bỏ stack trace ở `/health/pipeline`, thêm `<AuthGuard>` ở Frontend và fix test `test_pipeline_health_degraded_when_embedder_fails` mock cả `NLIChecker`.
3. **Ưu tiên 3 (Đồng bộ tài liệu & Tối ưu):**
   - Sinh lại `docs/openapi.yaml` (đủ 40 endpoints) và cập nhật `docs/PHU_LUC_API.md` / tài liệu liên quan.
   - Tách route `/admin/*` bằng `React.lazy` để giảm bundle khởi đầu của Frontend, dọn file `#`, và sửa 2 deprecation warning.
