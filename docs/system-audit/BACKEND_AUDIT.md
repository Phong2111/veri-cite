# VeriCite Backend Architecture & Codebase Audit

**Stack:** Python 3.13, FastAPI 0.141, Pydantic 2.13, PyMuPDF 1.28, SQLite, Sentence-Transformers 6.1, PyTorch 2.14.  
**Auditor:** Senior Backend Engineer & Systems Architect.  
**Status:** Audit & Defect Documentation Only. No code modifications applied.  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Executive Summary

The backend codebase exhibits solid algorithmic foundations in symbolic parsing, regex-based bibliographic extraction, and neuro-symbolic rule evaluation. The separation of concerns between parsers, existence validators, similarity checkers, and the decision engine is conceptually sound.

However, forensic verification against the active source code highlights four core architectural deficits:
1. **The Database Persistence Mirage:** The repository appears to have a database model layer (`backend/app/db/models/`), but all model files are **0-byte empty files** (`document.py`, `citation.py`, `api_cache.py`). Document and report entities reside solely in volatile process memory (`deps.py:31-34`) [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)].
2. **Synchronous Blocking Design:** The entire analysis pipeline executes synchronously inside a single HTTP request thread. Heavy network latency on provider fallback (up to 218s) blocks the ASGI worker, rendering the API unscalable [[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)].
3. **API Contract Gaps:** Incomplete REST route implementation: frontend calls `GET /documents/{id}` but backend exposes only `GET /documents` and `GET /reports/{id}` [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)].
4. **Fragile Lifespan & ML Model Orchestration:** Machine learning models are instantiated lazily on first inference (~52s cold load) rather than pre-warmed during application startup [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)].

---

## 2. API Routing & Presentation Layer

### Router Layout (`backend/app/api/v1/`):
- `router.py`: Aggregates sub-routers with clean prefixing.
- `endpoints/upload.py`:
  - `POST /documents/upload`: Primary ingestion endpoint. Reads file bytes, executes `process_pdf_bytes`, transforms the report, inserts into in-memory storage, and returns `AnalysisReportResponse`.
  - `GET /reports/{report_id}`: Retrieves cached report from `_report_store`.
  - `GET /health/pipeline`: Diagnoses health of PyMuPDF, SQLite cache, Embedder, and NLI.
- `endpoints/analysis.py`:
  - `GET /documents`: Returns `_document_list`.
  - `GET /history`: Returns `_document_list`.
  - `GET /settings` & `PUT /settings`: Manages analysis parameters in memory.
  - `/auth/login`, `/auth/register`, `/auth/me`: Hardcoded demo mocks.
- `backend/main.py`:
  - `GET /health`: Shallow liveness endpoint returning `{"status": "healthy"}` [[FIND-19](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-19)].

### Deficiencies & Inconsistencies:
1. **Missing `GET /documents/{id}` Route [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]:**
   - In `frontend/src/services/api.ts:90`, the frontend client attempts to fetch single document metadata via `GET /documents/${id}`.
   - The backend does not implement this route. The only single-item retrieval route is `GET /reports/{report_id}` in `upload.py`.
2. **Synchronous Upload Execution [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)]:**
   - `POST /documents/upload` does not return a job ticket or 202 Accepted. It holds the HTTP socket open for 100–220+ seconds while waiting for external APIs.
3. **Input Bounds & Exception Handling [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)]:**
   - In `upload.py:118`: `pdf_bytes = await file.read()` reads the entire file into RAM without a size ceiling check.
   - Validation is limited to checking `file.filename.lower().endswith(".pdf")`.
   - *Exception Handling Verification:* All pipeline execution is wrapped in `try...except Exception as e` in `upload.py:140-156`, logging tracebacks and returning HTTP 500 JSON. It does **not** cause an unhandled process termination.

---

## 3. Dependency Injection & In-Memory Stores (`deps.py`)

In `backend/app/api/deps.py` lines 31–34:
```python
# report_id → AnalysisReportResponse
_report_store: Dict[str, AnalysisReportResponse] = {}

# Ordered list for document listing / history
_document_list: list[DocumentListItem] = []
```
- **Architectural Violation:** Dependency injection is used to return global Python mutable variables rather than managed database sessions or persistent repositories.
- **Concurrency Hazards:** `_report_store` and `_document_list` are not thread-safe or process-safe. If Uvicorn runs with multiple workers (`workers > 1`), each worker process maintains its own isolated dictionary, resulting in split-brain data where reports created on worker A return 404 Not Found on worker B [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)].

---

## 4. Database Layer & Models Audit

### Files Under `backend/app/db/`:
- `models/document.py` → **0 bytes (EMPTY)** [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]
- `models/citation.py` → **0 bytes (EMPTY)** [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]
- `models/api_cache.py` → **0 bytes (EMPTY)** [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]
- `base.py`: Contains DDL for `api_cache` table and indexes.
- `session.py`: Implements `CacheManager` class.

### CacheManager Verification:
- Manages an SQLite database (`data/api_cache.db`).
- Table Schema:
  ```sql
  CREATE TABLE IF NOT EXISTS api_cache (
      id            INTEGER PRIMARY KEY AUTOINCREMENT,
      cache_key     TEXT    UNIQUE NOT NULL,
      api_source    TEXT    NOT NULL,
      lookup_type   TEXT    NOT NULL,
      query_params  TEXT    NOT NULL,
      response_data TEXT    NOT NULL,
      found         INTEGER NOT NULL DEFAULT 0,
      created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
      expires_at    TEXT    NOT NULL
  );
  ```
- **Evaluation:** The cache manager functions well for caching provider queries with SHA-256 hashed keys, connection-per-thread pattern, and JSON serialization.
- **Test Coverage Clarification [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)]:** Contrary to earlier audit claims that the entire DB has 0% test coverage, `CacheManager` is tested by 10 comprehensive unit tests in `tests/test_validator.py`. The 0% coverage applies exclusively to business document/report persistence.

---

## 5. Pipeline Service & Verification Service

### Pipeline Service (`services/pipeline_service.py`):
- Orchestrates:
  1. `pdf_extractor.extract_from_bytes()`
  2. `ref_parser.parse_references()`
  3. `intext_parser.parse()`
  4. `citation_mapper.map_citations()`
  5. `verification_service.verify_reference()` (for each reference)
  6. `similarity_checker.compute_similarity()` & `nli_checker.check_entailment()`
  7. `decision_engine.process_citation()`
  8. `score_calculator.calculate_score()`

### Verification Service Flow & Short-Circuiting (`modules/validator/verification_service.py`):
- Implements cascading lookup:
  - Cache $\to$ DOI lookup $\to$ Title+Author lookup.
- Priority order: CrossRef $\to$ Semantic Scholar $\to$ OpenAlex.
- **Short-Circuiting Behavior [[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)]:**
  - In `verification_service.py:293-303`: If CrossRef returns a candidate and `tm.is_match == True` ($\text{score} \ge 0.85$), **the service returns immediately**. Semantic Scholar and OpenAlex are **NOT called** for that reference.
  - Previous claims that "all 3 providers are called for every reference" represent standalone benchmark conditions, not production pipeline execution.
  - However, when a citation is fabricated or CrossRef fails to find an exact match, the service falls through to Semantic Scholar (incurring 429 delays) and OpenAlex sequentially.

---

## 6. Academic Provider Clients

### CrossRef Client (`crossref_client.py`):
- Stable rate limit (5 req/s).
- Fallback search with cleaned main title for books with subtitles.
- **False Positive Candidate Risk [[FIND-13](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-13)]:** BM25 keyword matching returns partial hits (~0.51 score) for completely fabricated titles. Retaining $\ge 0.85$ threshold is critical.

### Semantic Scholar Client (`semantic_scholar.py`):
- **429 Bottleneck [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)]:** Strict unauthenticated 1 req/s public limit triggers 429 backoff retries (3s + 4s + 8s = 15s).
- S2 accounted for 115.57s when evaluated across 7 references in unauthenticated tests.

### OpenAlex Client (`openalex_client.py`):
- Uses `raw_author_name.search:{surname}` filter.
- **Mailto Omission [[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)]:** Default configuration leaves `OPENALEX_MAILTO: str = ""` empty in `config.py:31`, preventing requests from entering the polite pool.

---

## 7. Neuro Checker Layer

### Embedder (`modules/neuro_checker/embedder.py`):
- Loads `sentence-transformers/all-MiniLM-L6-v2`.
- Cold load: **21.16s**; Inference: **16.64ms**.
- Singleton pattern implemented via `__new__`, but initialized lazily on first query [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)].

### NLI Checker (`modules/neuro_checker/nli_checker.py`):
- Loads `cross-encoder/nli-MiniLM2-L6-H768`.
- Cold load: **31.24s**; Inference: **21.17ms**.
- Invoked only when similarity score falls in the gray zone ($0.45 \le \text{sim} < 0.65$).
- Fast during inference (~37ms combined), but 52s cold-start inside HTTP request causes gateway timeouts.

---

## 8. Security, Authentication & Vulnerability Audit

1. **Authentication & Authorization [[FIND-09](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-09)]:**
   - In `analysis.py:95-153`:
     ```python
     _DEMO_USER = UserResponse(id="user-001", name="Vo Hoang Phong", email="phong.vo@university.edu", ...)
     ```
   - Endpoints `/auth/login`, `/auth/register`, `/auth/me` are hardcoded mocks that echo `_DEMO_USER`.
   - **Access Control:** No authentication dependencies (`Depends`) exist on `/documents`, `/reports/{id}`, `/settings`, or `/documents/upload`.
   - **Data Tenancy:** Data in `_report_store` and `_document_list` is shared globally in RAM with no `user_id` scoping.
   - *Risk Distinction:* Acceptable for a controlled thesis demonstration, but a critical security gap for multi-user production.
2. **Server-Side Request Forgery (SSRF) [[FIND-15](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-15)]:**
   - **REFUTED.** Outgoing HTTP requests in all 3 clients call fixed API base URLs (`api.crossref.org`, `api.semanticscholar.org`, `api.openalex.org`). The application never fetches arbitrary student-supplied URLs.
3. **SQL Injection:**
   - SQLite queries in `base.py` and `session.py` use parameterized queries (`?`). SQL injection risk is **LOW**.
4. **Supply Chain & Dependencies [[FIND-20](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-20)]:**
   - No automated vulnerability scan reports (`pip-audit`, `safety`) are archived in the repository. Status is **UNVERIFIED**.
