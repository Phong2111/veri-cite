# 🧪 TÀI LIỆU ĐẶC TẢ VÀ KẾ HOẠCH KIỂM THỬ HỆ THỐNG (TEST DOCUMENTATION & TEST CASES)

> **Dự án:** VeriCite — Automated Source Hallucination Checker  
> **Đề tài:** Hệ thống chấm điểm tự động và phát hiện "Ảo giác nguồn tài liệu" trong tiểu luận sinh viên qua kiến trúc Neuro-Symbolic Logic Checkers  
> **Mã sinh viên:** Võ Thanh Phong (52300050) & Lê Văn Triều An (52300002)  
> **Giảng viên hướng dẫn:** ThS. Võ Thị Kim Anh  
> **Phiên bản:** v1.0 — Chuẩn ISO/IEC/IEEE 29119 Software Testing Standard  
> **Ngày cập nhật:** 26/09/2026  

---

## 📑 Mục lục

1. [Tổng quan & Mục đích kiểm thử](#1-tổng-quan--mục-đích-kiểm-thử)
2. [Chiến lược & Kiến trúc kiểm thử (Testing Strategy)](#2-chiến-lược--kiến-trúc-kiểm-thử-testing-strategy)
   - 2.1 [Kim tự tháp kiểm thử (Test Pyramid)](#21-kim-tự-tháp-kiểm-thử-test-pyramid)
   - 2.2 [Tiếp cận kiểm thử theo 3 tầng Neuro-Symbolic](#22-tiếp-cận-kiểm-thử-theo-3-tầng-neuro-symbolic)
   - 2.3 [Các cấp độ kiểm thử áp dụng](#23-các-cấp-độ-kiểm-thử-áp-dụng)
3. [Môi trường, Thư viện & Công cụ kiểm thử](#3-môi-trường-thư-viện--công-cụ-kiểm-thử)
4. [Ma trận truy xuất nguồn gốc yêu cầu (RTM - Requirements Traceability Matrix)](#4-ma-trận-truy-xuất-nguồn-gốc-yêu-cầu-rtm---requirements-traceability-matrix)
5. [Đặc tả chi tiết bộ Test Cases (Detailed Test Cases Specification)](#5-đặc-tả-chi-tiết-bộ-test-cases-detailed-test-cases-specification)
   - 5.1 [Bộ Test Suite 1: Symbolic Parser & Extractor (Tầng 1)](#51-bộ-test-suite-1-symbolic-parser--extractor-tầng-1)
   - 5.2 [Bộ Test Suite 2: In-Text Citation Parser & Citation Mapper (Tầng 1)](#52-bộ-test-suite-2-in-text-citation-parser--citation-mapper-tầng-1)
   - 5.3 [Bộ Test Suite 3: Link & Existence Validator (Tầng 2)](#53-bộ-test-suite-3-link--existence-validator-tầng-2)
   - 5.4 [Bộ Test Suite 4: Neuro Similarity & NLI Checker (Tầng 3)](#54-bộ-test-suite-4-neuro-similarity--nli-checker-tầng-3)
   - 5.5 [Bộ Test Suite 5: Decision Engine, Rules Matrix & Score Calculator](#55-bộ-test-suite-5-decision-engine-rules-matrix--score-calculator)
   - 5.6 [Bộ Test Suite 6: Closed-Loop Integration Pipeline](#56-bộ-test-suite-6-closed-loop-integration-pipeline)
   - 5.7 [Bộ Test Suite 7: Backend API Endpoints (FastAPI)](#57-bộ-test-suite-7-backend-api-endpoints-fastapi)
   - 5.8 [Bộ Test Suite 8: Frontend UI & User Acceptance Testing (UAT)](#58-bộ-test-suite-8-frontend-ui--user-acceptance-testing-uat)
   - 5.9 [Bộ Test Suite 9: Benchmark & Quantitative Evaluation (Đánh giá học máy)](#59-bộ-test-suite-9-benchmark--quantitative-evaluation-đánh-giá-học-máy)
6. [Quy trình thực thi kiểm thử & Đo lường độ phủ (Code Coverage)](#6-quy-trình-thực-thi-kiểm-thử--đo-lường-độ-phủ-code-coverage)
7. [Tiêu chuẩn nghiệm thu & Quản lý lỗi (Defect & Acceptance Criteria)](#7-tiêu-chuẩn-nghiệm-thu--quản-lý-lỗi-defect--acceptance-criteria)

---

## 1. Tổng quan & Mục đích kiểm thử

Tài liệu này xác định kế hoạch, phạm vi, chiến lược và danh mục các trường hợp kiểm thử (**Test Cases**) chi tiết cho hệ thống **VeriCite**.

### Mục đích chính:
1. **Bảo đảm độ chính xác của 3 tầng Neuro-Symbolic:** Đảm bảo hệ thống phát hiện chính xác 4 dạng lỗi ảo giác trích dẫn (*Hallucination Types 1–4*), không bỏ sót và hạn chế tối đa báo động giả (*False Positives*).
2. **Kiểm chứng tính toàn vẹn của dữ liệu bóc tách:** Kiểm tra khả năng xử lý các trường hợp tài liệu PDF phức tạp (ngắt dòng, format IEEE/APA hỗn hợp, ký tự unicode, watermark, khoảng trắng dị thường).
3. **Đánh giá độ tin cậy của dịch vụ tra cứu:** Đảm bảo khả năng chịu lỗi (*Fault Tolerance*) khi các API học thuật quốc tế (CrossRef, Semantic Scholar, OpenAlex) gặp sự cố rate limit hoặc downtime thông qua bộ đệm SQLite Cache và cơ chế Fallback Cascading.
4. **Định lượng hiệu năng và chuẩn mực học thuật:** Đo lường độ chuẩn xác (Precision, Recall, F1-Score) trên tập Ground Truth Benchmark 30–50 bài báo/tiểu luận thực tế.

---

## 2. Chiến lược & Kiến trúc kiểm thử (Testing Strategy)

### 2.1. Kim tự tháp kiểm thử (Test Pyramid)

```
                     ┌──────────────────────┐
                     │   Model Evaluation   │   Benchmark Dataset (SciCite / GT)
                     │    F1, Precision     │   Precision > 90%, Recall > 88%
                     ├──────────────────────┤
                     │  E2E & UI Testing    │   Playwright / UAT Cypress / Manual
                     │ Flow Upload -> Report│   Front-to-Back Integration
                     ├──────────────────────┤
                     │  Integration Tests   │   ClosedLoopPipeline, API Endpoints
                     │  FastAPI + Services  │   Cross-module data flow
                     ├──────────────────────┤
                     │      Unit Tests      │   Pytest (137+ tests tự động)
                     │ Parsers, Rules, Math │   Mocking External Services
                     └──────────────────────┘
```

### 2.2. Tiếp cận kiểm thử theo 3 tầng Neuro-Symbolic

| Tầng hệ thống | Đối tượng kiểm thử chính | Phương pháp kiểm thử | Tiêu chí đạt (Pass Criteria) |
|---|---|---|---|
| **Tầng 1: Symbolic Parser** | [`PDFExtractor`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/pdf_extractor.py), [`ReferenceListParser`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/ref_list_parser.py), [`InTextParser`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/intext_parser.py), [`CitationMapper`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/citation_mapper.py) | Unit Test, Regex Boundary Test, Stress Test file PDF gãy dòng | Trích xuất đúng 100% DOI chuẩn, phân tách danh mục chuẩn xác >= 95% |
| **Tầng 2: Existence Validator** | [`VerificationService`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py), [`FuzzyMatcher`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/fuzzy_matcher.py), [`CacheManager`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/cache_manager.py) | Mock HTTP Client, Cache TTL Test, Cascading Fallback Test | Phân biệt chính xác Type 1 (Fabricated) và Type 2 (Metadata mismatch) |
| **Tầng 3: Neuro Checker** | [`TextEmbedder`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/embedder.py), [`SimilarityChecker`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/similarity.py), [`NLIChecker`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/nli_checker.py) | Mock Embeddings & Real Model Integration (`all-MiniLM-L6-v2`) | Tính Cosine Similarity chuẩn xác, phân nhóm Claim vs Abstract |
| **Tầng Quyết định (Decision)** | [`NeuroSymbolicRuleEngine`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/rules.py), [`ScoreCalculator`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/score_calculator.py), [`ExplanationGenerator`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/explainability.py) | Boundary Value Analysis, Deterministic Matrix Verification | 100% Rules kích hoạt đúng ưu tiên; điểm số 0-100 không bị lệch âm |
| **Toàn bộ Pipeline** | [`DocumentPipelineService`](file:///c:/Project/DACNTT/veri-cite/backend/app/services/pipeline_service.py) | End-to-End Blackbox & Integration Test | Sinh báo cáo chuẩn [`CitationVerificationReport`](file:///c:/Project/DACNTT/veri-cite/backend/app/schemas/report.py) |

### 2.3. Các cấp độ kiểm thử áp dụng

1. **Unit Testing (Kiểm thử đơn vị):** Kiểm tra tính đúng đắn của từng hàm, regex pattern, thuật toán tính điểm và parser độc lập. Toàn bộ phụ thuộc mạng (Network I/O) đều được cô lập bằng `unittest.mock`.
2. **Integration Testing (Kiểm thử tích hợp):** Kiểm tra sự kết hợp giữa Parser -> Validator -> Neuro -> Decision Engine. Kiểm tra luồng dữ liệu truyền qua Pydantic Schemas.
3. **System & API Testing (Kiểm thử hệ thống & API):** Kiểm thử các RESTful API endpoints của FastAPI qua `TestClient`, mô phỏng hành vi tải file PDF và nhận kết quả phân tích JSON.
4. **UI / Functional Testing (Kiểm thử giao diện):** Đánh giá tính năng tải file kéo thả, các trạng thái phân tích, bộ lọc bảng trích dẫn và drawer giải thích XAI trên nền tảng Frontend React/Vite.
5. **Benchmark & Evaluation (Kiểm thử mô hình AI & Benchmark):** Đánh giá trên tập `ground_truth_dataset.json` chứa 30–50 bài test thực tế để đo các chỉ số AI (Precision, Recall, F1-Score).

---

## 3. Môi trường, Thư viện & Công cụ kiểm thử

### 3.1. Cấu hình phần cứng & phần mềm kiểm thử

- **Hệ điều hành:** Windows 11 / Ubuntu 22.04 LTS / macOS Ventura
- **Python Runtime:** Python 3.11+ (hoặc 3.12/3.13)
- **Node.js Runtime:** Node 18.x / 20.x LTS (cho Frontend)
- **Test Framework:** `pytest >= 7.4.0`, `pytest-asyncio`, `pytest-cov`
- **Mocking Library:** `unittest.mock` (MagicMock, patch)
- **Database Fixtures:** SQLite in-memory (`:memory:`) hoặc file DB tạm qua `tmp_path`

### 3.2. Cấu trúc thư mục mã nguồn kiểm thử

```text
veri-cite/
├── backend/
│   └── tests/                                 # Thư mục mã nguồn Unit & Integration Tests
│       ├── test_parser.py                     # [12 tests] Bóc tách PDF & References IEEE/APA
│       ├── test_intext_mapper.py              # [32 tests] Bóc tách In-Text citations & Mapping
│       ├── test_validator.py                  # [38 tests] Cache, FuzzyMatcher, API Clients
│       ├── test_neuro.py                      # [22 tests] Embeddings, Cosine Similarity, NLI
│       ├── test_decision_engine.py            # [28 tests] Rule Engine, XAI & Score Calculator
│       └── test_pipeline.py                   # [5 tests] Closed-Loop E2E Integration Pipeline
├── benchmarks/
│   ├── ground_truth_dataset.json              # Dữ liệu mẫu kiểm thử đối sánh Ground Truth
│   ├── scicite_cs_samples.json                # Tập dữ liệu trích dẫn khoa học SciCite
│   ├── raw_pdfs/                              # Các bài báo PDF mẫu kiểm thử trích xuất thật
│   └── scripts/
│       ├── make_ground_truth.py               # Script sinh ground truth từ LLM
│       └── download_papers.py                 # Tải PDF tự động từ arXiv API
└── docs/
    └── test_documentation.md                  # Tài liệu đặc tả này
```

---

## 4. Ma trận truy xuất nguồn gốc yêu cầu (RTM - Requirements Traceability Matrix)

Ánh xạ giữa các mục tiêu nghiên cứu trong Đề cương Đồ án ([`docs/docs.md`](file:///c:/Project/DACNTT/veri-cite/docs/docs.md)) với các Test Suite tương ứng:

| Mã YC | Mục tiêu nghiên cứu (Objectives) | Thành phần phụ trách | Mã Test Suite liên quan | Mức độ bao phủ |
|---|---|---|---|:---:|
| **O1** | Xây dựng bộ **Symbolic Logic Checker**: bóc tách citation IEEE, APA 7... từ PDF bằng Regex | [`PDFExtractor`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/pdf_extractor.py), [`ReferenceListParser`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/ref_list_parser.py), [`InTextParser`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/intext_parser.py) | `TS-01`, `TS-02` | 100% |
| **O2** | Xây dựng **Neuro Layer**: dùng Sentence-BERT & Cosine Similarity so khớp claim với abstract nguồn thật | [`TextEmbedder`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/embedder.py), [`SimilarityChecker`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/similarity.py), [`NLIChecker`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/nli_checker.py) | `TS-04` | 95% |
| **O3** | Xây dựng **Link/Existence Validator**: tra cứu CrossRef, Semantic Scholar, OpenAlex, phát hiện Type 1 & Type 2 | [`VerificationService`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py), [`FuzzyMatcher`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/fuzzy_matcher.py), Clients | `TS-03` | 100% |
| **O4** | Hợp nhất 3 tầng thành kiến trúc **Neuro-Symbolic**, xếp loại Xanh / Vàng / Cam / Đỏ / Xám | [`NeuroSymbolicRuleEngine`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/rules.py), [`ScoreCalculator`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/score_calculator.py) | `TS-05`, `TS-06` | 100% |
| **O5** | Xây dựng Web App demo cho giảng viên tải PDF, xem báo cáo trực quan, highlight trích dẫn | Frontend React + FastAPI Endpoints | `TS-07`, `TS-08` | 100% |
| **O6** | Đánh giá độ chính xác (Precision, Recall, F1) trên tập dữ liệu tiểu luận trộn citation thật/giả | [`ground_truth_dataset.json`](file:///c:/Project/DACNTT/veri-cite/benchmarks/ground_truth_dataset.json) | `TS-09` | 100% |

---

## 5. Đặc tả chi tiết bộ Test Cases (Detailed Test Cases Specification)

Mỗi testcase được định dạng theo cấu trúc chuẩn:
- **Test ID**: Định danh duy nhất (VD: `TC-PAR-01`)
- **Tên Test Case**: Mô tả ngắn gọn tính năng
- **Mục tiêu**: Điều kiện cần xác minh
- **Tiền điều kiện (Preconditions)**: Trạng thái ban đầu của hệ thống
- **Dữ liệu đầu vào (Input)**: Chuỗi ký tự, tài liệu hoặc fixture
- **Các bước thực hiện (Steps)**: Trình tự gọi hàm / kích hoạt kiểm thử
- **Kết quả mong đợi (Expected Results)**: Giá trị trả về, assertions, exceptions
- **Mức độ ưu tiên (Priority)**: P1 (Critical), P2 (High), P3 (Medium)
- **Mã nguồn thực thi**: File test tương ứng

---

### 5.1. Bộ Test Suite 1: Symbolic Parser & Extractor (Tầng 1)
**File kiểm thử:** [`backend/tests/test_parser.py`](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_parser.py)

#### TC-PAR-01: Phân tích trích dẫn danh mục chuẩn IEEE cơ bản
- **Mục tiêu:** Bóc tách chính xác các trường `ref_id`, `style`, `title`, `authors`, `year`, `volume`, `pages`, `doi` từ chuỗi IEEE.
- **Tiền điều kiện:** Khởi tạo instance [`ReferenceListParser`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/ref_list_parser.py).
- **Dữ liệu đầu vào:**
  ```text
  [1] A. Vaswani, N. Shazeer, N. Parmar, and J. Uszkoreit, "Attention is all you need," in Proc. NeurIPS, vol. 30, pp. 5998-6008, 2017, doi: 10.48550/arXiv.1706.03762.
  ```
- **Các bước thực hiện:**
  1. Gọi `parser.parse_single_entry(raw, fallback_id="1", style=CitationStyle.IEEE)`.
  2. Kiểm tra các thuộc tính của đối tượng [`ReferenceEntry`](file:///c:/Project/DACNTT/veri-cite/backend/app/schemas/citation.py).
- **Kết quả mong đợi:**
  - `entry.ref_id == "1"`
  - `entry.style == CitationStyle.IEEE`
  - `entry.year == 2017`
  - `entry.title == "Attention is all you need"`
  - `len(entry.authors) >= 3`
  - `entry.doi == "10.48550/arXiv.1706.03762"`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_parser.py::TestReferenceListParser::test_parse_ieee_standard`

#### TC-PAR-02: Xử lý ngoặc kép Unicode dạng cong trong IEEE
- **Mục tiêu:** Đảm bảo parser nhận diện được dấu ngoặc kép cong Unicode (“ ”) phổ biến trong tài liệu word xuất sang PDF.
- **Dữ liệu đầu vào:**
  ```text
  [2] K. He, X. Zhang, S. Ren, and J. Sun, “Deep Residual Learning for Image Recognition,” in IEEE CVPR, pp. 770-778, 2016. https://doi.org/10.1109/CVPR.2016.90
  ```
- **Kết quả mong đợi:**
  - `entry.title == "Deep Residual Learning for Image Recognition"`
  - `entry.doi == "10.1109/CVPR.2016.90"`
- **Ưu tiên:** P2
- **Mã nguồn:** `test_parser.py::TestReferenceListParser::test_parse_ieee_unicode_quotes`

#### TC-PAR-03: Xử lý trích dẫn APA 7 chuẩn và tên tác giả đầy đủ
- **Mục tiêu:** Bóc tách trích dẫn định dạng Tác giả (Năm). Tiêu đề. Tạp chí. DOI theo APA 7.
- **Dữ liệu đầu vào:**
  ```text
  Vaswani, A., Shazeer, N., Parmar, N., & Uszkoreit, J. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998-6008. https://doi.org/10.48550/arXiv.1706.03762
  ```
- **Kết quả mong đợi:**
  - `entry.style == CitationStyle.APA`
  - `entry.year == 2017`
  - `entry.title == "Attention is all you need"`
  - `entry.doi == "10.48550/arXiv.1706.03762"`
  - `entry.ref_id` chứa "Vaswani"
- **Ưu tiên:** P1
- **Mã nguồn:** `test_parser.py::TestReferenceListParser::test_parse_apa_standard`

#### TC-PAR-04: Xử lý văn bản PDF bị ngắt dòng bất thường (Line Wrapping)
- **Mục tiêu:** Kiểm tra khả năng hàn gắn chuỗi văn bản bị xuống dòng đột ngột do định dạng 2 cột trong PDF.
- **Dữ liệu đầu vào:**
  ```text
  [1] A. Vaswani, N. Shazeer,
  N. Parmar, and J. Uszkoreit,
  "Attention is all you need,"
  in Proc. NeurIPS, 2017.
  ```
- **Kết quả mong đợi:** `entry.title == "Attention is all you need"`, không chứa dấu xuống dòng thừa giữa các từ.
- **Ưu tiên:** P1
- **Mã nguồn:** `test_parser.py::TestReferenceListParser::test_line_wrapping_handling`

#### TC-PAR-05: Tách phân đoạn References khỏi thân bài tiểu luận (PDF Splitting)
- **Mục tiêu:** [`PDFExtractor`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/parser/pdf_extractor.py) tự động xác định tiêu đề mục References / Bibliography và tách phần thân bài và danh mục tham khảo riêng biệt.
- **Dữ liệu đầu vào:** Văn bản có chứa mục `"References\n[1] A. Vaswani..."`.
- **Kết quả mong đợi:**
  - `has_refs is True`
  - `body` chứa toàn bộ nội dung mở đầu, không lẫn mục `[1]`
  - `refs` chứa toàn bộ danh mục tham khảo
- **Ưu tiên:** P1
- **Mã nguồn:** `test_parser.py::TestPDFExtractor::test_split_references_section`

#### TC-PAR-06: Chuẩn hóa định danh DOI và arXiv URL
- **Mục tiêu:** Chuẩn hóa các dạng DOI hỗn hợp (`https://doi.org/...`, `doi: 10.xxx`, `arXiv:xxxx.xxxxx`) về chuẩn canonical DOI.
- **Dữ liệu đầu vào:** `"Paper available at arXiv:1706.03762v2 [cs.CL]"`
- **Kết quả mong đợi:**
  - `doi == "10.48550/arXiv.1706.03762v2"`
  - `url == "https://arxiv.org/abs/1706.03762v2"`
- **Ưu tiên:** P2
- **Mã nguồn:** `test_parser.py::TestPDFExtractor::test_doi_normalization`

---

### 5.2. Bộ Test Suite 2: In-Text Citation Parser & Citation Mapper (Tầng 1)
**File kiểm thử:** [`backend/tests/test_intext_mapper.py`](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_intext_mapper.py)

#### TC-MAP-01: Bóc tách trích dẫn số đơn lẻ và dải số IEEE trong thân bài
- **Mục tiêu:** Nhận diện và trích xuất đúng các chỉ mục trong ngoặc vuông: `[1]`, `[1, 2]`, `[1-3]`, `[1, 3-5, 7]`.
- **Dữ liệu đầu vào:**
  ```text
  Recent deep learning architectures [1-3] have transformed natural language processing. Specifically, BERT [4, 5] showed state of the art results.
  ```
- **Kết quả mong đợi:**
  - Trích xuất đủ 5 citations: `[1]`, `[2]`, `[3]`, `[4]`, `[5]`
  - Mỗi citation liên kết đúng câu chứa khẳng định (`claim_sentence`)
- **Ưu tiên:** P1
- **Mã nguồn:** `test_intext_mapper.py::TestInTextParserIEEE`

#### TC-MAP-02: Bóc tách trích dẫn tác giả - năm chuẩn APA (Parenthetical & Narrative)
- **Mục tiêu:** Nhận diện cả hai phong cách APA: dạng trong ngoặc `(Vaswani et al., 2017)` và dạng tự sự `Vaswani et al. (2017) demonstrated that...`.
- **Dữ liệu đầu vào:**
  ```text
  According to Vaswani et al. (2017), self-attention is sufficient. Similar findings were reported in (Devlin & Chang, 2019).
  ```
- **Kết quả mong đợi:**
  - Nhận diện đúng 2 InTextCitation
  - Citation 1: `author="Vaswani"`, `year=2017`, `is_narrative=True`
  - Citation 2: `author="Devlin"`, `year=2019`, `is_narrative=False`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_intext_mapper.py::TestInTextParserAPA`

#### TC-MAP-03: Ánh xạ 2 phía (Bipartite Mapping) giữa In-Text và Reference List
- **Mục tiêu:** Khớp nối từng `InTextCitation` với đúng `ReferenceEntry` tương ứng trong danh mục tài liệu tham khảo.
- **Dữ liệu đầu vào:** In-text marker `[1]` và Reference List có mục `[1] A. Vaswani...`.
- **Kết quả mong đợi:**
  - `mapping_result.matched_pairs` chứa cặp `(cit_1, ref_1)`
  - `confidence == 1.0`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_intext_mapper.py::TestCitationMapperIEEE::test_exact_mapping`

#### TC-MAP-04: Phát hiện trích dẫn ma (Ghost Citation - Lỗi Type 4 Forward)
- **Mục tiêu:** Phát hiện trường hợp người viết trích dẫn `[99]` trong thân bài nhưng danh mục tài liệu tham khảo chỉ có từ `[1]` đến `[5]`.
- **Dữ liệu đầu vào:** Thân bài có `"Advanced caching is useful [99]."`, danh mục không có số 99.
- **Kết quả mong đợi:**
  - Hệ sinh cảnh báo `GhostCitationWarning`
  - `is_ghost == True`
  - Gắn nhãn lỗi `ErrorType.TYPE_4_GHOST`
- **Ưu tiên:** P1 (Trọng yếu trong phát hiện gian lận học thuật)
- **Mã nguồn:** `test_intext_mapper.py::TestGhostCitationDetection::test_forward_ghost_citation`

#### TC-MAP-05: Phát hiện tài liệu tham khảo mồ côi (Orphan Reference - Lỗi Type 4 Backward)
- **Mục tiêu:** Phát hiện trường hợp sinh viên liệt kê tài liệu trong References để "làm đẹp" danh mục nhưng không bao giờ trích dẫn trong nội dung bài.
- **Dữ liệu đầu vào:** References có mục `[4] BERT Paper`, nhưng thân bài chỉ xuất hiện `[1]`, `[2]`, `[3]`.
- **Kết quả mong đợi:**
  - `mapping_result.orphan_references` chứa `ref_id == "4"`
  - `is_orphan == True`
- **Ưu tiên:** P2
- **Mã nguồn:** `test_intext_mapper.py::TestGhostCitationDetection::test_backward_orphan_reference`

---

### 5.3. Bộ Test Suite 3: Link & Existence Validator (Tầng 2)
**File kiểm thử:** [`backend/tests/test_validator.py`](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_validator.py)

#### TC-VAL-01: Hoạt động của bộ đệm SQLite Cache (Store, Hit, Miss, TTL)
- **Mục tiêu:** Kiểm tra cơ chế caching kết quả truy vấn học thuật để tiết kiệm quota API và tăng tốc độ phân tích.
- **Tiền điều kiện:** Khởi tạo [`CacheManager`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/cache_manager.py) với DB tạm.
- **Các bước thực hiện:**
  1. Tra cứu cache một DOI mới -> Kiểm tra kết quả là `None` (Cache Miss).
  2. Lưu kết quả record vào cache với TTL = 1 ngày.
  3. Tra cứu lại DOI đó -> Kiểm tra trả về đúng record (Cache Hit).
  4. Giả lập hết hạn TTL -> Kiểm tra cache tự động bỏ qua record cũ.
- **Kết quả mong đợi:** Cache Hit/Miss hoạt động đúng thiết kế, bảo toàn dữ liệu JSON.
- **Ưu tiên:** P2
- **Mã nguồn:** `test_validator.py::TestCacheManager`

#### TC-VAL-02: So khớp mờ metadata bằng thuật toán Jaro-Winkler (FuzzyMatcher)
- **Mục tiêu:** Xác định độ khớp giữa tiêu đề trong bài viết sinh viên với tiêu đề chính thức trên CSDL khi có sai khác nhỏ về dấu câu hoặc viết tắt.
- **Dữ liệu đầu vào:**
  - Tiêu đề A: `"Attention is all you need."`
  - Tiêu đề B: `"Attention Is All You Need"`
- **Kết quả mong đợi:**
  - `similarity_score >= 0.98`
  - Đánh giá mức độ khớp `MatchLevel.FULL_MATCH`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_validator.py::TestFuzzyMatcher::test_title_similarity_exact_and_minor_typo`

#### TC-VAL-03: So khớp họ tác giả và dung sai năm xuất bản (Year Tolerance)
- **Mục tiêu:** Chấp nhận độ lệch năm xuất bản ±1 năm (do khác biệt giữa bản Preprint arXiv và bản in kỷ yếu chính thức).
- **Dữ liệu đầu vào:** Năm trong bài: 2017, Năm trong CSDL: 2018 (dung sai 1 năm).
- **Kết quả mong đợi:**
  - `is_year_match == True`
  - Nếu năm lệch >= 2 năm -> `is_year_match == False`, đánh dấu nghi ngờ Type 2.
- **Ưu tiên:** P2
- **Mã nguồn:** `test_validator.py::TestFuzzyMatcher::test_year_tolerance`

#### TC-VAL-04: Tra cứu CrossRef API theo DOI và xử lý mã lỗi HTTP
- **Mục tiêu:** Đảm bảo [`CrossRefClient`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/crossref_client.py) xử lý chuẩn xác phản hồi HTTP 200, 404 (Không tìm thấy DOI) và 429 (Rate Limit).
- **Phương pháp:** Sử dụng `unittest.mock.patch` mô phỏng response từ máy chủ CrossRef.
- **Kết quả mong đợi:**
  - Response 200: Parse thành [`ExternalPaperRecord`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/base.py) đầy đủ title, authors, year.
  - Response 404: Trả về `None`, không gây crash hệ thống.
  - Response 429: Cơ chế retry backoff được kích hoạt.
- **Ưu tiên:** P1
- **Mã nguồn:** `test_validator.py::TestCrossRefClient`

#### TC-VAL-05: Cơ chế Fallback Cascading của VerificationService
- **Mục tiêu:** Khi tra cứu CrossRef không thấy hoặc lỗi, hệ thống phải tự động fallback sang Semantic Scholar, sau đó đến OpenAlex.
- **Dữ liệu đầu vào:** Một bài báo không có DOI, chỉ có Tiêu đề + Tác giả.
- **Các bước thực hiện:**
  1. Mock CrossRef trả về `None`.
  2. Mock Semantic Scholar trả về bài báo thành công kèm Abstract.
- **Kết quả mong đợi:**
  - `result.status == VerificationStatus.VERIFIED`
  - `result.matched_record.source == APISource.SEMANTIC_SCHOLAR`
  - `result.abstract_text` có giá trị phục vụ Tầng 3
- **Ưu tiên:** P1
- **Mã nguồn:** `test_validator.py::TestVerificationService::test_cascading_crossref_to_s2`

#### TC-VAL-06: Phân loại lỗi Type 1 (Fabricated) vs Type 2 (Metadata Mismatch)
- **Mục tiêu:**
  - Nếu cả 3 CSDL đều không tìm thấy bài báo -> Phân loại `TYPE_1_FABRICATED`.
  - Nếu tìm thấy bài báo theo DOI nhưng tác giả/năm bị sai lệch nghiêm trọng -> Phân loại `TYPE_2_METADATA`.
- **Kết quả mong đợi:** Trạng thái gán chính xác `HALLUCINATED` cho Type 1 và `METADATA_MISMATCH` cho Type 2.
- **Ưu tiên:** P1
- **Mã nguồn:** `test_validator.py::TestVerificationService::test_type1_vs_type2_classification`

---

### 5.4. Bộ Test Suite 4: Neuro Similarity & NLI Checker (Tầng 3)
**File kiểm thử:** [`backend/tests/test_neuro.py`](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_neuro.py)

#### TC-NEU-01: Khởi tạo TextEmbedder và chuẩn hóa vector (Unit Vector Normalization)
- **Mục tiêu:** Đảm bảo các vector sinh ra từ mô hình Sentence-BERT có chiều kích thước 384 (`all-MiniLM-L6-v2`) và chuẩn L2 norm xấp xỉ 1.0.
- **Dữ liệu đầu vào:** Chuỗi văn bản khẳng định trích dẫn.
- **Kết quả mong đợi:** `vec.shape == (384,)`, `np.linalg.norm(vec) ≈ 1.0`.
- **Ưu tiên:** P2
- **Mã nguồn:** `test_neuro.py::TestTextEmbedder::test_encode_single_text`

#### TC-NEU-02: Tính toán Cosine Similarity giữa Claim và Abstract
- **Mục tiêu:** Tính toán độ tương đồng giữa câu trích dẫn trong bài viết và đoạn tóm tắt nghiên cứu của bài báo nguồn.
- **Dữ liệu đầu vào:**
  - Claim: *"The Transformer model relies entirely on self-attention mechanisms without recurrence."*
  - Abstract: *"We propose the Transformer, based solely on attention mechanisms, dispensing with recurrence entirely."*
- **Kết quả mong đợi:**
  - `similarity_score >= 0.70`
  - `verdict == VerificationStatus.VERIFIED`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_neuro.py::TestSimilarityChecker::test_high_similarity_verified`

#### TC-NEU-03: Phát hiện trích dẫn sai ngữ cảnh (Lỗi Type 3 Context Mismatch)
- **Mục tiêu:** Phát hiện trường hợp sinh viên trích dẫn nguồn có thật nhưng nội dung khẳng định hoàn toàn không liên quan đến bài báo.
- **Dữ liệu đầu vào:**
  - Claim: *"The global economy will grow by 5% next year [1]."*
  - Abstract: *"We present ResNet, a deep residual learning framework for image recognition..."*
- **Kết quả mong đợi:**
  - `similarity_score < 0.45` (Dưới ngưỡng `SIMILARITY_THRESHOLD`)
  - `verdict == VerificationStatus.SUSPICIOUS`
  - `error_type == ErrorType.TYPE_3_CONTEXT`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_neuro.py::TestSimilarityChecker::test_low_similarity_suspicious`

#### TC-NEU-04: Xử lý Chunking & Max Pooling cho Abstract dài
- **Mục tiêu:** Phân đoạn Abstract dài thành các cửa sổ trượt (sliding window 100 từ, bước nhảy 50 từ) để tránh pha loãng ngữ nghĩa cục bộ khi so khớp câu claim ngắn.
- **Dữ liệu đầu vào:** Abstract dài hơn 300 từ với ý liên quan nằm ở đoạn giữa.
- **Kết quả mong đợi:** Điểm tương đồng theo khối (`chunked_score`) phản ánh chính xác đoạn tương đồng cao nhất (`max_pooling`).
- **Ưu tiên:** P2
- **Mã nguồn:** `test_neuro.py::TestChunkedSimilarity`

#### TC-NEU-05: Kiểm thử phân loại suy luận tự nhiên NLI (Entailment / Contradiction)
- **Mục tiêu:** Đánh giá nhãn suy luận logic giữa Claim và nguồn thực tế (Hỗ trợ, Trung lập hoặc Mâu thuẫn).
- **Dữ liệu đầu vào:**
  - Premise: *"Mô hình cải thiện độ chính xác 15%."*
  - Hypothesis: *"Mô hình làm giảm độ chính xác."* (Mâu thuẫn)
- **Kết quả mong đợi:** `nli_label == "contradiction"`.
- **Ưu tiên:** P3
- **Mã nguồn:** `test_neuro.py::TestNLIChecker`

---

### 5.5. Bộ Test Suite 5: Decision Engine, Rules Matrix & Score Calculator
**File kiểm thử:** [`backend/tests/test_decision_engine.py`](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_decision_engine.py)

#### TC-DEC-01: Kích hoạt quy tắc RULE_01_FABRICATED (Đỏ - Type 1)
- **Mục tiêu:** Khi Tầng 2 xác nhận nguồn không tồn tại trên bất kỳ CSDL nào, Decision Engine phải ưu tiên gán nhãn Đỏ ngay lập tức.
- **Đầu vào:** `VerificationResult(status=HALLUCINATED, error_type=TYPE_1_FABRICATED)`.
- **Kết quả mong đợi:**
  - `decision.verdict == VerificationStatus.HALLUCINATED`
  - `decision.error_type == ErrorType.TYPE_1_FABRICATED`
  - `decision.rule_id == "RULE_01_FABRICATED"`
- **Ưu tiên:** P1
- **Mã nguồn:** `test_decision_engine.py::TestNeuroSymbolicRules::test_rule_fabricated_type1`

#### TC-DEC-02: Kích hoạt quy tắc RULE_02_GHOST_FORWARD (Đỏ - Type 4)
- **Mục tiêu:** Citation có trong thân bài nhưng thiếu hẳn trong mục References -> Đỏ.
- **Đầu vào:** `DecisionInput(is_ghost=True)`.
- **Kết quả mong đợi:** `decision.verdict == VerificationStatus.HALLUCINATED`, `rule_id == "RULE_02_GHOST_FORWARD"`.
- **Ưu tiên:** P1
- **Mã nguồn:** `test_decision_engine.py::TestNeuroSymbolicRules::test_rule_ghost_forward_type4`

#### TC-DEC-03: Kích hoạt quy tắc RULE_04_METADATA_MISMATCH (Cam - Type 2)
- **Mục tiêu:** Nguồn có thật nhưng sai thông tin tác giả hoặc năm -> Cam.
- **Đầu vào:** `match_level == MatchLevel.PARTIAL_MATCH`.
- **Kết quả mong đợi:** `decision.verdict == VerificationStatus.METADATA_MISMATCH`, `rule_id == "RULE_04_METADATA_MISMATCH"`.
- **Ưu tiên:** P1
- **Mã nguồn:** `test_decision_engine.py::TestNeuroSymbolicRules::test_rule_metadata_mismatch`

#### TC-DEC-04: Kích hoạt quy tắc RULE_05_CONTEXT_MISMATCH (Vàng - Type 3)
- **Mục tiêu:** Nguồn có thật, metadata khớp đầy đủ nhưng similarity Tầng 3 thấp -> Vàng.
- **Đầu vào:** `similarity_score == 0.25` (< 0.45).
- **Kết quả mong đợi:** `decision.verdict == VerificationStatus.SUSPICIOUS`, `rule_id == "RULE_05_CONTEXT_MISMATCH"`.
- **Ưu tiên:** P1
- **Mã nguồn:** `test_decision_engine.py::TestNeuroSymbolicRules::test_rule_context_mismatch`

#### TC-DEC-05: Tính toán điểm liêm chính học thuật (Academic Integrity Score)
- **Mục tiêu:** Kiểm tra công thức trừ điểm chuẩn xác theo thang 100 điểm:
  - Khởi đầu: 100.0 điểm
  - Lỗi Type 1 (Fabricated): Trừ 25.0 điểm/nguồn (Tối đa trừ 70.0)
  - Lỗi Type 4 (Ghost forward): Trừ 20.0 điểm/lỗi (Tối đa trừ 50.0)
  - Lỗi Type 3 (Context mismatch): Trừ 10.0 điểm/lỗi (Tối đa trừ 35.0)
  - Lỗi Type 2 (Metadata mismatch): Trừ 5.0 điểm/lỗi (Tối đa trừ 25.0)
  - Lỗi Type 4 (Orphan backward): Trừ 3.0 điểm/nguồn (Tối đa trừ 15.0)
- **Dữ liệu đầu vào:** 10 tài liệu gồm 7 Verified, 1 Fabricated (-25), 1 Context mismatch (-10), 1 Orphan (-3).
- **Kết quả mong đợi:**
  - `final_score == 100.0 - (25.0 + 10.0 + 3.0) = 62.0`
  - `grade_tier == "NEEDS_REVIEW"` (Khoảng 50 - 79 điểm)
- **Ưu tiên:** P1
- **Mã nguồn:** `test_decision_engine.py::TestScoreCalculator::test_score_calculation_with_penalties`

#### TC-DEC-06: Sinh văn bản giải thích Explainable AI (XAI)
- **Mục tiêu:** Bộ sinh giải thích [`ExplanationGenerator`](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/explainability.py) tạo ra đoạn thuyết minh tiếng Việt dễ hiểu, nêu rõ lý do phạt điểm và dẫn chứng đối soát cụ thể.
- **Kết quả mong đợi:** Đoạn giải thích chứa đủ: Trạng thái, CSDL đã kiểm tra, Điểm tương đồng và Khuyến nghị xử lý cho giảng viên.
- **Ưu tiên:** P2
- **Mã nguồn:** `test_decision_engine.py::TestExplainability`

---

### 5.6. Bộ Test Suite 6: Closed-Loop Integration Pipeline
**File kiểm thử:** [`backend/tests/test_pipeline.py`](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_pipeline.py)

#### TC-PIP-01: Luồng xử lý khép kín bài tiểu luận chứa nhiều loại trích dẫn
- **Mục tiêu:** Đảm bảo dịch vụ [`DocumentPipelineService`](file:///c:/Project/DACNTT/veri-cite/backend/app/services/pipeline_service.py) tích hợp xuyên suốt từ chuỗi text PDF đến báo cáo tổng thể cuối cùng.
- **Kịch bản kiểm thử:**
  Một bài viết tổng hợp gồm 4 trích dẫn đa dạng:
  - Nguồn 1: Hợp lệ (Verified, Cosine Similarity 0.85).
  - Nguồn 2: Nguồn thật nhưng sai ngữ cảnh (Suspicious, Cosine Similarity 0.20).
  - Nguồn 3: Nguồn bịa đặt hoàn toàn (Hallucinated Type 1).
  - Nguồn 4: Nguồn hợp lệ nhưng mồ côi (Orphan reference không được trích dẫn trong bài).
- **Các bước thực hiện:**
  1. Khởi tạo pipeline với mock services của Tầng 2 và Tầng 3.
  2. Truyền tài liệu đầu vào và thực thi `pipeline.process_document(doc)`.
  3. Kiểm tra danh sách `reports` và `integrity_score`.
- **Kết quả mong đợi:**
  - `len(result.reports) == 4`
  - Báo cáo 1: `VERIFIED`
  - Báo cáo 2: `SUSPICIOUS` (Type 3)
  - Báo cáo 3: `HALLUCINATED` (Type 1)
  - Báo cáo 4: `VERIFIED` kèm cờ `is_orphan == True`
  - `integrity_score.final_score` phản ánh đúng tổng điểm trừ
- **Ưu tiên:** P1
- **Mã nguồn:** `test_pipeline.py::TestClosedLoopPipeline::test_closed_loop_pipeline_execution`

---

### 5.7. Bộ Test Suite 7: Backend API Endpoints (FastAPI)
**Thư mục mã nguồn:** [`backend/app/api/v1/endpoints/`](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/)

#### TC-API-01: Tải lên file PDF tiểu luận hợp lệ
- **Endpoint:** `POST /api/v1/upload`
- **Mục tiêu:** Kiểm tra tiếp nhận file PDF, lưu vào storage tạm và trả về `document_id`.
- **Đầu vào:** File `sample_essay.pdf` (dung lượng < 25MB, định dạng PDF chuẩn).
- **Kết quả mong đợi:**
  - HTTP Status: `200 OK`
  - Body chứa: `{"success": true, "data": {"document_id": "doc_xxx", "filename": "sample_essay.pdf"}}`
- **Ưu tiên:** P1

#### TC-API-02: Từ chối file tải lên sai định dạng hoặc vượt quá kích thước
- **Endpoint:** `POST /api/v1/upload`
- **Đầu vào:** File `script.exe` hoặc file PDF dung lượng 50MB (> max limit 25MB).
- **Kết quả mong đợi:**
  - HTTP Status: `400 Bad Request` hoặc `413 Payload Too Large`
  - Thông báo lỗi rõ ràng trong payload JSON.
- **Ưu tiên:** P2

#### TC-API-03: Kích hoạt tiến trình phân tích bất đồng bộ
- **Endpoint:** `POST /api/v1/analyze/{doc_id}`
- **Mục tiêu:** Bắt đầu phân tích tài liệu theo Background Task hoặc Worker.
- **Kết quả mong đợi:**
  - HTTP Status: `202 Accepted` hoặc `200 OK`
  - Status ban đầu: `PROCESSING`
- **Ưu tiên:** P1

#### TC-API-04: Lấy báo cáo kết quả thẩm định trích dẫn
- **Endpoint:** `GET /api/v1/reports/{doc_id}`
- **Mục tiêu:** Trả về toàn bộ dữ liệu phân tích đã hoàn thành.
- **Kết quả mong đợi:**
  - HTTP Status: `200 OK`
  - Payload khớp 100% Pydantic Schema [`AnalysisReportResponse`](file:///c:/Project/DACNTT/veri-cite/backend/app/schemas/report.py).
  - Trả về HTTP 404 nếu `doc_id` không tồn tại.
- **Ưu tiên:** P1

---

### 5.8. Bộ Test Suite 8: Frontend UI & User Acceptance Testing (UAT)
**Thư mục giao diện:** [`frontend/src/`](file:///c:/Project/DACNTT/veri-cite/frontend/src/)

| Test ID | Tên chức năng | Thao tác kiểm thử (Action) | Kết quả mong đợi (Expected UI Result) | Ưu tiên |
|---|---|---|---|:---:|
| **TC-UI-01** | Kéo thả Upload PDF | Kéo thả file PDF vào vùng dropzone | Hiển thị tên file, dung lượng, kích hoạt nút "Bắt đầu phân tích" | P1 |
| **TC-UI-02** | Modal tiến trình phân tích | Nhấn "Bắt đầu phân tích" | [`AnalysisProgressModal`](file:///c:/Project/DACNTT/veri-cite/frontend/src/components) hiển thị step-by-step 3 tầng với icon loading mượt mà | P1 |
| **TC-UI-03** | Vòng tròn điểm liêm chính | Xem trang kết quả phân tích | [`IntegrityRing`](file:///c:/Project/DACNTT/veri-cite/frontend/src/components) vẽ biểu đồ SVG điểm số (0-100) kèm mã màu tương ứng (Xanh/Vàng/Cam/Đỏ) | P1 |
| **TC-UI-04** | Bộ lọc bảng trích dẫn | Click chọn filter "Chỉ xem Ảo giác (Đỏ)" | Bảng [`CitationTable`](file:///c:/Project/DACNTT/veri-cite/frontend/src/components/citations/CitationTable.tsx) chỉ hiển thị các dòng có badge Đỏ | P2 |
| **TC-UI-05** | Drawer đối soát chi tiết | Click vào một hàng trích dẫn | [`CitationDetailDrawer`](file:///c:/Project/DACNTT/veri-cite/frontend/src/components) trượt ra từ bên phải, hiển thị câu claim, abstract nguồn, điểm cosine và giải thích XAI | P1 |
| **TC-UI-06** | Chuyển đổi Theme Sáng/Tối | Bấm toggle theme trên thanh điều hướng | Toàn bộ giao diện chuyển đổi mượt mà giữa Dark và Light mode theo bảng màu kẽm (Zinc palette) | P3 |

---

### 5.9. Bộ Test Suite 9: Benchmark & Quantitative Evaluation (Đánh giá học máy)
**File dữ liệu:** [`benchmarks/ground_truth_dataset.json`](file:///c:/Project/DACNTT/veri-cite/benchmarks/ground_truth_dataset.json)

#### TC-EVAL-01: Đánh giá định lượng trên tập Ground Truth Benchmark
- **Mục tiêu:** Đo lường độ chính xác phân loại của hệ thống so với nhãn chuẩn do con người và chuyên gia gán nhãn.
- **Tập dữ liệu:** Tập `ground_truth_dataset.json` chứa 30–50 bài test đại diện cho 4 loại lỗi:
  - `VERIFIED`: Trích dẫn thật, nội dung tương thích.
  - `TYPE_1_FABRICATED`: Nguồn bịa đặt hoàn toàn (ChatGPT/LLM hallucination).
  - `TYPE_2_METADATA_MISMATCH`: Tiêu đề/DOI có thật nhưng tác giả/năm bị chỉnh sửa.
  - `TYPE_3_CONTEXT_MISMATCH`: Nguồn có thật nhưng claim mâu thuẫn hoặc không liên quan.
  - `TYPE_4_GHOST_CITATION`: Trích dẫn ma trong thân bài.
- **Chỉ số đo lường (Metrics):**
  $$\text{Precision} = \frac{TP}{TP + FP}$$
  $$\text{Recall} = \frac{TP}{TP + FN}$$
  $$\text{F1-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$
- **Ngưỡng chấp thuận (Target Thresholds):**
  - **Phát hiện Type 1 (Fabricated):** Precision $\ge 95\%$, Recall $\ge 92\%$, F1 $\ge 93\%$
  - **Phát hiện Type 3 (Context):** Precision $\ge 85\%$, Recall $\ge 80\%$, F1 $\ge 82\%$
  - **Độ chính xác tổng thể (Overall Accuracy):** $\ge 90\%$
- **Ưu tiên:** P1

---

## 6. Quy trình thực thi kiểm thử & Đo lường độ phủ (Code Coverage)

### 6.1. Lệnh thực thi kiểm thử tự động

Tất cả các lệnh kiểm thử phải được thực thi từ thư mục gốc của dự án (`veri-cite`):

```bash
# 1. Kích hoạt môi trường ảo
# Trên Windows PowerShell:
.venv\Scripts\Activate.ps1

# 2. Chạy toàn bộ Unit & Integration Test Suites (không bao gồm test tải mô hình nặng):
python -m pytest -m "not slow" -v

# 3. Chạy kiểm thử có in log ra console (debug mode):
python -m pytest backend/tests/ -v -s

# 4. Chạy kiểm thử cho riêng từng tầng thành phần:
python -m pytest backend/tests/test_parser.py -v         # Tầng 1: Parser
python -m pytest backend/tests/test_intext_mapper.py -v  # Tầng 1: In-Text Mapping
python -m pytest backend/tests/test_validator.py -v      # Tầng 2: Validator
python -m pytest backend/tests/test_neuro.py -m "not slow" -v  # Tầng 3: Neuro Layer
python -m pytest backend/tests/test_decision_engine.py -v # Tầng Quyết định
python -m pytest backend/tests/test_pipeline.py -v       # Pipeline khép kín
```

### 6.2. Đo lường độ phủ mã nguồn (Code Coverage)

Để xuất báo cáo tỷ lệ bao phủ mã nguồn (Coverage Report):

```bash
# Chạy đo độ phủ và xuất báo cáo terminal + HTML
python -m pytest backend/tests/ --cov=backend/app --cov-report=term-missing --cov-report=html:docs/coverage_report
```

- Báo cáo HTML chi tiết được lưu tại: `docs/coverage_report/index.html`.
- **Mục tiêu độ phủ (Target Code Coverage):**
  - Core Modules (`parser`, `validator`, `decision_engine`): $\ge 85\%$
  - Schemas & DTOs: $\ge 95\%$
  - Toàn bộ backend: $\ge 80\%$

---

## 7. Tiêu chuẩn nghiệm thu & Quản lý lỗi (Defect & Acceptance Criteria)

### 7.1. Phân loại mức độ nghiêm trọng của lỗi (Severity Levels)

| Mức độ | Định nghĩa | Hành động khắc phục |
|---|---|---|
| **S1 - Blocker / Critical** | Hệ thống sập (crash), kết nối CSDL hỏng, báo cáo không xuất được, hoặc báo sai hoàn toàn kết quả Type 1 Fabricated. | Phải sửa ngay lập tức trước khi demo hoặc nghiệm thu. |
| **S2 - Major** | Lỗi bóc tách một số kiểu ngoặc trích dẫn đặc thù, API fallback bị chậm, điểm số trừ sai công thức. | Sửa trong vòng 24–48 giờ. |
| **S3 - Minor** | Lỗi hiển thị giao diện, văn bản giải thích XAI chưa tối ưu từ ngữ, log cảnh báo không cần thiết. | Sửa trước khi đóng gói phiên bản hoàn chỉnh. |
| **S4 - Trivial** | Gợi ý cải tiến UI/UX nhỏ, màu sắc badge lệch nhẹ so với palette. | Xem xét bổ sung khi có thời gian. |

### 7.2. Tiêu chuẩn nghiệm thu (Acceptance Criteria / Definition of Done)

1. **100% Unit Tests & Integration Tests** trong `backend/tests/` phải vượt qua (Status: PASS).
2. Không có bất kỳ lỗi **S1** hoặc **S2** nào còn tồn đọng trong backlog.
3. Độ bao phủ mã nguồn đạt tối thiểu **80%** trên toàn bộ các module xử lý cốt lõi.
4. Thời gian phản hồi trung bình cho một bài tiểu luận 5 trang (khoảng 10–15 trích dẫn) không vượt quá **15 giây** (khi có cache) và **45 giây** (khi truy vấn CSDL học thuật trực tuyến lần đầu).
5. Kết quả đánh giá trên Benchmark đạt các chỉ số mục tiêu: Precision $\ge 90\%$, Recall $\ge 88\%$.
