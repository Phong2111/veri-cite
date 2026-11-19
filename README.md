<div align="center">

# VeriCite

**Hệ thống kiểm chứng nguồn tài liệu học thuật và phát hiện ảo giác trích dẫn trên bài viết PDF theo kiến trúc Neuro-Symbolic 4 tầng.**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](docker-compose.yml)
[![Tests](https://img.shields.io/badge/Pytest-391%20passed-22C55E?logo=pytest&logoColor=white)](backend/tests)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Tổng quan](#tổng-quan) • [Kiến trúc](#kiến-trúc-4-tầng) • [Quick Start](#cài-đặt--quick-start) • [Cách dùng](#cách-dùng) • [API & Kiểm thử](#api--kiểm-thử) • [Cấu hình](#cấu-hình) • [Giấy phép](#giấy-phép)

</div>

<br/>

<table>
  <tr>
    <td width="50%">
      <img src="scratch/shots/final/fig_dashboard.png" alt="VeriCite Analysis Report" width="100%"/>
      <p align="center"><sub>Báo cáo điểm liêm chính (0 đến 100) và danh sách phân loại trích dẫn</sub></p>
    </td>
    <td width="50%">
      <img src="scratch/shots/final/fig_drawer.png" alt="VeriCite XAI Diagnostic Drawer" width="100%"/>
      <p align="center"><sub>Khung giải thích XAI đối chiếu phát biểu, tóm tắt nguồn và ngưỡng ngữ nghĩa</sub></p>
    </td>
  </tr>
</table>

---

## Tổng quan

VeriCite tiếp nhận tiểu luận hoặc bài báo học thuật định dạng PDF (tiếng Anh, tiếng Việt, song ngữ), bóc tách từng trích dẫn, đối soát tồn tại qua các CSDL học thuật mở và đánh giá mức độ phù hợp ngữ cảnh giữa phát biểu trong bài với tóm tắt (abstract) gốc.

Hệ thống phát hiện 4 nhóm sai phạm trích dẫn:

| Loại lỗi | Nhãn hệ thống | Bản chất sai phạm |
| :--- | :--- | :--- |
| **Type 1** | `HALLUCINATED` / `UNVERIFIED` | Nguồn tài liệu bịa đặt, không tồn tại trên các CSDL học thuật. |
| **Type 2** | `METADATA_MISMATCH` | Bài báo có thật nhưng sai lệch tiêu đề, danh sách tác giả hoặc năm xuất bản. |
| **Type 3** | `SUSPICIOUS` | Nguồn có thật nhưng câu phát biểu trong bài lệch ngữ cảnh hoặc mâu thuẫn với tóm tắt gốc. |
| **Type 4** | `HALLUCINATED` / `SUSPICIOUS` | Trích dẫn ma trong thân bài (Forward Ghost) hoặc tài liệu mồ côi ở mục tham khảo (Backward Orphan). |

### Tính năng chính

- **Bóc tách đa chuẩn trích dẫn:** Hỗ trợ IEEE `[1]`, APA 7 `(Author, YYYY)`, Natbib/AAAI, Springer LNCS `1. Author: Title`, xử lý bố cục 2 cột và tách mục lục/phụ lục.
- **Đối soát phân tầng 6 nguồn + Cache SQLite:** Truy vấn tuần tự theo độ ưu tiên qua `CrossRef`, `OpenAlex`, `Semantic Scholar`, `DOAJ`, `CORE` và chỉ mục cục bộ OAI-PMH tiếng Việt (`VJOL_LOCAL` FTS5), tự động làm giàu abstract khi nguồn chính bị thiếu.
- **Định tuyến đa ngôn ngữ tự động:** Tự động chọn `all-MiniLM-L6-v2` cho tiếng Anh và `paraphrase-multilingual-MiniLM-L12-v2` cho tiếng Việt/song ngữ, kết hợp Cross-Encoder NLI (`nli-MiniLM2-L6-H768`).
- **Giải thích XAI & Xuất PDF UTF-8:** Sinh mã luật quyết định (`RULE_01`..`RULE_07`), điểm liêm chính học thuật (`0..100`), xuất báo cáo `Summary PDF` và `Full Audit PDF` giữ nguyên dấu tiếng Việt.
- **Phân quyền & Quản trị:** Xác thực JWT, theo dõi tiến độ trực tiếp qua SSE (`/jobs/{id}/events`), trang quản trị `/admin` theo dõi sức khỏe pipeline, cấu hình ngưỡng động và nhật ký kiểm toán.

---

## Kiến trúc 4 tầng

```mermaid
flowchart LR
    PDF["PDF Học thuật"] --> T1["Tầng 1: Symbolic Parser & Mapper"]
    T1 --> T2["Tầng 2: Existence & Metadata Validator"]
    T2 --> T3["Tầng 3: Neuro Similarity & NLI"]
    T3 --> T4["Tầng 4: Decision Engine & XAI"]
    T4 --> OUT["React UI / REST API / PDF Export"]
```

| Tầng | Module chính | Công nghệ & Nguồn dữ liệu |
| :--- | :--- | :--- |
| **1. Parser & Mapper** | `backend/app/modules/parser/` | PyMuPDF, Regex Unicode, ghép cặp lưỡng phân In-text ↔ Reference |
| **2. Validator** | `backend/app/modules/validator/` | CrossRef, OpenAlex, Semantic Scholar, DOAJ, CORE, VJOL FTS5, RapidFuzz, SQLite Cache |
| **3. Neuro Checker** | `backend/app/modules/neuro_checker/` | Sentence-BERT (`all-MiniLM-L6-v2`, `paraphrase-multilingual-MiniLM-L12-v2`), NLI Cross-Encoder |
| **4. Decision & XAI** | `backend/app/modules/decision_engine/` | `NeuroSymbolicRuleEngine`, `ScoreCalculator`, `ExplanationGenerator` |

---

## Yêu cầu tiên quyết

- **Chạy bằng Docker (khuyến nghị):** Docker Engine và Docker Compose v2.
- **Chạy thủ công (Local Dev):** Python `3.11+`, Node.js `20+` (`npm`), Git.
- **Tài nguyên:** RAM tối thiểu `4 GB` (trọng số Sentence-BERT và NLI khoảng `900 MB` ở lần tải đầu) và kết nối Internet để truy vấn API học thuật.

---

## Cài đặt & Quick Start

### Cách 1: Docker Compose (Khuyến nghị)

```bash
git clone https://github.com/Phong2111/veri-cite.git
cd veri-cite
docker compose up --build
```

Sau khi container khởi động xong:
- **Web UI:** `http://localhost:5173`
- **Backend API & Swagger:** `http://localhost:8000/docs`

### Cách 2: Cài đặt thủ công (Local Dev)

1. **Tạo cấu hình môi trường cho Backend và Frontend:**
   ```bash
   cp backend/.env.example backend/.env
   printf "VITE_USE_MOCK=false\nVITE_API_URL=/api/v1\n" > frontend/.env
   ```
   *(Windows PowerShell: `Copy-Item backend\.env.example backend\.env` và `Set-Content frontend\.env @("VITE_USE_MOCK=false","VITE_API_URL=/api/v1")`)*

2. **Cài đặt và chạy Backend (`port 8000`):**
   ```bash
   python -m venv .venv
   # Linux/macOS: source .venv/bin/activate
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1

   pip install torch --index-url https://download.pytorch.org/whl/cpu
   pip install -r backend/requirements.txt
   python -m uvicorn backend.main:app --reload --port 8000
   ```

3. **Cài đặt và chạy Frontend (`port 5173`):**
   ```bash
   npm --prefix frontend install
   npm --prefix frontend run dev
   ```

### Xác minh hệ thống hoạt động

```bash
curl http://localhost:8000/health
```

Kết quả mong đợi:

```json
{"status":"healthy","service":"VeriCite API","version":"1.0.0"}
```

### Tài khoản mặc định (Dev / Demo)

Khi khởi tạo `backend/data/documents.db` lần đầu, hệ thống tự động tạo các tài khoản thử nghiệm:

| Vai trò | Email | Mật khẩu |
| :--- | :--- | :--- |
| **Admin** | `admin@vericite.edu` | `admin123` |
| **Lecturer** | `thanhphongvo21112005@gmail.com` | `password123` |
| **Student** | `student.a@university.edu` | `password123` |

---

## Cách dùng

### Giao diện Web (`http://localhost:5173`)

1. Đăng nhập tại `/login` bằng tài khoản mẫu hoặc đăng ký tài khoản mới.
2. Tải lên tệp PDF bài viết tại `/dashboard` hoặc `/documents`.
3. Mở trang `/reports/{report_id}` để lọc kết quả, nhấp từng hàng trích dẫn xem bảng giải thích XAI (điểm cosine, xác suất NLI, liên kết bài báo gốc) hoặc chọn `Export PDF` (`Summary PDF` / `Full Audit PDF`).
4. Với tài khoản `admin`, truy cập `/admin/pipeline` và `/admin/settings` để theo dõi sức khỏe từng nguồn API và điều chỉnh ngưỡng phân loại.

### Gọi REST API trực tiếp

```bash
# 1. Lấy JWT access token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@vericite.edu","password":"admin123"}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 2. Tải lên tệp PDF và nhận báo cáo kiểm chứng JSON
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@path/to/essay.pdf"
```

---

## API & Kiểm thử

### Các endpoint chính (`/api/v1`)

| Phương thức | Endpoint | Mô tả |
| :--- | :--- | :--- |
| `GET` | `/health` & `/api/v1/health/pipeline` | Kiểm tra trạng thái API, PyMuPDF, SQLite, Embedder và NLI |
| `POST` | `/api/v1/auth/login` & `/auth/register` | Đăng nhập JWT hoặc đăng ký người dùng |
| `POST` | `/api/v1/documents/upload` | Tải PDF và phân tích đồng bộ (hỗ trợ `?async_mode=true`) |
| `POST` | `/api/v1/documents/upload-async` | Khởi tạo job bất đồng bộ trả về `job_id`, `poll_url`, `stream_url` |
| `GET` | `/api/v1/jobs/{job_id}/events` | Luồng SSE cập nhật tiến độ theo 4 giai đoạn |
| `GET` | `/api/v1/reports/{report_id}` | Truy xuất báo cáo chi tiết từng trích dẫn |
| `GET` | `/api/v1/reports/{report_id}/export-pdf` | Xuất báo cáo PDF (`?mode=summary` hoặc `?mode=full`) |
| `GET` | `/api/v1/admin/pipeline` & `/admin/settings` | Kiểm tra sức khỏe provider và cấu hình hệ thống (Admin) |

### Chạy bộ kiểm thử & Benchmark

```bash
# Toàn bộ unit & integration tests (391 passed, 1 skipped)
python -m pytest

# Benchmark toàn diện Tầng 1, Tầng 4 và E2E Replay (train / dev / test / all)
python benchmarks/evaluate.py --mode all --split all

# Benchmark riêng tiếng Việt & song ngữ (FTS5 + E2E + xuất PDF UTF-8)
python -m benchmarks.scripts.evaluate_vn_benchmark
```

### Tóm tắt kết quả thực nghiệm đã xác minh

Xem báo cáo đầy đủ tại [benchmarks/reports/evaluation_report.md](benchmarks/reports/evaluation_report.md) và hướng dẫn chi tiết tại [benchmarks/README.md](benchmarks/README.md).

| Bộ kiểm thử | Quy mô | Kết quả đo được |
| :--- | :--- | :--- |
| **Extraction (Tầng 1)** | `40` synthetic + `39` PDF thực tế | `100.0%` Ref / In-text / Ghost F1 trên synthetic (`40.9 ms/file`); `100.0%` mapping trên Springer LNCS |
| **Decision Engine (Tầng 4)** | `85` fixtures độc lập | `100.0%` Accuracy, `100.0%` Macro F1 (`0.004 ms/quyết định`) |
| **E2E Offline Replay** | `200` citations (`train/dev/test/all`) | `100.0%` Accuracy, `100.0%` Macro F1 (`294.8 ms/file`) |
| **Tiếng Việt & Song ngữ** | `12` citations + `2` Ghost + `2` Orphan | `100.0%` Accuracy (`12/12`), FTS5 trung bình `1.98 ms` |
| **Live E2E (API thật)** | `15` essays / `75` citations | `90.7%` Accuracy, `95.9%` Binary Defect F1 (Type 1 `100%`, Type 2 `93.3%`, Type 3 `80.0%`, Type 4 `100%`) |

---

## Cấu hình

Sao chép [backend/.env.example](backend/.env.example) thành `backend/.env` để tùy chỉnh. Các biến cốt lõi:

| Biến môi trường | Mặc định | Mục đích |
| :--- | :--- | :--- |
| `CROSSREF_MAILTO` / `OPENALEX_MAILTO` | `research@vericite.org` | Email vào polite pool để nâng hạn mức gọi CrossRef và OpenAlex |
| `SEMANTIC_SCHOLAR_API_KEY` | *(trống)* | Khóa API tùy chọn tăng tốc Semantic Scholar từ `0.9` lên `10 req/s` |
| `CORE_API_KEY` | *(trống)* | Khóa API tùy chọn kích hoạt nguồn CORE v3 |
| `ENABLE_VN_LOCAL` | `true` | Bật tra cứu chỉ mục cục bộ OAI-PMH tiếng Việt (`backend/data/vn_index.db`) |
| `MULTILINGUAL_AUTO_ROUTING` | `true` | Tự động định tuyến mô hình đa ngôn ngữ cho văn bản tiếng Việt |
| `SIMILARITY_THRESHOLD` | `0.45` | Ngưỡng cosine tối thiểu cho tiếng Anh (`0.42` cho đa ngôn ngữ) |
| `NLI_ENABLED` | `true` | Bật Cross-Encoder NLI phát hiện phát biểu mâu thuẫn với abstract |
| `JWT_SECRET_KEY` | *(dev key)* | Khóa ký JWT (bắt buộc thay bằng chuỗi ngẫu nhiên mạnh khi triển khai thật) |

---

## Cấu trúc dự án

```text
veri-cite/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # REST API (upload, reports, jobs, admin, auth)
│   │   ├── core/               # Settings, JWT security, Unicode utilities
│   │   ├── db/                 # SQLite DocumentStore, CacheManager, VNIndexStore
│   │   ├── modules/
│   │   │   ├── parser/         # Tầng 1: PDFExtractor, RefListParser, InTextParser, Mapper
│   │   │   ├── validator/      # Tầng 2: 6 nguồn API/FTS5, FuzzyMatcher, VerificationService
│   │   │   ├── neuro_checker/  # Tầng 3: TextEmbedder, SimilarityChecker, NLIChecker
│   │   │   └── decision_engine/# Tầng 4: Rules, ScoreCalculator, Explainability
│   │   └── services/           # PipelineService, JobManager (SSE), PDFReportGenerator
│   ├── tests/                  # 391 unit & integration tests (pytest)
│   ├── Dockerfile              # CPU-only PyTorch + FastAPI image
│   └── .env.example            # Mẫu biến môi trường backend
├── frontend/                   # React 18 + TypeScript + Vite + TailwindCSS UI
├── benchmarks/                 # Harness đánh giá (evaluate.py), tập dữ liệu & báo cáo
├── docs/                       # Tài liệu thiết kế hệ thống, kiến trúc và kiểm toán
├── docker-compose.yml          # Triển khai 2 container (backend + frontend)
├── pytest.ini                  # Cấu hình pytest
└── LICENSE                     # Giấy phép MIT
```

---

## Giấy phép

Phân phối theo giấy phép **MIT**. Xem toàn văn tại [LICENSE](LICENSE).
