# 📚 VeriCite — Automated Source Hallucination Checker

> **Hệ thống chấm điểm tự động và phát hiện "Ảo giác nguồn tài liệu" trong bài viết học thuật / tiểu luận sinh viên qua kiến trúc Neuro-Symbolic Logic Checkers.**

---

## 📑 Mục lục

1. [Giới thiệu tổng quan](#1-giới-thiệu-tổng-quan)
2. [Những thứ cần chuẩn bị (Prerequisites)](#2-những-thứ-cần-chuẩn-bị-prerequisites)
   - [2.1. Yêu cầu hệ thống](#21-yêu-cầu-hệ-thống)
   - [2.2. Khởi tạo môi trường ảo (Virtual Environment)](#22-khởi-tạo-môi-trường-ảo-virtual-environment)
   - [2.3. Cài đặt các thư viện phụ thuộc](#23-cài-đặt-các-thư-viện-phụ-thuộc)
   - [2.4. Cấu hình biến môi trường (.env)](#24-cấu-hình-biến-môi-trường-env)
   - [2.5. Chuẩn bị dữ liệu Benchmark](#25-chuẩn-bị-dữ-liệu-benchmark)
3. [Hướng dẫn chạy kiểm thử (Testing Guide)](#3-hướng-dẫn-chạy-kiểm-thử-testing-guide)
   - [3.1. Chạy Unit Tests tự động bằng Pytest](#31-chạy-unit-tests-tự-động-bằng-pytest)
   - [3.2. Kiểm thử bóc tách file PDF thực tế (Integration Test)](#32-kiểm-thử-bóc-tách-file-pdf-thực-tế-integration-test)
   - [3.3. Kiểm thử tải PDF bài báo mẫu từ arXiv](#33-kiểm-thử-tải-pdf-bài-báo-mẫu-từ-arxiv)
   - [3.4. Kiểm thử sinh dữ liệu Ground Truth với LLM](#34-kiểm-thử-sinh-dữ-liệu-ground-truth-với-llm)
   - [3.5. Kiểm thử Backend API Server (FastAPI)](#35-kiểm-thử-backend-api-server-fastapi)
4. [Cấu trúc mã nguồn phục vụ kiểm thử](#4-cấu-trúc-mã-nguồn-phục-vụ-kiểm-thử)
5. [Các lỗi thường gặp và cách khắc phục (Troubleshooting)](#5-các-lỗi-thường-gặp-và-cách-khắc-phục-troubleshooting)

---

## 1. Giới thiệu tổng quan

VeriCite kết hợp 3 tầng xử lý (**Neuro-Symbolic Architecture**) để kiểm tra tính xác thực của tài liệu tham khảo:

1. **Tầng 1 (Symbolic Parser):** Dùng biểu thức chính quy (Regex) và phân tích cú pháp để bóc tách trích dẫn trong văn bản (*In-text citations*) và danh mục tài liệu tham khảo (*Reference List*) chuẩn IEEE, APA 7... từ file PDF.
2. **Tầng 2 (Link/Existence Validator):** Truy vấn chéo các cơ sở dữ liệu học thuật mở (**CrossRef**, **Semantic Scholar**, **OpenAlex**, **arXiv**) để xác thực xem bài báo / tác giả / DOI có tồn tại trên thực tế không.
3. **Tầng 3 (Neuro Similarity Checker):** Dùng mô hình Sentence-BERT (Embeddings) để so sánh độ tương đồng ngữ nghĩa giữa câu trích dẫn trong bài với tóm tắt (Abstract) của nguồn thực tế nhằm phát hiện trường hợp trích dẫn đúng nguồn nhưng sai ngữ cảnh.

---

## 2. Những thứ cần chuẩn bị (Prerequisites)

### 2.1. Yêu cầu hệ thống

- **Hệ điều hành:** Windows 10/11, macOS, hoặc Linux.
- **Python:** Phiên bản **Python 3.10+** (khuyến nghị Python 3.11 hoặc 3.12 / 3.13).
- **Node.js & npm:** (Tùy chọn) Node 18+ nếu muốn chạy phần `frontend/`.
- **Git:** Để quản lý mã nguồn.

### 2.2. Khởi tạo môi trường ảo (Virtual Environment)

Mở terminal tại thư mục gốc của dự án (`veri-cite`):

#### Trên Windows (PowerShell / CMD):

```powershell
# Tạo môi trường ảo tên .venv
python -m venv .venv

# Kích hoạt môi trường ảo
# Trên PowerShell:
.venv\Scripts\Activate.ps1
# Hoặc trên CMD:
.venv\Scripts\activate.bat
```

#### Trên Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

> 💡 **Lưu ý:** Sau khi kích hoạt, tên `(.venv)` sẽ xuất hiện ở đầu dòng lệnh.

---

### 2.3. Cài đặt các thư viện phụ thuộc

Cài đặt toàn bộ các gói thư viện cần thiết cho Backend và bộ công cụ kiểm thử:

```bash
# Nâng cấp pip lên bản mới nhất
python -m pip install --upgrade pip

# Cài đặt requirements cho Backend và Test
pip install -r backend/requirements.txt
```

Nếu chạy thêm các script benchmark sinh dữ liệu với LLM hoặc mô hình embedding, cài thêm:

```bash
pip install openai sentence-transformers scikit-learn
```

---

### 2.4. Cấu hình biến môi trường (`.env`)

Tạo file `.env` tại thư mục gốc của dự án (`veri-cite/.env`) hoặc trong `backend/.env`:

```ini
# OpenAI API Key (Dùng khi chạy script benchmarks/scripts/make_ground_truth.py)
# Google AI Studio API Key (Dùng khi chạy script benchmarks/scripts/make_ground_truth.py)
# Lấy key miễn phí tại: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_google_ai_studio_api_key_here
GEMINI_MODEL=gemini-2.5-flash
OPENAI_MODEL=gpt-4o-mini

# (Tùy chọn) Custom Endpoint nếu dùng OpenAI-compatible API:
# OPENAI_BASE_URL=https://api.openai.com/v1

# Cấu hình API học thuật (Tùy chọn để tăng rate limit):
# SEMANTIC_SCHOLAR_API_KEY=your_key_here
# CROSSREF_MAILTO=your_email@example.com
```

---

### 2.5. Chuẩn bị dữ liệu Benchmark

Dự án đã có sẵn dữ liệu benchmark trong thư mục `benchmarks/`:

- `benchmarks/data/scicite.tar.gz`: Tập dữ liệu trích dẫn khoa học SciCite.
- `benchmarks/ground_truth_dataset.json`: Dữ liệu Ground Truth gồm 30–50 bài test gắn nhãn (`VERIFIED`, `SUSPICIOUS`, `HALLUCINATED`).
- `benchmarks/scicite_cs_samples.json`: Các mẫu citation ngành Khoa học Máy tính đã lọc.

Để tải thêm các file PDF bài báo thực tế làm mẫu kiểm thử, xem mục 3.3.

---

## 3. Hướng dẫn chạy kiểm thử (Testing Guide)

### 3.1. Chạy Unit Tests tự động bằng Pytest

Hệ thống kiểm thử sử dụng `pytest` để kiểm tra độ chính xác của các parser, validator và luồng xử lý.

#### Chạy toàn bộ test suites:

> ⚠️ **Quan trọng:** Luôn chạy lệnh `python -m pytest` từ thư mục gốc của dự án (`veri-cite`) để Python nhận diện đúng module `backend`.

```bash
python -m pytest
```

#### Chạy chi tiết (Verbose) kèm in log:

```bash
python -m pytest -v -s
```

#### Chạy riêng từng module kiểm thử:

```bash
# Kiểm thử bóc tách References (IEEE, APA, DOI, Unicode quotes, gãy dòng)
python -m pytest backend/tests/test_parser.py -v

# Kiểm thử tầng tra cứu Validator (API CrossRef, Semantic Scholar, Fuzzy Matcher)
python -m pytest backend/tests/test_validator.py -v

# Kiểm thử tầng Neuro Similarity (Sentence Embeddings / NLI)
python -m pytest backend/tests/test_neuro.py -v
```

#### Chạy một test case cụ thể:

```bash
# Kiểm thử riêng bộ phân tích chuẩn IEEE
python -m pytest backend/tests/test_parser.py -k "test_parse_ieee_standard" -v

# Kiểm thử xử lý tài liệu gãy dòng
python -m pytest backend/tests/test_parser.py -k "test_line_wrapping_handling" -v
```

---

### 3.2. Kiểm thử bóc tách file PDF thực tế (Integration Test)

Test case `test_extract_real_pdf` trong `backend/tests/test_parser.py` sẽ tự động quét các file PDF trong thư mục `benchmarks/raw_pdfs/` để trích xuất văn bản thực tế.

1. **Chuẩn bị file PDF:** Tải bài báo mẫu theo mục 3.3 hoặc copy các file PDF bài báo/tiểu luận vào thư mục `benchmarks/raw_pdfs/`.
2. **Chạy kiểm thử:**
   ```bash
   python -m pytest backend/tests/test_parser.py -k "test_extract_real_pdf" -v -s
   ```

---

### 3.3. Kiểm thử tải PDF bài báo mẫu từ arXiv

Dự án cung cấp script tự động tải các bài báo học thuật theo nhiều chủ đề CNTT (AI, LLM, Microservices, RAG, Blockchain) từ arXiv API:

```bash
python benchmarks/scripts/download_papers.py
```

- Các file PDF sau khi tải về sẽ được lưu tự động tại `benchmarks/raw_pdfs/`.
- File manifest ghi nhận metadata sẽ được lưu tại `benchmarks/dataset_manifest.json`.

---

### 3.4. Kiểm thử sinh dữ liệu Ground Truth với LLM

Để tạo ra bộ dữ liệu đối sánh chứa các mẫu trích dẫn Thật (`VERIFIED`), Nghi ngờ (`SUSPICIOUS` - sai metadata / sai ngữ cảnh) và Bịa đặt (`HALLUCINATED` - Type 1 fabricated):

1. Đảm bảo đã điền `GEMINI_API_KEY` (Google AI Studio API Key) vào file `backend/.env`.
2. Chạy script tạo Ground Truth:
   ```bash
   python benchmarks/scripts/make_ground_truth.py
   ```
3. Kết quả được lưu và cập nhật trực tiếp vào `benchmarks/ground_truth_dataset.json`.

---

### 3.5. Kiểm thử Backend API Server (FastAPI)

Khởi chạy server backend cục bộ:

```bash
uvicorn backend.main:app --reload --port 8000
```

Hoặc:

```bash
python backend/main.py
```

Truy cập giao diện tài liệu tương tác để test API thủ công qua trình duyệt:

- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

Các endpoint kiểm thử chính:

- `POST /api/v1/upload`: Tải file PDF tiểu luận lên hệ thống.
- `POST /api/v1/analyze/{doc_id}`: Bắt đầu tiến trình phân tích bóc tách và đối soát.
- `GET /api/v1/reports/{doc_id}`: Nhận kết quả báo cáo JSON / giải thích trực quan.

---

## 4. Cấu trúc mã nguồn phục vụ kiểm thử

```text
veri-cite/
├── backend/
│   ├── app/
│   │   ├── modules/
│   │   │   ├── parser/           # Bóc tách PDF & danh mục trích dẫn (Symbolic Layer)
│   │   │   ├── validator/        # Truy vấn CrossRef, Semantic Scholar, OpenAlex
│   │   │   ├── neuro_checker/    # Tính tương đồng ngữ nghĩa bằng Sentence-BERT
│   │   │   └── decision_engine/  # Bộ luật phân loại Xanh / Vàng / Đỏ (XAI)
│   │   └── schemas/              # Pydantic schemas (ReferenceEntry, InTextCitation...)
│   └── tests/
│       ├── test_parser.py        # Bộ 12+ Unit & Integration tests cho Parser & PDF
│       ├── test_validator.py     # Unit tests cho các client API học thuật & Fuzzy match
│       └── test_neuro.py         # Unit tests cho Embedder & Cosine Similarity
│
├── benchmarks/
│   ├── raw_pdfs/                 # Nơi chứa các file PDF bài báo thực tế để test
│   ├── ground_truth_dataset.json # Bộ dữ liệu kiểm thử chuẩn có gán nhãn
│   ├── evaluate.py               # Script tính Precision, Recall, F1-Score
│   └── scripts/
│       ├── download_papers.py    # Tự động crawl PDF từ arXiv
│       └── make_ground_truth.py  # Sinh mẫu citation giả/thật qua LLM
│
└── .env                          # Biến môi trường & API Keys
```

---

## 5. Các lỗi thường gặp và cách khắc phục (Troubleshooting)

### ❌ Lỗi 1: `ModuleNotFoundError: No module named 'backend'`

- **Nguyên nhân:** Chạy lệnh `pytest` trực tiếp mà không có đường dẫn module trong `PYTHONPATH`.
- **Cách khắc phục:** Luôn chạy bằng lệnh:

  ```bash
  python -m pytest
  ```

  hoặc thiết lập biến môi trường trước khi chạy:- Trên PowerShell: `$env:PYTHONPATH="."`

  - Trên Linux/macOS: `export PYTHONPATH=.`

### ❌ Lỗi 2: `SKIPPED [1] backend/tests/test_parser.py: Chưa có file PDF trong benchmarks/raw_pdfs...`

- **Nguyên nhân:** Chưa có file PDF mẫu nào để chạy kiểm thử tích hợp thực tế.
- **Cách khắc phục:** Chạy lệnh tải bài báo từ arXiv:

  ```bash
  python benchmarks/scripts/download_papers.py
  ```

  sau đó chạy lại `python -m pytest`.

### ❌ Lỗi 3: `UnicodeEncodeError` hoặc lỗi font tiếng Việt trên terminal Windows

- **Nguyên nhân:** Console Windows sử dụng bảng mã mặc định không phải UTF-8.
- **Cách khắc phục:** Chạy lệnh sau trên PowerShell trước khi chạy script:
  ```powershell
  [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
  $env:PYTHONIOENCODING = "utf-8"
  ```

### ❌ Lỗi 4: `RateLimitError` khi gọi API (OpenAI / Semantic Scholar)

- **Cách khắc phục:**
  - Với Semantic Scholar: Hệ thống tự động chuyển vùng dự phòng sang CrossRef hoặc OpenAlex API.
  - Với OpenAI: Đảm bảo tài khoản OpenAI còn quota khả dụng hoặc cấu hình endpoint `OPENAI_BASE_URL` trong `.env`.
