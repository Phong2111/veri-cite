# VeriCite Root Cause Analysis (RCA)

**Scope:** Deep-dive forensic analysis of all verified functional, performance, persistence, security, and UI bugs.  
**Last Synchronized:** October 2, 2026 (Reflecting Hotfix Amendments & Verified Fixes)  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

### BUG-001 (FIND-01)

* **ID:** BUG-001 / FIND-01
* **Severity:** **P0 (Blocker / Data Loss)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** Database / Persistence / Documents API ([document_store.py](file:///c:/Project/DACNTT/veri-cite/backend/app/db/document_store.py), [deps.py](file:///c:/Project/DACNTT/veri-cite/backend/app/api/deps.py))
* **Symptom:** Documents and analysis reports disappeared completely from the Documents page (`/documents`) and History page after a browser reload, server restart, or container cycle.
* **Root Cause:** Persistence for documents and analysis reports was never implemented in the database layer. The application stored all state in volatile process memory (`_report_store = {}`, `_document_list = []`).
* **Resolution & Verification:**
  - Implemented `DocumentStore` in [backend/app/db/document_store.py](file:///c:/Project/DACNTT/veri-cite/backend/app/db/document_store.py): thread-safe SQLite singleton managing `documents` and `reports` tables with WAL mode.
  - Removed in-memory stores in [backend/app/api/deps.py](file:///c:/Project/DACNTT/veri-cite/backend/app/api/deps.py); replaced with `get_document_store()`.
  - Migrated [upload.py](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py), [reports.py](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/reports.py), and [analysis.py](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/analysis.py) to read and write through `DocumentStore`.
  - Added named Docker volume `vericite_data:/app/backend/data` in [docker-compose.yml](file:///c:/Project/DACNTT/veri-cite/docker-compose.yml).
  - Verified with 2 process restart persistence tests in `backend/tests/test_api.py`. Data persists across restarts.

---

### BUG-002 (FIND-02)

* **ID:** BUG-002 / FIND-02
* **Severity:** **P0 (Performance / Availability)**
* **Status:** `VERIFIED (Open)`
* **Component:** Academic Provider Client ([semantic_scholar.py:91-130](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/semantic_scholar.py#L91-L130))
* **Symptom:** Analysis of essays with references that trigger Semantic Scholar fallback takes 2 to 4 minutes or fails. Logs fill with repeated HTTP 429 rate limit errors.
* **Reproduction:**
  1. Upload a paper with references that miss CrossRef or run standalone provider query without setting `SEMANTIC_SCHOLAR_API_KEY`.
  2. Monitor terminal logs: S2 client retries at 3s, 4s, 8s (= 15s delay per query).
* **Root Cause:** Semantic Scholar enforces an unauthenticated rate limit of 1 request per second and severely throttles burst requests by IP. VeriCite queries S2 without client-side pacing.
* **Recommended Fix:** Implement an asynchronous token bucket rate limiter strictly capping requests at 0.9 req/s. Query S2 conditionally only when CrossRef fails or confidence is low.

---

### BUG-003 (FIND-03)

* **ID:** BUG-003 / FIND-03
* **Severity:** **P0 (Performance / External Integration)**
* **Status:** `VERIFIED (Open / Mitigated)`
* **Component:** Academic Provider Client ([openalex_client.py:59-72](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/openalex_client.py#L59-L72), [config.py:31](file:///c:/Project/DACNTT/veri-cite/backend/app/core/config.py#L31))
* **Symptom:** OpenAlex queries experience throttled rates under burst queries when mailto is unconfigured.
* **Root Cause:** OpenAlex requires a valid `mailto` parameter in requests to enter the "polite pool" (10 req/s with 100,000 requests/day). Default configuration leaves `OPENALEX_MAILTO` empty.
* **Mitigation Implemented:** `openalex_client.py` now includes mailto in User-Agent and query params if provided, and caps rate at a safe 1.0 req/s anonymous floor if omitted. To unlock the full 10 req/s polite pool, users must set `OPENALEX_MAILTO` in `.env`.

---

### BUG-004 (FIND-06)

* **ID:** BUG-004 / FIND-06
* **Severity:** **P1 (User Interface / Aesthetics)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** Frontend UI ([IntegrityRing.tsx:80-102](file:///c:/Project/DACNTT/veri-cite/frontend/src/components/analysis/IntegrityRing.tsx#L80-L102), [Documents.tsx:241](file:///c:/Project/DACNTT/veri-cite/frontend/src/pages/Documents.tsx#L241))
* **Symptom:** On the Documents page grid cards, the circular integrity score badge displayed numbers and text ("SCORE") that bled and overflowed outside the circular SVG boundary.
* **Root Cause:** `IntegrityRing` hardcoded fixed typography classes (`text-2xl`) and an unconditional subtitle ("Score") without scaling relative to the `size` prop.
* **Resolution & Verification:**
  - In `frontend/src/components/analysis/IntegrityRing.tsx:80-102`:
    - Typography scales dynamically: `size < 60` uses `text-xs leading-none tabular-nums font-bold` (12px), `size < 90` uses `text-base`, `size >= 90` uses `text-2xl`.
    - Subtitle "Score" is conditionally rendered only when `{size >= 60 && ...}`, completely hidden on compact size 44.
    - Outer container styled with `overflow: 'hidden'`.
  - Verified on Documents page at `size={44}`: score text fits cleanly within the 36px inner diameter.

---

### BUG-005 (FIND-07)

* **ID:** BUG-005 / FIND-07
* **Severity:** **P1 (Architecture / Throughput)**
* **Status:** `VERIFIED (Open)`
* **Component:** Verification Pipeline ([pipeline_service.py:178-183](file:///c:/Project/DACNTT/veri-cite/backend/app/services/pipeline_service.py#L178-L183), [verification_service.py:243-276](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py#L243-L276))
* **Symptom:** Total analysis time scales linearly with the number of references whenever fallback occurs ($O(N)$ network scaling).
* **Root Cause:** All network queries are executed synchronously in a nested for-loop. `MAX_CONCURRENT_API_CALLS = 3` in `config.py` is unreferenced.
* **Recommended Fix:** Refactor `VerificationService` to use `httpx.AsyncClient` with an `asyncio.Semaphore(3)` to query providers concurrently and process references in parallel batches.

---

### BUG-006 (FIND-08)

* **ID:** BUG-006 / FIND-08
* **Severity:** **P1 (Latency / User Experience)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** Neuro Checker ML Initialization ([backend/main.py:17-53](file:///c:/Project/DACNTT/veri-cite/backend/main.py#L17-53))
* **Symptom:** The first upload after server startup froze for over 50 seconds before progress began.
* **Root Cause:** Deep learning models were lazily loaded on first inference rather than pre-warmed during application startup.
* **Resolution & Verification:**
  - Implemented `lifespan` startup hook in [backend/main.py:17-53](file:///c:/Project/DACNTT/veri-cite/backend/main.py#L17-53) executing `_prewarm_models()` via `loop.run_in_executor(None, _prewarm_models)`.
  - Both `TextEmbedder` and `NLIChecker` are pre-warmed during server startup before traffic is accepted. First user upload executes immediately without cold-start freeze.

---

### BUG-007 (FIND-17)

* **ID:** BUG-007 / FIND-17
* **Severity:** **P2 (Development Environment / Docker)**
* **Status:** `UNVERIFIED` (Mitigated by Named Volume)
* **Component:** Docker / Uvicorn Configuration ([Dockerfile:31](file:///c:/Project/DACNTT/veri-cite/backend/Dockerfile#L31), [docker-compose.yml:17-22](file:///c:/Project/DACNTT/veri-cite/docker-compose.yml#L17-L22))
* **Symptom:** Writing to SQLite cache was hypothesized to trigger Uvicorn worker hot-reloads.
* **Current Status:** Not reproduced in current testing. Mitigated by mounting `vericite_data` named volume at `/app/backend/data`.

---

### BUG-008 (FIND-10)

* **ID:** BUG-008 / FIND-10
* **Severity:** **P2 (Frontend State)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** Frontend Mock API Client ([api.ts:183-209](file:///c:/Project/DACNTT/veri-cite/frontend/src/services/api.ts#L183-L209))
* **Symptom:** In mock mode (`VITE_USE_MOCK=true`), uploaded documents appeared in the Report view, but navigating back to Documents revealed the uploaded document was missing.
* **Root Cause:** Mock mutation returned a transient report without pushing the new document into `mockDocuments`.
* **Resolution & Verification:**
  - In `frontend/src/services/api.ts:183-209`, `uploadAndAnalyze` mock branch now calls `mockDocuments.unshift({...})` and registers `mockReports[newReport.id] = newReport`.
  - Newly uploaded mock documents persist cleanly when navigating back to `/documents`.

---

### BUG-009 (FIND-11)

* **ID:** BUG-009 / FIND-11
* **Severity:** **P2 (User Interface)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** Frontend Dashboard / Shell ([Dashboard.tsx:28-40, 75-77](file:///c:/Project/DACNTT/veri-cite/frontend/src/pages/Dashboard.tsx#L28-L40), [MainLayout.tsx:24-32](file:///c:/Project/DACNTT/veri-cite/frontend/src/layouts/MainLayout.tsx#L24-L32))
* **Symptom:** Dashboard greeting displayed hardcoded mock name ("Vo") regardless of who was logged in.
* **Root Cause:** Direct hardcoded dependency on static `mockCurrentUser` instead of active session state.
* **Resolution & Verification:**
  - `Dashboard.tsx` and `MainLayout.tsx` now fetch current user profile dynamically via `api.getCurrentUser()`.
  - Greeting displays `{currentUser ? currentUser.name.split(' ')[0] : '...'}` dynamically.

---

### BUG-010 (FIND-12)

* **ID:** BUG-010 / FIND-12
* **Severity:** **P2 (Security / Ingestion Validation)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** API Ingestion ([upload.py:120-149](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py#L120-L149))
* **Symptom:** Upload endpoint accepted files ending in `.pdf` without verifying magic bytes, and read unbounded file sizes into memory.
* **Root Cause:** Missing `Content-Length` pre-check, unbounded `file.read()`, and missing magic-bytes header check (`%PDF-`).
* **Resolution & Verification:**
  - In [upload.py:120-149](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py#L120-L149):
    1. Validates `.endswith(".pdf")`.
    2. Inspects `Content-Length` header — rejects $>50\text{MB}$ before reading any bytes (HTTP 413).
    3. Reads with hard ceiling `await file.read(_MAX_UPLOAD_BYTES + 1)`.
    4. Validates non-empty payload.
    5. Validates `%PDF-` magic header bytes (HTTP 400).
  - Tested with 6 test cases in `backend/tests/test_api.py::TestUploadEndpoint`.

---

### BUG-011 (FIND-13)

* **ID:** BUG-011 / FIND-13
* **Severity:** **P2 (False Positive / Algorithmic Precision)**
* **Status:** `VERIFIED (Open)`
* **Component:** CrossRef Client / Fuzzy Matcher ([crossref_client.py:245-265](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/crossref_client.py#L245-L265))
* **Symptom:** Completely fabricated paper queries return unrelated candidate papers from CrossRef with scores around 0.45–0.55.
* **Root Cause:** CrossRef BM25 keyword matching returns top-ranking keyword matches rather than empty lists on fabricated queries.
* **Recommended Fix:** Keep strict title match threshold at $\ge 0.85$, and require author surname match before accepting candidate.

---

### BUG-012 (FIND-14)

* **ID:** BUG-012 / FIND-14
* **Severity:** **P2 (Decision Engine Logic)**
* **Status:** `VERIFIED (Open)`
* **Component:** Decision Engine Rules ([rules.py:214, 305](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/rules.py#L214))
* **Symptom:** An orphan reference (Type 4 Backward) that ALSO has a minor student typo (Type 2 Metadata) gets labeled solely as `METADATA_MISMATCH`, hiding the fact that it was never cited in the body.
* **Root Cause:** Sequential mutually exclusive rule evaluation cannot represent composite multi-type citation violations.
* **Recommended Fix:** Allow secondary flags or multi-tagging in `CitationVerificationReport`.

---

### BUG-013 (FIND-04)

* **ID:** BUG-013 / FIND-04
* **Severity:** **P1 (API Contract Mismatch)**
* **Status:** `FIXED ✅` (Resolved Oct 1, 2026)
* **Component:** Frontend/Backend Integration ([analysis.py:38-51](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/analysis.py#L38-L51), [api.ts:85-93](file:///c:/Project/DACNTT/veri-cite/frontend/src/services/api.ts#L85-L93))
* **Symptom:** Calling `api.getDocument(id)` in frontend with `VITE_USE_MOCK=false` failed with HTTP 404 / 405 Method Not Allowed.
* **Root Cause:** Backend exposed `GET /documents` and `GET /reports/{id}`, but never implemented `GET /documents/{document_id}`.
* **Resolution & Verification:**
  - Added `@router.get("/documents/{document_id}")` in [backend/app/api/v1/endpoints/analysis.py:38-51](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/analysis.py#L38-L51).
  - Backed by `DocumentStore.get_document()` with fallback to `get_report()`.
  - Tested in `backend/tests/test_api.py::TestDocumentEndpoints`.

---

### BUG-014 (FIND-05)

* **ID:** BUG-014 / FIND-05
* **Severity:** **P1 (User Experience / Real-time Feedback)**
* **Status:** `VERIFIED (Open)`
* **Component:** Upload Flow ([api.ts:213-225](file:///c:/Project/DACNTT/veri-cite/frontend/src/services/api.ts#L213-L225), [Documents.tsx:63](file:///c:/Project/DACNTT/veri-cite/frontend/src/pages/Documents.tsx#L63))
* **Symptom:** When uploading a PDF in backend mode (`VITE_USE_MOCK=false`), the UI progress indicator remains frozen at 15% for the entire duration of the request (up to 3.5 minutes).
* **Root Cause:** Backend upload endpoint is a single synchronous blocking HTTP request rather than a job-based or streaming workflow.
* **Recommended Fix:** Adopt async job submission (`POST /documents/upload` returning `job_id`) with Server-Sent Events (SSE) or polling endpoint (`GET /jobs/{id}`) to broadcast real pipeline stage events.
