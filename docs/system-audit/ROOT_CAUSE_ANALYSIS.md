# VeriCite Root Cause Analysis (RCA)

**Scope:** Deep-dive forensic analysis of all verified functional, performance, persistence, security, and UI bugs.  
**Policy:** Strict investigation and evidence collection. **No source code fixes applied in this phase.**  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

### BUG-001 (FIND-01)

* **ID:** BUG-001 / FIND-01
* **Severity:** **P0 (Blocker / Data Loss)**
* **Status:** `VERIFIED`
* **Component:** Database / Persistence / Documents API ([deps.py:31-34](file:///c:/Project/DACNTT/veri-cite/backend/app/api/deps.py#L31-L34), [document.py](file:///c:/Project/DACNTT/veri-cite/backend/app/db/models/document.py), [citation.py](file:///c:/Project/DACNTT/veri-cite/backend/app/db/models/citation.py))
* **Symptom:** Documents and analysis reports disappear completely from the Documents page (`/documents`) and History page after a browser reload, server restart, or container cycle.
* **Reproduction:**
  1. Upload a valid PDF essay via UI or API (`POST /api/v1/documents/upload`).
  2. Complete analysis and verify report is viewable at `/reports/{id}`.
  3. Navigate to `/documents` — the document appears.
  4. Restart backend server process or restart Docker container.
  5. Refresh browser on `/documents` — the document list is completely empty.
* **Evidence:**
  - `backend/app/db/models/document.py` is an empty file (0 bytes).
  - `backend/app/db/models/citation.py` is an empty file (0 bytes).
  - In `backend/app/api/deps.py` lines 31–34:
    ```python
    # report_id → AnalysisReportResponse
    _report_store: Dict[str, AnalysisReportResponse] = {}

    # Ordered list for document listing / history
    _document_list: list[DocumentListItem] = []
    ```
  - In `backend/app/api/v1/endpoints/upload.py` lines 166–175, newly analyzed documents are only inserted into `_report_store` and `_document_list`. Zero `INSERT` statements are issued to SQLite.
* **Root Cause:** Persistence for documents and analysis reports was never implemented in the database layer. The application stores all state in volatile process memory.
* **Impact:** 100% data loss across server restarts. Users cannot maintain an audit trail or revisit past reports.
* **Recommended Fix:** Implement SQLite tables `documents`, `citations`, and `analysis_reports` in `backend/app/db/`. Modify `deps.py` and `upload.py` to persist all entities using SQLAlchemy ORM or direct SQLite transactions with foreign key relationships.
* **Complexity:** Medium (3–4 days).
* **Regression Test:** `tests/test_persistence.py::test_document_survives_process_restart`.

---

### BUG-002 (FIND-02)

* **ID:** BUG-002 / FIND-02
* **Severity:** **P0 (Performance / Availability)**
* **Status:** `VERIFIED`
* **Component:** Academic Provider Client ([semantic_scholar.py:91-130](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/semantic_scholar.py#L91-L130))
* **Symptom:** Analysis of essays with references that trigger Semantic Scholar fallback takes 2 to 4 minutes or fails. Logs fill with repeated HTTP 429 rate limit errors.
* **Reproduction:**
  1. Upload a paper with references that miss CrossRef or run standalone provider query without setting `SEMANTIC_SCHOLAR_API_KEY`.
  2. Monitor Uvicorn terminal logs during processing.
* **Evidence:**
  - Profiler run output on test PDF:
    ```
    S2 rate limited (429), retrying in 3.0s (attempt 1/3)
    S2 rate limited (429), retrying in 4.0s (attempt 2/3)
    S2 rate limited (429), retrying in 8.0s (attempt 3/3)
    S2: all 3 retries exhausted for https://api.semanticscholar.org/graph/v1/paper/search
    Total SemanticScholar Time: 115.57s | Hits: 2/7 | Avg: 16.51s per ref
    ```
* **Root Cause:** Semantic Scholar enforces an unauthenticated rate limit of 1 request per second and severely throttles burst requests by IP. VeriCite queries S2 without a client-side pacing interval. When a 429 is encountered, the client sleeps 3s + 4s + 8s = 15s per query before returning `None`.
* **Impact:** Adds 15+ seconds of latency per failed query; single-handedly accounts for over 50% of total pipeline run time when fallback is engaged.
* **Recommended Fix:**
  1. Make Semantic Scholar queries conditional (only query S2 if CrossRef returns weak or no match).
  2. Implement an asynchronous token bucket rate limiter strictly capping requests at 0.9 req/s.
  3. Support persistent caching so identical references never query S2 twice.
  4. Provide prompt in documentation / UI for users to supply a free Semantic Scholar API key (which unlocks 10 req/s).
* **Complexity:** Low-Medium (1–2 days).
* **Regression Test:** `tests/test_validator.py::test_semantic_scholar_rate_limiter_pacing`.

---

### BUG-003 (FIND-03)

* **ID:** BUG-003 / FIND-03
* **Severity:** **P0 (Performance / External Integration)**
* **Status:** `VERIFIED`
* **Component:** Academic Provider Client ([openalex_client.py:65-72](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/openalex_client.py#L65-L72), [config.py:31](file:///c:/Project/DACNTT/veri-cite/backend/app/core/config.py#L31))
* **Symptom:** OpenAlex queries experience HTTP 429 rate limits and 14-second retry backoffs during multi-reference analysis.
* **Reproduction:**
  1. Run back-to-back title lookups through `OpenAlexClient` without configuring `OPENALEX_MAILTO`.
  2. Inspect logs: `OpenAlex rate limited (429), retrying in 2s... in 4s... in 8s`.
* **Evidence:**
  - `backend/app/core/config.py` line 31: `OPENALEX_MAILTO: str = ""`.
  - Profiler run output:
    ```
    OpenAlex rate limited (429), retrying in 2s (attempt 1/3)
    OpenAlex rate limited (429), retrying in 4s (attempt 2/3)
    OpenAlex rate limited (429), retrying in 8s (attempt 3/3)
    Total OpenAlex Time: 92.07s
    ```
* **Root Cause:** OpenAlex requires a valid `mailto` parameter in requests to enter the "polite pool" (which grants 10 req/s with 100,000 requests/day). Without `mailto`, unauthenticated requests share a heavily throttled common public pool that throttles under modest bursts.
* **Impact:** Unnecessary latency overhead of 14s per throttled reference; combined provider latency exceeds 3.5 minutes when cascade falls through to OpenAlex.
* **Recommended Fix:** Require a default valid `mailto` or configured developer email in `.env` (`OPENALEX_MAILTO=user@domain.edu`); pass `User-Agent: VeriCite/1.0 (mailto:...)` on all headers.
* **Complexity:** Low (1 hour).
* **Regression Test:** `tests/test_validator.py::test_openalex_polite_pool_headers`.

---

### BUG-004 (FIND-06)

* **ID:** BUG-004 / FIND-06
* **Severity:** **P1 (User Interface / Aesthetics)**
* **Status:** `VERIFIED`
* **Component:** Frontend UI ([IntegrityRing.tsx:80-88](file:///c:/Project/DACNTT/veri-cite/frontend/src/components/analysis/IntegrityRing.tsx#L80-L88), [Documents.tsx:241](file:///c:/Project/DACNTT/veri-cite/frontend/src/pages/Documents.tsx#L241))
* **Symptom:** On the Documents page grid cards, the circular integrity score badge displays numbers (e.g. `0%`, `100%`) and text ("SCORE") that bleed and overflow outside the circular SVG boundary.
* **Reproduction:**
  1. Open `/documents` in browser.
  2. Switch to Grid view.
  3. Observe the bottom left of each document card.
* **Evidence:**
  - In `Documents.tsx` line 241:
    ```tsx
    <IntegrityRing score={doc.integrityScore} size={44} strokeWidth={4} />
    ```
  - In `IntegrityRing.tsx` lines 80–88:
    ```tsx
    <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
      <span className="stat-number text-2xl" style={{ color: theme.text }}>
        {animatedScore}%
      </span>
      <span className="text-2xs font-medium uppercase tracking-wider mt-0.5" style={{ color: 'var(--text-xmuted)' }}>
        Score
      </span>
    </div>
    ```
  - Inner diameter for `size={44}` and `strokeWidth={4}` is $44 - (2 \times 4) = 36\text{px}$.
  - `text-2xl` has font size 24px and line height 32px. The text "Score" adds another 14px. Total element height is 48px, exceeding the 36px inner circle (133% height) and overflowing visually.
* **Root Cause:** `IntegrityRing` was designed for `size=120` and hardcodes fixed typography classes (`text-2xl`) and an unconditional subtitle ("Score") without scaling relative to the `size` prop.
* **Impact:** Severe visual glitch directly on the primary user dashboard; breaks UI professionalism and design guidelines.
* **Recommended Fix:** Make typography scale proportionally with `size`:
  ```tsx
  const isCompact = size < 60;
  const fontSize = isCompact ? 'text-xs leading-none font-bold' : size < 90 ? 'text-lg' : 'text-2xl';
  // Hide subtitle when isCompact is true
  ```
* **Complexity:** Low (1 hour).
* **Regression Test:** Visual regression test across `size={44}`, `size={96}`, `size={120}` for scores `0`, `1`, `50`, `99`, `100`.

---

### BUG-005 (FIND-07)

* **ID:** BUG-005 / FIND-07
* **Severity:** **P1 (Architecture / Throughput)**
* **Status:** `VERIFIED`
* **Component:** Verification Pipeline ([pipeline_service.py:178-183](file:///c:/Project/DACNTT/veri-cite/backend/app/services/pipeline_service.py#L178-L183), [verification_service.py:243-276](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py#L243-L276))
* **Symptom:** Total analysis time scales linearly with the number of references whenever fallback occurs ($O(N \times M)$ where $N$ is reference count and $M$ is provider count).
* **Reproduction:**
  1. Analyze an essay with 7 references that require provider cascading: takes up to 220s.
  2. Analyze an essay with 20 references: would take over 10 minutes.
* **Evidence:**
  - `pipeline_service.py` lines 178–183:
    ```python
    for ref in references:
        v_res = self.verification_service.verify_reference(ref)
    ```
  - `MAX_CONCURRENT_API_CALLS = 3` defined in `config.py:23` is completely unreferenced.
  - *Context:* Note that `verification_service.py:293-303` short-circuits if CrossRef matches; the worst-case linear penalty occurs on misses, typos, or hallucinations.
* **Root Cause:** All network queries are executed synchronously in a nested for-loop. There is no `asyncio.gather()`, thread pool executor, or concurrent task scheduler.
* **Impact:** Severe scalability barrier; prevents real-time or responsive document processing.
* **Recommended Fix:** Refactor `VerificationService` to use `httpx.AsyncClient` with an `asyncio.Semaphore(3)` to query providers concurrently and process references in parallel batches.
* **Complexity:** High (4–5 days).
* **Regression Test:** `tests/test_pipeline.py::test_concurrent_verification_speed`.

---

### BUG-006 (FIND-08)

* **ID:** BUG-006 / FIND-08
* **Severity:** **P1 (Latency / User Experience)**
* **Status:** `VERIFIED`
* **Component:** Neuro Checker ML Initialization ([embedder.py:46-55](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/embedder.py#L46-L55), [nli_checker.py:46-55](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/neuro_checker/nli_checker.py#L46-L55), [main.py:38-42](file:///c:/Project/DACNTT/veri-cite/backend/main.py#L38-L42))
* **Symptom:** The first upload after server startup freezes for over 50 seconds before progress begins.
* **Reproduction:**
  1. Restart backend process.
  2. Upload any document via API or UI.
  3. Measure time to first progress update.
* **Evidence:**
  - Benchmark measurements:
    - `TextEmbedder._load_model()`: **21.161s**
    - `NLIChecker._load_model()`: **31.241s**
    - Total cold load time: **52.402s**
  - In `backend/main.py`, the lifespan handler is empty:
    ```python
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
    ```
* **Root Cause:** Deep learning models are lazily loaded on first inference rather than pre-warmed during application startup.
* **Impact:** Terrible first-request experience; frequent HTTP gateway timeouts (504 Gateway Timeout) on reverse proxies.
* **Recommended Fix:** Pre-warm `TextEmbedder` and `NLIChecker` in the FastAPI `lifespan` startup hook so models are resident in memory before traffic is accepted.
* **Complexity:** Low (2 hours).
* **Regression Test:** `tests/test_neuro.py::test_models_prewarmed_on_startup`.

---

### BUG-007 (FIND-17)

* **ID:** BUG-007 / FIND-17
* **Severity:** **P2 (Development Environment / Docker)**
* **Status:** `UNVERIFIED` (Hypothesized Development Concern)
* **Component:** Docker / Uvicorn Configuration ([Dockerfile:31](file:///c:/Project/DACNTT/veri-cite/backend/Dockerfile#L31), [docker-compose.yml:17-22](file:///c:/Project/DACNTT/veri-cite/docker-compose.yml#L17-L22))
* **Symptom:** Writing to SQLite cache was hypothesized to trigger Uvicorn worker hot-reloads, terminating running requests.
* **Reproduction Status:**
  - Attempted reproduction under current watchfiles configuration did not trigger worker restarts on SQLite writes.
* **Evidence:**
  - `docker-compose.yml` mounts `./backend:/app/backend`.
  - SQLite database default path is `backend/data/api_cache.db`.
  - `CMD ["python", "-m", "uvicorn", "backend.main:app", "--reload", "--reload-dir", "backend"]`.
* **Conclusion & Status:** **UNVERIFIED.** While locating dynamic databases inside reload-watched directories is poor practice, worker termination has not been empirically observed in the current setup.
* **Recommended Fix:** Store database files in a separate volume mount (e.g., `/data/api_cache.db`) or specify `--reload-exclude "data/*"`.
* **Complexity:** Low (1 hour).

---

### BUG-008 (FIND-10)

* **ID:** BUG-008 / FIND-10
* **Severity:** **P2 (Frontend State)**
* **Status:** `VERIFIED`
* **Component:** Frontend Mock API Client ([api.ts:150-159](file:///c:/Project/DACNTT/veri-cite/frontend/src/services/api.ts#L150-L159))
* **Symptom:** In mock mode (`VITE_USE_MOCK=true`), uploaded documents appear in the Report view, but navigating back to Documents reveals the uploaded document is missing.
* **Reproduction:**
  1. Set `VITE_USE_MOCK=true` in `frontend/.env`.
  2. Upload an essay.
  3. Navigate back to `/documents`. Only the 3 static mock essays appear.
* **Evidence:**
  - In `frontend/src/services/api.ts` lines 150–159, `uploadAndAnalyze` returns a transient report object without adding it to `mockDocuments`.
* **Root Cause:** Mock mutation does not push the new document into the in-memory `mockDocuments` array.
* **Impact:** Confuses stakeholders and testers testing the UI in mock mode.
* **Recommended Fix:** In `api.ts`, append the newly created document to `mockDocuments.unshift(newDocItem)`.
* **Complexity:** Low (30 minutes).

---

### BUG-009 (FIND-11)

* **ID:** BUG-009 / FIND-11
* **Severity:** **P2 (User Interface)**
* **Status:** `VERIFIED`
* **Component:** Frontend Dashboard / Shell ([Dashboard.tsx:74](file:///c:/Project/DACNTT/veri-cite/frontend/src/pages/Dashboard.tsx#L74), [MainLayout.tsx:15](file:///c:/Project/DACNTT/veri-cite/frontend/src/layouts/MainLayout.tsx#L15))
* **Symptom:** Dashboard greeting displays hardcoded mock name ("Vo") regardless of who is logged in.
* **Reproduction:**
  1. Log in as a different user via `/login`.
  2. Visit `/dashboard`. The title still reads "Vo" (from `mockCurrentUser`).
* **Evidence:**
  - `Dashboard.tsx` line 74: `{mockCurrentUser.name.split(' ')[0]}`.
  - `MainLayout.tsx` line 15: `import { mockCurrentUser } from '../mocks/mockData'`.
* **Root Cause:** Direct dependency on static mock data rather than an authenticated user context.
* **Impact:** Breaks multi-user presentation realism.
* **Recommended Fix:** Implement an `AuthContext` backed by `api.getCurrentUser()` and consume `user.name`.
* **Complexity:** Low-Medium (1 day).

---

### BUG-010 (FIND-12)

* **ID:** BUG-010 / FIND-12
* **Severity:** **P2 (Security / Ingestion Validation)**
* **Status:** `VERIFIED` (Unbounded Read) / `REFUTED` (Unhandled Crash)
* **Component:** API Ingestion ([upload.py:118, 149-156](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py#L118))
* **Symptom:** Upload endpoint accepts files ending in `.pdf` without verifying MIME type or magic bytes, and reads unlimited file size into memory.
* **Reproduction:**
  1. Upload a 500MB random text file renamed to `payload.pdf`.
  2. Backend loads all 500MB into memory via `await file.read()`.
  3. PyMuPDF fails to parse the invalid file.
  4. Backend traps the exception in `try...except Exception as e` and returns HTTP 500 JSON.
* **Evidence:**
  - `upload.py` line 118: `pdf_bytes = await file.read()` (no size check).
  - `upload.py` lines 140–156: Catches exception gracefully and returns:
    ```python
    raise HTTPException(status_code=500, detail={"error": type(e).__name__, "message": str(e), ...})
    ```
* **Clarified Status:** The lack of file size limit and magic byte check is **VERIFIED**. However, the previous assertion that this causes an unhandled server process crash is **REFUTED**.
* **Impact:** Denial of Service hazard via memory exhaustion under large concurrent uploads.
* **Recommended Fix:** Enforce a 50MB file size limit before reading full content, and validate `pdf_bytes[:5] == b"%PDF-"`.
* **Complexity:** Low (1 hour).

---

### BUG-011 (FIND-13)

* **ID:** BUG-011 / FIND-13
* **Severity:** **P2 (False Positive / Algorithmic Precision)**
* **Status:** `VERIFIED`
* **Component:** CrossRef Client / Fuzzy Matcher ([crossref_client.py:245-265](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/crossref_client.py#L245-L265))
* **Symptom:** Completely fabricated paper queries return unrelated candidate papers from CrossRef with scores around 0.45–0.55.
* **Reproduction:**
  1. Query CrossRef with fake title: "Hyper-Quantum Neural Holographic Transformers for Cryptographic Photosynthesis".
  2. CrossRef returns: "Expanded Quantum Cryptographic Entangling Processes" (Score: 0.51).
* **Evidence:**
  - CrossRef uses BM25 keyword relevance ranking. If a paper doesn't exist, it returns top-ranking keyword matches rather than an empty list.
* **Root Cause:** CrossRef API has no concept of "exact match only"; client must filter candidates aggressively.
* **Impact:** If `TITLE_MATCH_THRESHOLD` is set below 0.70, fabricated papers will be falsely confirmed as real papers with metadata mismatches.
* **Recommended Fix:** Keep strict title match threshold at $\ge 0.85$, and require author surname match before accepting candidate.
* **Complexity:** Low (1 hour).

---

### BUG-012 (FIND-14)

* **ID:** BUG-012 / FIND-14
* **Severity:** **P2 (Decision Engine Logic)**
* **Status:** `VERIFIED`
* **Component:** Decision Engine Rules ([rules.py:214, 305](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/decision_engine/rules.py#L214))
* **Symptom:** An orphan reference (Type 4 Backward) that ALSO has a minor student typo (Type 2 Metadata) gets labeled solely as `METADATA_MISMATCH`, hiding the fact that it was never cited in the body.
* **Reproduction:**
  1. Submit reference: `The Elements of Statistical Learning` (Hastie et al., year written as 2017 instead of 2009).
  2. Do not cite it in the body text (`is_orphan = True`).
  3. System outputs status: `METADATA_MISMATCH` instead of signaling both errors.
* **Evidence:**
  - `rules.py` line 214 evaluates `RULE_04_METADATA_MISMATCH` before `RULE_06_ORPHAN` (line 305).
* **Root Cause:** Sequential mutually exclusive rule evaluation cannot represent composite multi-type citation violations.
* **Impact:** Instructors are not alerted that the student failed to cite the reference in the text.
* **Recommended Fix:** Allow secondary flags or multi-tagging in `CitationVerificationReport` so citations can carry both `is_orphan = True` and `metadata_mismatch = True`.
* **Complexity:** Medium (2 days).

---

### BUG-013 (FIND-04)

* **ID:** BUG-013 / FIND-04
* **Severity:** **P1 (API Contract Mismatch)**
* **Status:** `VERIFIED`
* **Component:** Frontend/Backend Integration ([api.ts:85-93](file:///c:/Project/DACNTT/veri-cite/frontend/src/services/api.ts#L85-L93), [analysis.py:27](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/analysis.py#L27), [upload.py:168](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py#L168))
* **Symptom:** Calling `api.getDocument(id)` in frontend with `VITE_USE_MOCK=false` fails with HTTP 404 / 405 Method Not Allowed.
* **Reproduction:**
  1. Set `VITE_USE_MOCK=false`.
  2. Invoke `api.getDocument("doc-1")` from any view.
* **Evidence:**
  - Frontend `api.ts` lines 85–93:
    ```typescript
    const response = await fetch(`${API_BASE_URL}/documents/${id}`);
    ```
  - Backend `analysis.py` only defines `@router.get("/documents")`.
  - Backend `upload.py` defines `@router.get("/reports/{report_id}")`.
* **Root Cause:** Incomplete REST contract: backend exposes list documents (`GET /documents`) and single reports (`GET /reports/{id}`), but never implemented `GET /documents/{id}`.
* **Impact:** Single document lookup in real backend mode is broken.
* **Recommended Fix:** Add `@router.get("/documents/{document_id}")` in `analysis.py` or align frontend to use `GET /reports/{id}`.
* **Complexity:** Low (1 hour).

---

### BUG-014 (FIND-05)

* **ID:** BUG-014 / FIND-05
* **Severity:** **P1 (User Experience / Real-time Feedback)**
* **Status:** `VERIFIED`
* **Component:** Upload Flow ([api.ts:161-169](file:///c:/Project/DACNTT/veri-cite/frontend/src/services/api.ts#L161-L169), [Documents.tsx:63](file:///c:/Project/DACNTT/veri-cite/frontend/src/pages/Documents.tsx#L63))
* **Symptom:** When uploading a real PDF in backend mode (`VITE_USE_MOCK=false`), the UI progress indicator remains frozen at 15% for the entire duration of the request (up to 3.5 minutes).
* **Reproduction:**
  1. Upload PDF with `VITE_USE_MOCK=false`.
  2. Observe progress modal. It shows "15%" and never advances until the report suddenly opens.
* **Evidence:**
  - `api.ts` lines 161–169 bypasses `onStepChange` callback in the real backend branch.
  - In mock mode, lines 135–148 fire simulated callbacks at 25%, 55%, 80%, 100%.
  - `Documents.tsx:63` initializes progress with `setAnalysisProgress(15)`.
* **Root Cause:** Backend upload endpoint is a single synchronous blocking HTTP request rather than a job-based or streaming workflow.
* **Impact:** User assumes application has crashed or frozen.
* **Recommended Fix:** Adopt async job submission (`POST /documents/upload` returning `job_id`) with Server-Sent Events (SSE) or polling endpoint (`GET /jobs/{id}`) to broadcast real pipeline stage events.
* **Complexity:** Medium-High (3 days).
