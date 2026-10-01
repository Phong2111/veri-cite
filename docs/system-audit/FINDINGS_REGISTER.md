# VeriCite System Audit: Master Findings Register

**Document Version:** 2.1  
**Original Audit Date:** September 30, 2026  
**Amendment Date:** October 1, 2026  
**Status Taxonomy:**
- `VERIFIED`: Proven by direct source code inspection, configuration analysis, or empirical test logs with exact line references.
- `UNVERIFIED`: Plausible hypothesis or previous benchmark claim lacking reproducible evidence, logs, or execution scripts in the current workspace.
- `REFUTED`: Claim in earlier audit notes that is directly contradicted by actual codebase implementation or runtime behavior.
- `FIXED ✅`: Finding confirmed in v2.0 audit and subsequently resolved. Exact files and lines updated.

---

## Amendment Log (v2.1 — October 1, 2026)

| Finding | Change | Details |
| :--- | :--- | :--- |
| **FIND-01** | `VERIFIED` → `FIXED ✅` | `DocumentStore` (SQLite) implemented. `deps.py` in-memory stores removed. Upload, Reports, Documents, History endpoints migrated. Docker named volume `vericite_data` added. |
| **FIND-12** | `VERIFIED` → `FIXED ✅` | BUG-010 fully resolved: Content-Length header check fires before any read; capped stream-read `(MAX+1)` enforced; validation order corrected. |
| **FIND-04** | `VERIFIED` → `FIXED ✅` | `GET /documents/{id}` endpoint previously added; now also backed by `DocumentStore`. |

---

## 1. Summary of Findings by Status

| Status | Count | Finding IDs |
| :--- | :---: | :--- |
| **FIXED ✅** | **3** | FIND-01, FIND-04, FIND-12 |
| **VERIFIED (Open)** | **11** | FIND-02, FIND-03, FIND-05, FIND-06, FIND-07, FIND-08, FIND-09, FIND-10, FIND-11, FIND-13, FIND-14, FIND-19 |
| **UNVERIFIED** | **3** | FIND-17, FIND-18, FIND-20 |
| **REFUTED** | **2** | FIND-15 (SSRF Risk), FIND-16 (0% Database Test Coverage) |

---

## 2. Master Findings Ledger

| ID | Title / Subsystem | Severity | Status | Evidence / Source Code Location | Reproduction Conditions | Impact | Verified Recommendation |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| **FIND-01** | **In-Memory Document & Report Storage (Data Loss)**<br>*(Persistence)* | **P0** | `FIXED ✅` | **Resolution (Oct 1, 2026):**<br>• [`document_store.py`](file:///d:/veri-cite/backend/app/db/document_store.py) — New `DocumentStore` singleton with `documents` + `reports` SQLite tables, WAL mode, thread-safe.<br>• [`deps.py`](file:///d:/veri-cite/backend/app/api/deps.py) — `_report_store = {}` and `_document_list = []` removed; replaced by `get_document_store()`.<br>• [`upload.py`](file:///d:/veri-cite/backend/app/api/v1/endpoints/upload.py) — `save_document()` + `save_report()` called after pipeline.<br>• [`reports.py`](file:///d:/veri-cite/backend/app/api/v1/endpoints/reports.py) — `store.get_report(report_id)` replaces dict lookup.<br>• [`analysis.py`](file:///d:/veri-cite/backend/app/api/v1/endpoints/analysis.py) — all list/get endpoints use `DocumentStore`.<br>• [`docker-compose.yml`](file:///d:/veri-cite/docker-compose.yml) — Named volume `vericite_data:/app/backend/data`; `SQLITE_DOCS_DB_PATH` env var.<br>• [`config.py`](file:///d:/veri-cite/backend/app/core/config.py) — `SQLITE_DOCS_DB_PATH` + `docs_db_path` property added. | Upload PDF. Restart backend. Refresh `/documents`. — **Now persists correctly.** | ~~100% data loss across server restarts.~~ **Resolved.** | ✅ Implemented SQLite persistence via `DocumentStore`. |
| **FIND-02** | **Semantic Scholar 1 req/s Public Quota & 429 Storms**<br>*(Providers / Performance)* | **P0** | `VERIFIED` | • [semantic_scholar.py:91-130](file:///d:/veri-cite/backend/app/modules/validator/semantic_scholar.py#L91-L130)<br>• Backoff: `3.0s`, `4.0s`, `8.0s` (= 15s per failed attempt) | Run pipeline without `SEMANTIC_SCHOLAR_API_KEY`. | Adds 15s per un-cached query. Dominates total runtime. | Token bucket limiter (0.9 req/s). Query S2 only when CrossRef fails. |
| **FIND-03** | **OpenAlex Missing `OPENALEX_MAILTO` Configuration**<br>*(Providers / Configuration)* | **P0** | `VERIFIED` | • [config.py](file:///d:/veri-cite/backend/app/core/config.py) (`OPENALEX_MAILTO: str = ""`) | Run search without configuring `OPENALEX_MAILTO`. | Uses throttled public pool instead of polite pool (10 req/s). | Set fallback developer email header in default config. |
| **FIND-04** | **API Contract Mismatch: `GET /documents/{id}` Missing**<br>*(Frontend / Backend Contract)* | **P1** | `FIXED ✅` | **Resolution:** `GET /documents/{document_id}` added in [`analysis.py`](file:///d:/veri-cite/backend/app/api/v1/endpoints/analysis.py). Now backed by `DocumentStore.get_document()` with fallback to `get_report()`. | ~~HTTP 404 on single document lookup.~~ **Resolved.** | ~~Single document lookup impossible.~~ **Resolved.** | ✅ Endpoint implemented and SQLite-backed. |
| **FIND-05** | **Upload Progress Callback Ignored in Real Backend Mode**<br>*(Frontend / UX)* | **P1** | `VERIFIED` | • [api.ts:161-169](file:///d:/veri-cite/frontend/src/services/api.ts#L161-L169) | Upload PDF with `VITE_USE_MOCK=false`. | Progress modal frozen until HTTP completes. | Async job pattern with SSE/WebSocket/polling. |
| **FIND-06** | **IntegrityRing Typography SVG Boundary Overflow**<br>*(Frontend / UI Layout)* | **P1** | `VERIFIED` | • [Documents.tsx:241](file:///d:/veri-cite/frontend/src/pages/Documents.tsx#L241) (`size={44}`, `strokeWidth={4}`) | Navigate to `/documents` in Grid view. | Numbers spill outside SVG circle. | Scale font dynamically based on `size` prop. |
| **FIND-07** | **Sequential Execution & Unused Concurrency Setting**<br>*(Backend / Architecture)* | **P1** | `VERIFIED` | • [pipeline_service.py:178-183](file:///d:/veri-cite/backend/app/services/pipeline_service.py#L178-L183)<br>• `MAX_CONCURRENT_API_CALLS = 3` unused | Analyze doc with multiple failing CrossRef lookups. | Latency scales linearly. | `httpx.AsyncClient` + semaphore. |
| **FIND-08** | **Cold ML Model Loading inside Active Request Thread**<br>*(Backend / Performance)* | **P1** | `VERIFIED` | • [embedder.py:46-55](file:///d:/veri-cite/backend/app/modules/neuro_checker/embedder.py#L46-L55) (cold load: 21.16s) | Restart backend. Upload immediately. | First upload hangs ~52s. | Pre-warm in FastAPI lifespan startup. |
| **FIND-09** | **Mock Auth Demo & Lack of User Tenancy**<br>*(Security / Auth)* | **P2** | `VERIFIED` (Demo Scope) | • [analysis.py:95-153](file:///d:/veri-cite/backend/app/api/v1/endpoints/analysis.py#L95-L153) | Inspect any API route. | All endpoints unauthenticated; global data. Fine for thesis. | Document as "Thesis Demo Mock". JWT for production. |
| **FIND-10** | **Mock Mode Disappearing Uploaded Documents**<br>*(Frontend / Mock State)* | **P2** | `VERIFIED` | • [api.ts:150-159](file:///d:/veri-cite/frontend/src/services/api.ts#L150-L159) | `VITE_USE_MOCK=true`. Upload. Navigate away. | Uploaded doc disappears from list. | `mockDocuments.unshift(newDocItem)` in `api.ts`. |
| **FIND-11** | **Hardcoded User Greeting in Dashboard Shell**<br>*(Frontend / UI)* | **P2** | `VERIFIED` | • [Dashboard.tsx:74](file:///d:/veri-cite/frontend/src/pages/Dashboard.tsx#L74) | Log in with different user. | Always displays "Vo". | Connect to dynamic auth context. |
| **FIND-12** | **Unbounded Upload Read & Missing PDF Magic Byte Check**<br>*(Security / Ingestion)* | **P2** | `FIXED ✅` | **Resolution (Oct 1, 2026):**<br>• [`upload.py`](file:///d:/veri-cite/backend/app/api/v1/endpoints/upload.py) — Full BUG-010 fix with 5-step guard:<br>  1. Extension check (no I/O).<br>  2. `Content-Length` header check — reject **before any read**.<br>  3. `await file.read(MAX+1)` — hard RAM ceiling.<br>  4. Empty-file check.<br>  5. PDF magic-bytes check (`%PDF-`).<br>  6. `_MAX_UPLOAD_BYTES = 50 MB` module-level constant. | Upload 500MB file. **Rejected at header check — no bytes read.** | ~~DoS hazard.~~ **Resolved.** | ✅ Proper 5-step upload guard implemented. |
| **FIND-13** | **CrossRef Keyword Matching Yields False Positive Candidates**<br>*(Algorithm / Matcher)* | **P2** | `VERIFIED` | • [crossref_client.py:245-265](file:///d:/veri-cite/backend/app/modules/validator/crossref_client.py#L245-L265) | Query CrossRef with fabricated title. | Returns unrelated papers (~0.51 score). | Strict title threshold ≥ 0.85 + author overlap. |
| **FIND-14** | **Rule Evaluation Priority Masks Backward Orphan Citations**<br>*(Decision Engine)* | **P2** | `VERIFIED` | • [rules.py:214](file:///d:/veri-cite/backend/app/modules/decision_engine/rules.py#L214) | Submit uncited reference with metadata mismatch. | Labels `METADATA_MISMATCH` only, hiding orphan status. | Enable composite defect tagging. |
| **FIND-15** | **Arbitrary Server-Side Request Forgery (SSRF) Risk**<br>*(Security)* | **P2** | `REFUTED` | All HTTP requests use hardcoded base URLs. No arbitrary URL fetching. | N/A | N/A | **Finding Refuted.** Maintain fixed API client endpoints. |
| **FIND-16** | **Database Subsystem Claimed to Have "0% Test Coverage"**<br>*(Testing / Verification)* | **P2** | `REFUTED` | • [test_validator.py:82-175](file:///d:/veri-cite/backend/tests/test_validator.py#L82-L175) — 10 unit tests for `CacheManager`. | N/A | **Refuted / Clarified:** `api_cache.db` is well-tested. Document/report gap resolved by FIND-01 fix. | **See FIND-01 (FIXED).** |
| **FIND-17** | **Uvicorn Hot-Reload Worker Reset on Cache DB Write**<br>*(Infra / Development)* | **P2** | `UNVERIFIED` | • uvicorn `--reload` with watchfiles | Not reproduced. | Hypothesized reload on `.db` write. | SQLite DB now in named Docker volume outside source dir — partially mitigated. |
| **FIND-18** | **Benchmark Claims: 100% Accuracy, 100% F1, 44.4ms/file**<br>*(Benchmark / Evaluation)* | **P2** | `UNVERIFIED / UNREPRODUCIBLE` | • `evaluate.py` (empty file) | Cannot reproduce. | Metrics unverifiable. | Re-implement `benchmarks/evaluate.py` with reproducible pipeline. |
| **FIND-19** | **Docker Healthcheck Shallow Liveness vs Pipeline Readiness**<br>*(Deployment / Ops)* | **P2** | `VERIFIED` | • [docker-compose.yml:25](file:///d:/veri-cite/docker-compose.yml#L25) probes `GET /health` only | Cause ML model failure. `/health` still healthy. | Container healthy even if pipeline broken. | Point healthcheck to `/api/v1/health/pipeline`. |
| **FIND-20** | **Dependency Vulnerability & Supply Chain Status**<br>*(Security / Dependencies)* | **P3** | `UNVERIFIED` | No scan reports in repository. | N/A | Cannot assert security. | Integrate `pip-audit` + `npm audit` in CI. |

---

## 3. Cross-Reference Index by System Component

- **Database & Persistence:** FIND-01 ✅, FIND-16, FIND-17
- **Academic Providers:** FIND-02, FIND-03, FIND-07, FIND-13
- **Frontend & UI:** FIND-04 ✅, FIND-05, FIND-06, FIND-10, FIND-11
- **Machine Learning / Neuro-Symbolic:** FIND-08, FIND-14
- **Security & Ingestion:** FIND-09, FIND-12 ✅, FIND-15, FIND-20
- **Testing & Benchmarks:** FIND-16, FIND-18
- **Deployment & Infrastructure:** FIND-17, FIND-19
