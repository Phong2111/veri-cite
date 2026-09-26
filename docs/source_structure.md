```
```text
automated-citation-hallucination-checker/
│
├── .github/
│   └── workflows/
│       └── ci.yml                     # Pipeline chạy lint, test tự động khi push/PR
│
├── docs/                              # Tài liệu đồ án, sơ đồ kiến trúc, báo cáo
│   ├── architecture.md
│   ├── api_spec.md
│   ├── test_documentation.md          # Tài liệu kế hoạch & đặc tả kiểm thử chi tiết
│   ├── ui_documentation.md            # Tài liệu thiết kế giao diện Redesign v2.0
│   └── docs.md                        # Đề cương chi tiết đồ án
│
├── benchmarks/                        # Dữ liệu phục vụ đánh giá (Evaluation)
│   ├── ground_truth_dataset.json      # Tập test 30-50 bài (thật + giả gắn nhãn)
│   └── evaluate.py                    # Script tính Precision, Recall, F1, Confusion Matrix
│
├── backend/                           # Toàn bộ mã nguồn Backend (FastAPI)
│   ├── app/
│   │   ├── api/                       # API Routes / Endpoints
│   │   │   ├── v1/
│   │   │   │   ├── endpoints/
│   │   │   │   │   ├── upload.py      # Upload PDF & trigger parsing
│   │   │   │   │   ├── analysis.py    # Trigger chạy kiểm tra & lấy status
│   │   │   │   │   └── reports.py     # Xuất báo cáo (JSON/PDF)
│   │   │   │   └── router.py          # Gom các routes lại
│   │   │   └── deps.py                # Dependency injections (DB session, auth...)
│   │   │
│   │   ├── core/                      # Configs & Base utilities
│   │   │   ├── config.py              # Pydantic Settings (.env, API keys, paths)
│   │   │   ├── logging.py             # Cấu hình log tập trung
│   │   │   └── constants.py           # Định nghĩa enum (VERIFIED, SUSPICIOUS, HALLUCINATED)
│   │   │
│   │   ├── db/                        # Cơ sở dữ liệu (SQLite / SQLAlchemy)
│   │   │   ├── base.py
│   │   │   ├── session.py
│   │   │   └── models/                # Database entities
│   │   │       ├── document.py        # Lưu thông tin file tiểu luận upload
│   │   │       ├── citation.py        # Lưu các citation đã parse
│   │   │       └── api_cache.py       # Cache kết quả API học thuật
│   │   │
│   │   ├── schemas/                   # Pydantic Schemas (Request/Response DTOs)
│   │   │   ├── document.py
│   │   │   ├── citation.py
│   │   │   └── report.py
│   │   │
│   │   ├── modules/                   # === CORE ENGINE: LINH HỒN CỦA ĐỒ ÁN ===
│   │   │
│   │   │   ├── parser/                # [TẦNG 1: SYMBOLIC PARSER]
│   │   │   │   ├── pdf_extractor.py   # Dùng PyMuPDF bóc text + layout
│   │   │   │   ├── intext_parser.py   # Regex bóc trích dẫn trong thân bài
│   │   │   │   ├── ref_list_parser.py # Regex/Heuristic bóc danh mục References
│   │   │   │   └── citation_mapper.py # Ghép in-text citations với full reference entries
│   │   │
│   │   │   ├── validator/             # [TẦNG 2: LINK & EXISTENCE VALIDATOR]
│   │   │   │   ├── base.py            # Abstract Base Class cho Academic Clients
│   │   │   │   ├── crossref_client.py # Tra cứu CrossRef API
│   │   │   │   ├── semantic_scholar.py# Tra cứu Semantic Scholar API
│   │   │   │   ├── openalex_client.py # Tra cứu OpenAlex API
│   │   │   │   ├── fuzzy_matcher.py   # So khớp tiêu đề/tác giả
│   │   │   │   └── verification_service.py # Query cascading + Cache
│   │   │
│   │   │   ├── neuro_checker/         # [TẦNG 3: NEURO SIMILARITY / NLI]
│   │   │   │   ├── embedder.py        # Load Sentence-BERT
│   │   │   │   ├── similarity.py      # Tính Cosine Similarity
│   │   │   │   └── nli_checker.py     # NLI Entailment scoring
│   │   │
│   │   │   └── decision_engine/       # [NEURO-SYMBOLIC RULE AGGREGATOR]
│   │   │       ├── rules.py           # Các tập luật logic quyết định
│   │   │       ├── explainability.py  # Sinh giải thích Human-readable XAI
│   │   │       └── score_calculator.py# Tính Academic Integrity Score
│   │   │
│   │   └── services/                  # Pipeline Orchestrator
│   │       └── pipeline_service.py    # Parser -> Validator -> Neuro -> Decision
│   │
│   ├── tests/                         # Unit & Integration Tests
│   │   ├── test_parser.py
│   │   ├── test_validator.py
│   │   └── test_neuro.py
│   │
│   ├── .env.example
│   ├── Dockerfile
│   ├── pyproject.toml / requirements.txt
│   └── main.py                        # Điểm khởi chạy FastAPI App
│
├── frontend/                          # Giao diện Web (React / Vite + Tailwind CSS)
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── FileUpload.tsx         # Upload kéo thả file PDF
│   │   │   ├── CitationBadge.tsx      # Badge nhãn Xanh / Vàng / Đỏ
│   │   │   ├── ReportViewer.tsx       # Xem báo cáo + giải thích XAI
│   │   │   └── PDFHighlightViewer.tsx # Highlight lỗi trực tiếp trong PDF
│   │   ├── services/                  # Gọi API Backend
│   │   │   └── api.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── .gitignore
├── docker-compose.yml                 # Khởi chạy Backend + Frontend
└── README.md                          # Giới thiệu, kiến trúc & hướng dẫn cài đặt
```

```
```text
```
