# VeriCite Backend Architecture & Codebase Audit

**Stack:** Python 3.13, FastAPI 0.141, Pydantic 2.13, PyMuPDF 1.28, SQLite, Sentence-Transformers 6.1, PyTorch 2.14.  
**Auditor:** Senior Backend Engineer & Systems Architect.  
**Status:** Audit & Architecture Documentation (Updated with Hotfix Resolutions).  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Executive Summary

The backend codebase exhibits solid algorithmic foundations in symbolic parsing, regex-based bibliographic extraction, and neuro-symbolic rule evaluation. The separation of concerns between parsers, existence validators, similarity checkers, and the decision engine is conceptually sound.

Recent hotfixes have addressed several of the initial core engineering deficits:
- ✅ **Database Persistence Resolved [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]:** Volatile in-memory dicts have been replaced by `DocumentStore` ([backend/app/db/document_store.py](file:///c:/Project/DACNTT/veri-cite/backend/app/db/document_store.py)), persisting documents and reports in SQLite (`documents.db`) inside a named Docker volume (`vericite_data`).
- ✅ **API Contract Defect Resolved [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]:** The missing `GET /documents/{document_id}` endpoint was added to `analysis.py` backed by `DocumentStore`.
- ✅ **Cold Start Eliminated [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)]:** FastAPI lifespan startup hook now pre-warms `TextEmbedder` and `NLIChecker` at boot time.
- ✅ **Upload Ingestion Guarded [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)]:** Content-Length header rejection, 50MB ceiling, and `%PDF-` magic-bytes check now guard the upload endpoint.
- 🔴 **Remaining Bottlenecks:** Synchronous blocking design [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05), [FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)] and unauthenticated Semantic Scholar 1 req/s rate limits [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)] remain open.

---

## 2. API Routing & Presentation Layer

### Router Layout (`backend/app/api/v1/`):
- `router.py`: Aggregates sub-routers with clean prefixing.
- `endpoints/upload.py`:
  - `POST /documents/upload`: Primary ingestion endpoint. Guarded by 50MB ceiling and magic byte checks, processes PDF, transforms report, saves to `DocumentStore`, and returns `AnalysisReportResponse`.
  - `GET /reports/{report_id}`: Retrieves persisted report from `DocumentStore`.
  - `GET /health/pipeline`: Diagnoses health of PyMuPDF, SQLite cache, Embedder, and NLI.
- `endpoints/analysis.py`:
  - `GET /documents`: Returns all documents from `DocumentStore.list_documents()`.
  - `GET /documents/{document_id}`: Single document lookup backed by `DocumentStore.get_document()` [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04) - FIXED].
  - `GET /history`: Returns audit history from `DocumentStore.list_history()`.
  - `GET /settings` & `PUT /settings`: Manages analysis parameters in memory.
  - `/auth/login`, `/auth/register`, `/auth/me`: Hardcoded demo mocks.
- `backend/main.py`:
  - `GET /health`: Shallow liveness endpoint returning `{"status": "healthy"}` [[FIND-19](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-19)].
  - `lifespan`: Pre-warms ML models before serving traffic [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08) - FIXED].

### Presentation Layer Assessment:
1. **Resolved Contract Gap [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]:**
   - `GET /documents/{document_id}` was implemented in `analysis.py:38-51`. It queries `DocumentStore.get_document()` with fallback to `get_report()`, returning HTTP 404 with structured detail if not found.
2. **Synchronous Upload Execution [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05) - OPEN]:**
   - `POST /documents/upload` does not return a job ticket or 202 Accepted. It holds the HTTP socket open while waiting for external APIs.
3. **Guarded Ingestion Pipeline [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12) - FIXED]:**
   - Enforces 50MB ceiling via `request.headers.get("content-length")` before stream reading.
   - Reads with `await file.read(_MAX_UPLOAD_BYTES + 1)`.
   - Validates `%PDF-` magic bytes, rejecting invalid payloads with HTTP 400.

---

## 3. Dependency Injection & Storage Architecture (`deps.py`)

In `backend/app/api/deps.py`:
```python
def get_document_store() -> DocumentStore:
    """Return the DocumentStore singleton."""
    return DocumentStore()
```
- **Resolution [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]:** Ephemeral global dicts `_report_store` and `_document_list` have been completely removed.
- All endpoints now obtain the thread-safe `DocumentStore` singleton via dependency injection.

---

## 4. Database Layer & Persistence Audit

### Database Subsystems:
1. **API Response Cache (`backend/app/db/session.py` - `CacheManager`):**
   - Database: `data/api_cache.db` (`api_cache` table).
   - Functions for caching external academic API queries by SHA-256 key with 30-day TTL.
   - Covered by 10 unit tests in `tests/test_validator.py` [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)].
2. **Document & Report Store (`backend/app/db/document_store.py` - `DocumentStore`):**
   - Database: `data/documents.db` (`documents` and `reports` tables).
   - Schema:
     - `documents`: `id`, `filename`, `file_size`, `upload_date`, `status`, `total_citations`, `verified`, `suspicious`, `hallucinated`, `integrity_score`, `created_at`.
     - `reports`: `id`, `document_id` (FK), `report_json`, `created_at`.
   - Features: WAL mode (`PRAGMA journal_mode=WAL`), foreign key enforcement, thread-local connection pool, indexed timestamps.
   - Volume: Mounted via Docker named volume `vericite_data:/app/backend/data` in `docker-compose.yml`, ensuring data survives container recreation.
   - Tested: Covered by integration tests in `backend/tests/test_api.py`.

---

## 5. Pipeline Service & Verification Service

### Pipeline Service (`services/pipeline_service.py`):
- Orchestrates Stage 1 (PyMuPDF) $\to$ Stage 2 (Academic Verification) $\to$ Stage 3 (Neuro Similarity & NLI) $\to$ Stage 4 (Decision Engine) $\to$ Score Calculator.

### Verification Service Flow & Short-Circuiting (`modules/validator/verification_service.py`):
- Cascading lookup: Cache $\to$ DOI lookup $\to$ Title+Author lookup.
- Priority order: CrossRef $\to$ Semantic Scholar $\to$ OpenAlex.
- **Short-Circuiting Behavior [[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)]:**
  - In `verification_service.py:293-303`: If CrossRef returns a candidate and `tm.is_match == True` ($\ge 0.85$), the service returns immediately. Secondary providers are skipped for that reference.
  - Worst-case cascade latency occurs when citations are fabricated or miss CrossRef, triggering sequential fallback.

---

## 6. Academic Provider Clients

### CrossRef Client (`crossref_client.py`):
- Stable rate limit (5 req/s).
- **False Positive Candidate Risk [[FIND-13](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-13)]:** BM25 keyword matching returns partial hits (~0.51 score) for completely fabricated titles. Retaining $\ge 0.85$ threshold is critical.

### Semantic Scholar Client (`semantic_scholar.py`):
- **429 Bottleneck [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)]:** Strict unauthenticated 1 req/s public limit triggers 429 backoff retries (3s + 4s + 8s = 15s).

### OpenAlex Client (`openalex_client.py`):
- Uses `raw_author_name.search:{surname}` filter.
- **Mailto Handling [[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03) - MITIGATED]:** Automatically caps rate at 1.0 req/s if unconfigured; includes mailto header and query parameter when set in `.env`.

---

## 7. Neuro Checker Layer & Pre-Warming

### Embedder (`modules/neuro_checker/embedder.py`):
- Model: `sentence-transformers/all-MiniLM-L6-v2` (384-dim).
- Inference: **16.64ms** per sentence.

### NLI Checker (`modules/neuro_checker/nli_checker.py`):
- Model: `cross-encoder/nli-MiniLM2-L6-H768`.
- Inference: **21.17ms** per pair.

### Lifespan Pre-Warming [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08) - FIXED]:
- `backend/main.py:17-53` implements FastAPI `lifespan` hook executing `_prewarm_models()` via background executor at application boot time.
- Models are resident in memory before incoming HTTP traffic is accepted, eliminating first-request timeout risks.

---

## 8. Security & Vulnerability Audit

1. **Authentication & Authorization [[FIND-09](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-09)]:**
   - `/auth/login`, `/auth/register`, `/auth/me` remain hardcoded demo mocks returning `_DEMO_USER`. Endpoints have no token verification. Acceptable for prototype/thesis demo; must be refactored with JWT for production.
2. **SSRF [[FIND-15](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-15) - REFUTED]:**
   - Outgoing HTTP calls use fixed base URLs only. No arbitrary URL fetching.
3. **Ingestion Security [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12) - FIXED]:**
   - 50MB ceiling and `%PDF-` magic-bytes check enforced.
4. **Supply Chain [[FIND-20](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-20) - UNVERIFIED]:**
   - Pinned dependencies in `requirements.txt`; automated scanner integration (`pip-audit`) recommended.

---

## 9. Automated Test Suite Status

- **Total Backend Tests:** **167 Passed, 0 Failed** (in ~62s).
- **Test Suite Breakdown:**
  - `test_api.py`: **30 integration tests** (Upload validation, Document CRUD, Report lookup, History, Settings, Persistence restart).
  - `test_decision_engine.py`: **15 unit tests**.
  - `test_intext_mapper.py`: **41 unit tests**.
  - `test_neuro.py`: **26 unit tests**.
  - `test_parser.py`: **12 unit tests**.
  - `test_pipeline.py`: **2 integration tests**.
  - `test_validator.py`: **41 unit tests** (including 10 `CacheManager` tests).
- **Result:** API Presentation Layer and Database Persistence gaps are completely closed.
