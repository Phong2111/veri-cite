<div align="center">

# VeriCite

**Hệ thống kiểm chứng trích dẫn học thuật và phát hiện ảo giác nguồn tài liệu trên tệp PDF theo kiến trúc Neuro-Symbolic 4 tầng.**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](docker-compose.yml)
[![Pytest](https://img.shields.io/badge/Pytest-401%20passed%20%7C%201%20skipped-22C55E?logo=pytest&logoColor=white)](backend/tests)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Tổng quan](#tổng-quan) • [Kiến trúc](#kiến-trúc-4-tầng) • [Cấu trúc dự án](#cấu-trúc-dự-án) • [Quick Start](#cài-đặt--quick-start) • [Cách dùng & API](#cách-dùng--api) • [Cấu hình](#cấu-hình-môi-trường) • [Kiểm thử & Benchmark](#kiểm-thử-ci--benchmark) • [Troubleshooting](#xử-lý-sự-cố-thường-gặp)

</div>

<br/>

<table>
  <tr>
    <td width="50%">
      <img src="docs/assets/fig_dashboard.png" alt="VeriCite Analysis Report" width="100%"/>
      <p align="center"><sub>Báo cáo Điểm Liêm chính (0–100) và bảng phân loại trích dẫn theo trạng thái</sub></p>
    </td>
    <td width="50%">
      <img src="docs/assets/fig_drawer.png" alt="VeriCite XAI Diagnostic Drawer" width="100%"/>
      <p align="center"><sub>Ngăn kéo giải thích XAI đối chiếu phát biểu, đoạn Abstract khớp nhất và mã luật</sub></p>
    </td>
  </tr>
</table>

---

## Tổng quan

VeriCite tiếp nhận tiểu luận hoặc bài báo học thuật định dạng PDF (tiếng Anh, tiếng Việt và song ngữ Việt–Anh), bóc tách từng trích dẫn trong thân bài lẫn danh mục tham khảo, xác thực sự tồn tại qua 6 nguồn học thuật mở và kiểm định ngữ nghĩa cục bộ trên CPU mà không gửi toàn văn bài viết tới LLM đám mây (**Zero Claim Leakage**).

Hệ thống nhận diện 4 nhóm sai phạm trích dẫn:

| Loại lỗi | Nhãn hệ thống | Bản chất sai phạm |
| :--- | :--- | :--- |
| **Type 1** | `HALLUCINATED` / `UNVERIFIED` | Nguồn tài liệu bịa đặt hoặc không xác thực được trên các kho thư mục mở. |
| **Type 2** | `METADATA_MISMATCH` | Bài báo gốc tồn tại nhưng sai lệch tiêu đề, danh sách tác giả hoặc năm xuất bản. |
| **Type 3** | `SUSPICIOUS` | Bài báo tồn tại nhưng câu khẳng định trong bài lệch ngữ cảnh hoặc mâu thuẫn với Abstract gốc. |
| **Type 4** | `HALLUCINATED` / `SUSPICIOUS` | Trích dẫn ma trong thân bài (Forward Ghost) hoặc tài liệu mồ côi cuối bài (Backward Orphan). |

### Tính năng chính

- **Bóc tách PDF đa cột và đa chuẩn trích dẫn:** Hỗ trợ IEEE (`[1]`, `[1–5]`), APA 7 tiếng Anh và tiếng Việt (`(Author, YYYY)`, `(Nguyễn và cs., 2023)`), Natbib/AAAI và Springer LNCS; lọc lề Header/Footer, nối từ gạch nối cuối dòng và chuẩn hóa dấu Unicode NFD.
- **Đối soát thác đổ 6 nguồn + SQLite Cache:** Định tuyến theo ngôn ngữ và DOI qua `CrossRef`, `OpenAlex`, `Semantic Scholar`, `DOAJ`, `CORE v3` và chỉ mục toàn văn cục bộ `VJOL_LOCAL` (SQLite FTS5 thu hoạch qua OAI-PMH 2.0), lưu đệm 30 ngày (`api_cache.db`) và tự động làm giàu Abstract khi nguồn đầu bị khuyết.
- **Kiểm chứng ngữ nghĩa xuyên ngôn ngữ trên CPU:** Tự động chọn `all-MiniLM-L6-v2` cho tiếng Anh và `paraphrase-multilingual-MiniLM-L12-v2` cho tiếng Việt/song ngữ theo cửa sổ trượt 3 câu (chồng lấp 1 câu), kết hợp `cross-encoder/nli-MiniLM2-L6-H768` phát hiện mâu thuẫn logic.
- **Suy diễn 8 luật ưu tiên, XAI tiếng Việt & Xuất PDF UTF-8:** Gán mã luật (`RULE_01`–`RULE_07`), chấm Điểm Liêm chính (0–100) có trần phạt và xuất báo cáo `Summary PDF` / `Full Audit PDF` giữ nguyên dấu tiếng Việt qua PyMuPDF.
- **Ứng dụng Web Full-Stack & Trung tâm Quản trị 9 phân hệ:** Xác thực JWT/Bcrypt, theo dõi tiến độ thời gian thực qua SSE (`/jobs/{id}/events`, `/admin/events`), hỗ trợ Ghi đè phán quyết bảo toàn JSON AI gốc (`Citation Override`), cấu hình nóng (`runtime_config`) và nhật ký kiểm toán (`audit_logs`).

---

## Kiến trúc 4 tầng

```mermaid
flowchart LR
    PDF["Tệp PDF học thuật"] --> T1["Tầng 1: Symbolic Parser & Mapper"]
    T1 --> T2["Tầng 2: 6-Source Validator & Cache"]
    T2 --> T3["Tầng 3: Dual SBERT & NLI (CPU)"]
    T3 --> T4["Tầng 4: 8-Rule Decision Engine & XAI"]
    T4 --> OUT["React 18 UI / REST + SSE / PDF Export"]
```

| Tầng | Thư mục nguồn | Thành phần & công nghệ chính |
| :--- | :--- | :--- |
| **1. Parser & Mapper** | `backend/app/modules/parser/` | PyMuPDF (`fitz`), Regex Unicode, chuẩn hóa NFD, ánh xạ hai phía In-text ↔ Reference |
| **2. Validator** | `backend/app/modules/validator/` | 6 nguồn học thuật mở (`AcademicAPIClient`), `FuzzyMatcher` (RapidFuzz), SQLite Cache & FTS5 |
| **3. Neuro Checker** | `backend/app/modules/neuro_checker/` | `TextEmbedder` (Dual SBERT nạp lười), `SimilarityChecker` (cửa sổ trượt 3 câu), `NLIChecker` |
| **4. Decision & XAI** | `backend/app/modules/decision_engine/` | `NeuroSymbolicRuleEngine` (8 luật), `ScoreCalculator`, `ExplanationGenerator`, `PDFReportGenerator` |

---

## Cấu trúc dự án

```text
veri-cite/
├── .github/
│   └── workflows/
│       └── ci.yml                       # GitHub Actions CI (backend pytest + frontend tsc/vite build)
├── backend/
│   ├── main.py                          # Điểm khởi chạy FastAPI (CORS, GZip, lifespan, /health)
│   ├── Dockerfile                       # Image Python 3.11-slim + PyTorch CPU-only
│   ├── requirements.txt                 # Thư viện Python cho Backend & Pipeline AI
│   ├── .env.example                     # Mẫu biến môi trường Backend
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py                  # Dependency injection (JWT, RBAC, stores, pipeline)
│   │   │   └── v1/
│   │   │       ├── router.py            # Tổng hợp 6 router dưới prefix /api/v1
│   │   │       └── endpoints/           # admin.py, analysis.py (/auth/*), jobs.py, notifications.py, reports.py, upload.py
│   │   ├── assets/fonts/                # Phông TrueType Unicode DejaVuSans*.ttf cho xuất PDF tiếng Việt
│   │   ├── core/                        # config.py (Settings), security.py (JWT/Bcrypt), text_utils.py (NFD)
│   │   ├── db/                          # document_store.py, base.py, session.py, vn_index_store.py
│   │   ├── modules/
│   │   │   ├── parser/                  # Tầng 1: pdf_extractor, ref_list_parser, intext_parser, citation_mapper, unicode_patterns
│   │   │   ├── validator/               # Tầng 2: base, 6 provider clients, oai_pmh_harvester, fuzzy_matcher, verification_service
│   │   │   ├── neuro_checker/           # Tầng 3: embedder.py, similarity.py, nli_checker.py
│   │   │   └── decision_engine/         # Tầng 4: rules.py, score_calculator.py, explainability.py
│   │   ├── schemas/                     # Lược đồ Pydantic v2 (documents, citations, reports, admin, auth)
│   │   └── services/                    # pipeline_service, job_manager, event_bus, pdf_report_generator, pipeline_health, runtime_config, notification_service
│   ├── data/                            # 3 cơ sở dữ liệu SQLite WAL/FTS5 vận hành
│   │   ├── documents.db                 # Tài khoản, tài liệu, báo cáo JSON, jobs, overrides, settings, audit_logs, notifications
│   │   ├── api_cache.db                 # Bộ đệm phản hồi API học thuật (khóa SHA-256, TTL 30 ngày)
│   │   └── vn_index.db                  # Chỉ mục toàn văn SQLite FTS5 tạp chí Việt Nam (VJOL, CTU, HCMCOU)
│   ├── scripts/
│   │   └── seed_users.py                # Khởi tạo tài khoản mẫu (admin, lecturer, student)
│   └── tests/                           # 19 bộ kiểm thử tự động pytest (381 hàm / 402 ca) + fixtures/
├── frontend/
│   ├── Dockerfile                       # Image Node 20-alpine + Vite dev server
│   ├── package.json                     # React 18.3, TypeScript 5.6, Vite 6, Tailwind CSS 3.4, Recharts
│   ├── vite.config.ts                   # Cấu hình Vite và proxy /api -> Backend
│   ├── .env.example                     # Mẫu biến môi trường Frontend
│   └── src/
│       ├── components/                  # analysis/, citations/, documents/, ui/ (IntegrityRing, CitationTable, CitationDetailDrawer, AnalysisProgressModal...)
│       ├── contexts/                    # ThemeContext.tsx (Dark / Light Mode)
│       ├── hooks/                       # useLiveData.ts (đồng bộ dữ liệu trực tiếp)
│       ├── layouts/                     # AuthLayout, MainLayout, AdminLayout (kèm AdminGuard)
│       ├── mocks/                       # Dữ liệu giả lập cho chế độ VITE_USE_MOCK=true
│       ├── pages/                       # 7 trang người dùng (Dashboard, AnalysisReport, Documents, History, Settings, Login, Register)
│       │   └── admin/                   # 9 trang quản trị (AdminDashboard, Analytics, Users, UserDetail, Documents, Reports, Pipeline, Settings, AuditLogs)
│       ├── services/                    # api.ts, adminApi.ts, adminEvents.ts (SSE)
│       └── types/                       # index.ts, admin.ts
├── benchmarks/
│   ├── evaluate.py                      # Công cụ chạy thực nghiệm 3 chế độ (extraction, decision, e2e_replay/e2e_live)
│   ├── ground_truth_dataset.json        # Tập dữ liệu 79 tệp PDF (40 có nhãn IEEE/APA + 39 thực tế)
│   ├── schema.py                        # Kiểu dữ liệu đối chuẩn và độ đo Precision/Recall/F1
│   ├── DATASET_CARD.md                  # Tài liệu mô tả nguồn gốc và phân bố tập dữ liệu
│   ├── README.md                        # Hướng dẫn tái lập đầy đủ các kịch bản thực nghiệm
│   ├── data/                            # verified_citations_benchmark.json (300 mẫu), vn_citations_benchmark.json, decision_fixtures.json (85 mẫu), splits/ (train/dev/test)
│   ├── raw_pdfs/                        # 79 tệp PDF đầu vào thực nghiệm
│   ├── paper_eval/                      # Kịch bản đánh giá Live API và đối chiếu đường cơ sở Zero-Shot LLM (Gemini)
│   ├── reports/                         # Kết quả thực nghiệm xuất tự động (JSON, CSV, Markdown, biểu đồ PNG)
│   └── scripts/                         # Kịch bản tạo dữ liệu, chia cụm Union-Find, thu hoạch OAI-PMH và chạy VN benchmark
├── docs/
│   ├── assets/                          # Ảnh minh họa giao diện (fig_dashboard.png, fig_drawer.png)
│   ├── specs/                           # Đặc tả kỹ thuật tích hợp tiếng Việt & VJOL
│   ├── ADMIN_DESIGN.md                  # Thiết kế 9 phân hệ quản trị
│   ├── ADMIN_PAGES.md                   # Đặc tả chi tiết từng màn hình Admin
│   ├── DATA_PROVENANCE_AND_RETENTION.md # Chính sách nguồn gốc dữ liệu và lưu đệm
│   ├── test_documentation.md            # Tài liệu kiểm thử theo chuẩn ISO/IEC/IEEE 29119
│   └── ui_documentation.md              # Tài liệu hệ thống thiết kế giao diện
├── scripts/
│   └── seed_users.py                    # Wrapper khởi tạo tài khoản mẫu từ thư mục gốc
├── docker-compose.yml                   # Điều phối 2 container (vericite-backend + vericite-frontend) & 2 volumes
├── pytest.ini                           # Cấu hình pytest (testpaths = backend/tests)
└── LICENSE                              # Giấy phép MIT
```

### Tóm tắt phân bố dữ liệu trong repository

- **CSDL vận hành (`backend/data/`, ~3.3 MB):** Gồm 3 tệp SQLite nhúng (`documents.db`, `api_cache.db`, `vn_index.db`) bật chế độ WAL; trong Docker được lưu bền vững tại volume `vericite_data`.
- **Dữ liệu thực nghiệm (`benchmarks/data/` & `benchmarks/raw_pdfs/`, ~50 MB):** Chứa 79 tệp PDF đầu vào, 300 mẫu đối chuẩn chia cụm Union-Find (Train/Dev/Test không chồng lấp), 85 mẫu luật Tầng 4 và tập tiếng Việt/song ngữ.
- **Trọng số mô hình AI (~900 MB, không commit vào Git):** Hệ thống tự tải 3 mô hình MiniLM từ HuggingFace Hub ở lần chạy đầu tiên và lưu đệm vào volume `vericite_hf_cache` (hoặc `~/.cache/huggingface` khi chạy cục bộ).

---

## Yêu cầu tiên quyết

- **Chạy bằng Docker (khuyến nghị):** Docker Engine và Docker Compose v2.
- **Chạy thủ công (Local Dev):** Python `3.11+`, Node.js `20+` (`npm`), Git.
- **Tài nguyên:** CPU từ 4 nhân, RAM tối thiểu `8 GB` (khuyến nghị `16 GB` khi nạp đồng thời SBERT đơn ngữ, đa ngôn ngữ và NLI), ổ cứng trống `≥ 5 GB` và kết nối Internet để tải trọng số lần đầu cùng truy vấn API học thuật.

---

## Cài đặt & Quick Start

### Cách 1: Docker Compose (Khuyến nghị)

```bash
git clone https://github.com/Phong2111/veri-cite.git
cd veri-cite
docker compose up -d --build
```

Kiểm tra container đạt trạng thái `healthy`:

```bash
docker compose ps
```

Sau khi khởi chạy thành công:
- **Web UI:** `http://localhost:5173`
- **Backend API & Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

### Cách 2: Chạy thủ công (Local Dev)

1. **Tạo tệp biến môi trường từ mẫu:**

   ```bash
   # Linux / macOS
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

   ```powershell
   # Windows PowerShell
   Copy-Item backend\.env.example backend\.env
   Copy-Item frontend\.env.example frontend\.env
   ```

2. **Cài đặt và khởi chạy Backend (`port 8000`):**

   ```bash
   python -m venv .venv
   # Linux / macOS: source .venv/bin/activate
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1

   pip install torch --index-url https://download.pytorch.org/whl/cpu
   pip install -r backend/requirements.txt
   python -m backend.scripts.seed_users
   python -m uvicorn backend.main:app --reload --port 8000
   ```

3. **Cài đặt và khởi chạy Frontend (`port 5173`):**

   ```bash
   npm --prefix frontend ci
   npm --prefix frontend run dev
   ```

### Xác minh hệ thống hoạt động

```bash
curl http://localhost:8000/health
```

Kết quả mong đợi (`HTTP 200 OK`):

```json
{"status":"healthy","service":"VeriCite API","version":"1.0.0"}
```

### Tài khoản mặc định (Dev / Demo)

Khi khởi tạo `backend/data/documents.db` hoặc chạy `python -m backend.scripts.seed_users`, các tài khoản thử nghiệm sau được tạo sẵn:

| Vai trò | Email | Mật khẩu |
| :--- | :--- | :--- |
| **Admin** | `admin@vericite.edu` | `admin123` |
| **Lecturer** | `lecturer@university.edu` | `password123` |
| **Student** | `student.a@university.edu` | `password123` |

---

## Cách dùng & API

### Giao diện Web (`http://localhost:5173`)

1. Đăng nhập tại `/login` bằng tài khoản mẫu hoặc đăng ký tài khoản `student` / `lecturer` tại `/register`.
2. Tải lên tệp PDF tại `/dashboard` hoặc `/documents` (trình duyệt kiểm tra nhanh định dạng `.pdf` và giới hạn `≤ 25 MB`; máy chủ áp dụng hạn mức cấu hình động mặc định `50 MB`).
3. Theo dõi tiến độ 4 bước (`extract → verify → compare → report`) trực tiếp qua SSE trên `AnalysisProgressModal`.
4. Xem báo cáo tại `/reports/:id`: bấm từng dòng trích dẫn trên `CitationTable` để mở ngăn kéo XAI (`CitationDetailDrawer`), hoặc xuất báo cáo PDF tiếng Việt (`Summary PDF` / `Full Audit PDF`).
5. Với vai trò `admin`, mở `/admin` để truy cập 9 phân hệ quản trị (thống kê, người dùng/RBAC, tài liệu, ghi đè trích dẫn, sức khỏe pipeline, cấu hình nóng và nhật ký kiểm toán).

### Gọi REST API trực tiếp

```bash
# 1. Đăng nhập và lấy JWT access token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@vericite.edu","password":"admin123"}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 2. Tải lên PDF bất đồng bộ (khuyến nghị cho bài báo dài)
curl -X POST http://localhost:8000/api/v1/documents/upload-async \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@benchmarks/raw_pdfs/synthetic_essay_01.pdf"

# 3. Theo dõi tiến độ qua SSE (thay <job_id> từ bước 2)
curl -N "http://localhost:8000/api/v1/jobs/<job_id>/events?token=$TOKEN"
```

### Nhóm endpoint cốt lõi (38 endpoints: `GET /health` + 37 endpoints dưới `/api/v1`)

| Nhóm chức năng | Endpoint tiêu biểu | Mô tả |
| :--- | :--- | :--- |
| **System Health** | `GET /health`, `GET /api/v1/health/pipeline` | Kiểm tra trạng thái API, PyMuPDF, SQLite, Dual SBERT và NLI |
| **Auth & Profile** | `POST /api/v1/auth/login`, `/register`, `GET /auth/me` | Xác thực JWT HS256, băm mật khẩu bcrypt, truy vấn hồ sơ |
| **Upload & Jobs** | `POST /api/v1/documents/upload`, `/upload-async`, `GET /api/v1/jobs/{job_id}/events` | Phân tích đồng bộ/bất đồng bộ (HTTP 202), truyền tiến độ SSE & Polling dự phòng |
| **Reports & PDF** | `GET /api/v1/reports/{report_id}`, `/export-pdf?mode=summary\|full` | Xem chi tiết báo cáo XAI và xuất PDF UTF-8 chuẩn tiếng Việt |
| **User Workspace** | `GET /api/v1/documents/stats`, `GET/PUT /api/v1/settings`, `/api/v1/notifications` | KPI cá nhân, cấu hình chuẩn trích dẫn/ngưỡng và thông báo trong ứng dụng |
| **Admin (19 endpoints)** | `/api/v1/admin/*`, `GET /api/v1/admin/events` | Quản trị người dùng/tài liệu, Citation Override, cấu hình nóng, Audit Logs và Admin SSE |

---

## Cấu hình môi trường

Sao chép [backend/.env.example](backend/.env.example) thành `backend/.env` và [frontend/.env.example](frontend/.env.example) thành `frontend/.env`. Các biến lõi định nghĩa trong [backend/app/core/config.py](backend/app/core/config.py):

| Biến môi trường | Mặc định (`config.py`) | Mục đích |
| :--- | :--- | :--- |
| `CROSSREF_MAILTO` / `OPENALEX_MAILTO` | `research@vericite.org` | Email định danh Polite Pool cho CrossRef (`5.0 req/s`) và OpenAlex (`10.0 req/s`) |
| `OPENALEX_API_KEY` | *(trống)* | Khóa API miễn phí OpenAlex (mở rộng hạn mức lên $1/ngày, `10 req/s`) |
| `SEMANTIC_SCHOLAR_API_KEY` | *(trống)* | Khóa API tùy chọn nâng giới hạn Semantic Scholar từ `0.5 req/s` lên `1.0 req/s` |
| `CORE_API_KEY` | *(trống)* | Khóa API tùy chọn cho nguồn học thuật mở CORE v3 (`1.0 req/s`) |
| `ENABLE_VN_LOCAL` / `ENABLE_DOAJ` / `ENABLE_CORE` | `true` | Bật/tắt từng nguồn tra cứu phụ trợ (chỉ mục cục bộ `vn_index.db`, DOAJ, CORE) |
| `MAX_CONCURRENT_API_CALLS` | `3` | Số luồng song song tối đa trong `ThreadPoolExecutor` ở Tầng 2 |
| `CACHE_TTL_DAYS` | `30` | Thời gian sống (ngày) của bản ghi đệm trong `backend/data/api_cache.db` |
| `MULTILINGUAL_AUTO_ROUTING` | `true` | Tự động chuyển sang `paraphrase-multilingual-MiniLM-L12-v2` khi phát hiện tiếng Việt |
| `SIMILARITY_THRESHOLD` | `0.45` | Ngưỡng Cosine Similarity tối thiểu cho tiếng Anh (`0.42` cho đa ngôn ngữ) |
| `NLI_ENABLED` / `PREWARM_MODELS` | `true` | Bật Cross-Encoder NLI và nạp sẵn trọng số trong luồng nền khi khởi động |
| `JWT_SECRET_KEY` | *(dev key)* | Khóa ký JWT HS256 (thay bằng chuỗi ngẫu nhiên 32 byte khi triển khai thực tế) |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | *(trống)* / `gemini-2.5-flash` | Chỉ dùng ngoại tuyến cho kịch bản benchmark (`benchmarks/paper_eval/`), không gọi ở luồng sản xuất |

---

## Kiểm thử, CI & Benchmark

### Chạy bộ kiểm thử tự động và kiểm tra build

Luồng GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) tự động chạy hai job song song khi push/PR vào nhánh `master`/`main`:

```bash
# 1. Backend: 19 bộ pytest (381 hàm / 402 ca thu thập: 401 passed, 1 skipped)
ENABLE_LIVE_API_TEST=false PREWARM_MODELS=false TOKENIZERS_PARALLELISM=false python -m pytest -q

# 2. Frontend: kiểm tra kiểu tĩnh TypeScript và biên dịch production bundle
npm --prefix frontend run build
```

### Tái lập thực nghiệm Benchmark

```bash
# Chạy toàn diện Chế độ 1 (Extraction), Chế độ 2 (Decision) và Chế độ 3 (E2E Replay)
python benchmarks/evaluate.py --mode all --split all

# Chạy tập đối chuẩn Tiếng Việt & Song ngữ (VJOL_LOCAL FTS5 + E2E + xuất PDF UTF-8)
python -m benchmarks.scripts.evaluate_vn_benchmark

# (Tùy chọn) Thu hoạch thêm siêu dữ liệu tạp chí Việt Nam qua OAI-PMH 2.0 vào vn_index.db
python -m benchmarks.scripts.harvest_vn_sources
```

### Tóm tắt kết quả thực nghiệm (đối chiếu từ `benchmarks/reports/`)

Xem báo cáo đầy đủ tại [benchmarks/reports/evaluation_report.md](benchmarks/reports/evaluation_report.md) và hướng dẫn chi tiết tại [benchmarks/README.md](benchmarks/README.md).

| Kịch bản thực nghiệm | Quy mô tập mẫu | Kết quả đo được |
| :--- | :--- | :--- |
| **Mode 1 — Extraction (Tầng 1)** | `40` bài luận có nhãn + `39` PDF thực tế (`79` PDF) | `100.0%` Ref / In-text / Ghost F1 trên 40 bài luận; độ trễ trung bình `39.45 ms/tệp` (Median `7.01 ms`) |
| **Mode 2 — Decision Engine (Tầng 4)** | `85` fixtures chuẩn (ALL/TRAIN/DEV/TEST) | `100.0%` Accuracy, `100.0%` Macro F1 (đường chéo `85/85`), `0.01 ms/quyết định` |
| **Mode 3A — E2E Offline Replay** | `79` PDF / `200` trích dẫn có nhãn (chia 11 cụm Union-Find, `Group Overlap = 0`) | `100.0%` Accuracy, `100.0%` Macro F1, `100.0%` Binary Defect F1; trung vị `144.57 ms/tệp` (Mean `336.37 ms`) |
| **Mode 3B — Live External API E2E** | `15` bài luận / `75` trích dẫn (gọi trực tiếp 5 API quốc tế) | `90.7%` Accuracy, `89.2%` Macro F1, `95.9%` Binary Defect F1 (Type 1 `100.0%`, Type 2 `93.3%`, Type 3 `80.0%`, Type 4 `100.0%`) |
| **Mode 3C — Tiếng Việt & Song ngữ** | `2` PDF / `12` trích dẫn có nhãn + `4` lỗi cấu trúc | `100.0%` Accuracy (`12/12`), bắt đủ `2/2` Ghost & `2/2` Orphan, FTS5 trung bình `1.62 ms`, xuất `4/4` PDF UTF-8 |

---

## Xử lý sự cố thường gặp

| Triệu chứng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| Container `vericite-backend` khởi động lâu ở lần đầu (`~1–2 phút`) | Hệ thống đang tải ~900 MB trọng số SBERT & NLI từ HuggingFace Hub | Chờ hoàn tất lần đầu; trọng số được lưu trong volume `vericite_hf_cache` cho các lần sau. Có thể đặt `PREWARM_MODELS=false` khi phát triển. |
| Phản hồi chậm hoặc gặp `HTTP 429` khi phân tích tài liệu dài | Chạm hạn mức công cộng của Semantic Scholar (`0.5 req/s`) | Điền `CROSSREF_MAILTO`, `OPENALEX_MAILTO`, và bổ sung `SEMANTIC_SCHOLAR_API_KEY` / `CORE_API_KEY` trong `backend/.env`. |
| Windows PowerShell chặn chạy `Activate.ps1` | Chính sách ExecutionPolicy mặc định trên Windows | Chạy `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` rồi kích hoạt lại `.\.venv\Scripts\Activate.ps1`. |
| Muốn làm mới hoàn toàn dữ liệu SQLite trong Docker | Volume `vericite_data` vẫn giữ tệp `.db` cũ | Chạy `docker compose down -v` (xóa volume) rồi `docker compose up -d --build`. |

---

## Nhóm thực hiện & Giấy phép

Đề tài học phần **Dự án Công nghệ Thông tin** — **Khoa Công nghệ Thông tin, Trường Đại học Tôn Đức Thắng**:

- **Giảng viên hướng dẫn:** ThS. Võ Thị Kim Anh
- **Sinh viên thực hiện:** Lê Văn Triều An (`52300002`) & Võ Thanh Phong (`52300050`)

Mã nguồn phân phối theo giấy phép **MIT**. Xem toàn văn tại [LICENSE](LICENSE).
