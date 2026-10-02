# VeriCite Full System Audit

**Audit Date:** September 30, 2026  
**Last Synchronized:** October 2, 2026 (Reflecting Hotfix Amendments & Verified Fixes)  
**Auditor Roles:** Senior Software Architect, QA Engineer, Backend Engineer, Frontend Engineer, Data Engineer, Performance Engineer  
**Repository:** VeriCite — Automated Citation Hallucination Checker  
**Target Environment:** Local Windows / Docker Compose (FastAPI + React Vite)  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)  
**Audit Policy:** Strict verification against source code and runtime behavior. No source code modifications applied in this phase.

---

## 1. Executive Summary & Readiness Assessment

VeriCite is a Neuro-Symbolic system designed to detect fabricated, mismatched, or out-of-context academic citations in student research papers and theses. The core concept integrates:
1. **Symbolic Parsing & Mapping:** Extracting in-text citations and reference entries using PyMuPDF and regex heuristics, pairing them via bipartite matching.
2. **Academic Provider Verification:** Confirming publication existence and bibliographic metadata through CrossRef, Semantic Scholar, and OpenAlex.
3. **Neural Semantic Verification:** Running Sentence-Transformers embedders and Cross-Encoder NLI models to verify contextual citation claims against source abstracts.
4. **Deterministic Decision Engine:** Applying prioritized symbolic rules to classify citations (`VERIFIED`, `SUSPICIOUS`, `HALLUCINATED`, `UNVERIFIED`).

### Overall System Readiness: **PROTOTYPE STABILIZED (7 Major Deficiencies Resolved; Core Performance & Async Processing Remain Open)**

Following the recent hotfix cycle (October 1–2, 2026), **7 major architectural and functional deficiencies have been successfully fixed and verified in code**:
- ✅ **Persistence Resolved [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]:** `DocumentStore` (SQLite `documents.db`) was implemented with WAL mode and container volume persistence (`vericite_data`), eliminating data loss on server restarts.
- ✅ **API Contract Aligned [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)]:** `GET /documents/{document_id}` was added to `analysis.py`, eliminating 404/405 errors on single document lookup.
- ✅ **UI Overflow Fixed [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)]:** `IntegrityRing` dynamically scales typography based on `size` prop and hides the "Score" subtitle when `size < 60`, fitting cleanly inside document card badges.
- ✅ **Cold Start Eliminated [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)]:** ML models (`TextEmbedder`, `NLIChecker`) are now pre-warmed during FastAPI `lifespan` startup, removing the 52s freeze on first user upload.
- ✅ **Mock Persistence Fixed [[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10)]:** Mock `uploadAndAnalyze` now persists new items to `mockDocuments` and `mockReports`.
- ✅ **Dynamic User Session [[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11)]:** Dashboard and Layout headers dynamically load the active user profile via `api.getCurrentUser()`.
- ✅ **Upload Ingestion Guarded [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)]:** Enforces Content-Length header checks, 50MB ceiling, and `%PDF-` magic-bytes validation before reading bytes.
- ✅ **API Test Coverage Established:** Added `test_api.py` with 30 integration tests; all **167 tests pass cleanly**.

### Current Defect & Domain Status:

| Domain | Status | Current Reality & References |
| :--- | :---: | :--- |
| **Data Persistence** | 🟢 **RESOLVED** | Backed by `DocumentStore` (`documents.db`) in named volume `vericite_data`. Data survives server/container restarts. [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)] |
| **Network Throughput** | 🔴 **OPEN (P0)** | Unauthenticated S2 calls hit 1 req/s rate limits with 15s backoff loops. Analysis takes 2–4 minutes when fallback is triggered. [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)] |
| **Provider Concurrency** | 🟡 **OPEN (P1)** | References processed sequentially; `MAX_CONCURRENT_API_CALLS` unused. [[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)] |
| **Upload Progress UX** | 🟡 **OPEN (P1)** | Real upload ignores progress callback; UI progress freezes at 15% until HTTP completes. [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)] |
| **UI Aesthetics / Layout** | 🟢 **RESOLVED** | `IntegrityRing` typography scales cleanly; subtitle hidden on compact viewports (`size={44}`). [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)] |
| **Security & Auth** | 🟡 **DEMO SCOPE** | Auth endpoints are hardcoded demo mocks (`_DEMO_USER`). APIs are completely public. [[FIND-09](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-09)] |
| **Ingestion Security** | 🟢 **RESOLVED** | 50MB size ceiling, Content-Length check, `%PDF-` magic-byte verification implemented. [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)] |
| **Test Suite Coverage** | 🟢 **STRENGTHENED** | 167 backend unit & integration tests passing (including 30 API tests). [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)] |

---

## 2. Verified System Architecture

```mermaid
graph TD
    subgraph Frontend["Frontend Layer (React 18 + Vite)"]
        UI_Doc["Documents.tsx (Grid/List with Dynamic IntegrityRing)"]
        UI_Rep["AnalysisReport.tsx"]
        UI_Dash["Dashboard.tsx (Dynamic User Greeting)"]
        API_Client["services/api.ts (USE_MOCK toggle + Persistent Mock)"]
    end

    subgraph Backend_API["FastAPI Web Layer"]
        Upload_EP["POST /api/v1/documents/upload (50MB + Magic Byte Guard)"]
        Doc_EP["GET /api/v1/documents"]
        DocItem_EP["GET /api/v1/documents/{document_id}"]
        Rep_EP["GET /api/v1/reports/{id}"]
        Diag_EP["GET /api/v1/health/pipeline"]
        Health_EP["GET /health (Shallow)"]
        Lifespan["FastAPI Lifespan (Pre-warms Embedder & NLI)"]
    end

    subgraph Pipeline["Neuro-Symbolic Pipeline (pipeline_service.py)"]
        Stage1["Stage 1: PDFExtractor & Parsers (PyMuPDF)"]
        Stage2["Stage 2: VerificationService (Cascading Lookup)"]
        Stage3["Stage 3: SimilarityChecker & NLIChecker (Pre-warmed in RAM)"]
        Stage4["Stage 4: DecisionEngine (Symbolic Rules)"]
    end

    subgraph Storage["Persistent Storage Layer (Named Volume: vericite_data)"]
        DB_Cache[("SQLite api_cache.db (api_cache table)")]
        DB_Store[("SQLite documents.db (documents & reports tables)")]
    end

    subgraph Providers["External Academic APIs (Sequential Sync)"]
        CR["CrossRef REST API (5 req/s)"]
        S2["Semantic Scholar API (1 req/s public limit)"]
        OA["OpenAlex Works API (Polite mailto header support)"]
    end

    UI_Doc -->|HTTP POST (Blocks)| Upload_EP
    Lifespan -.->|Pre-warms models at boot| Stage3
    Upload_EP --> Pipeline
    Pipeline --> Stage1 --> Stage2 --> Stage3 --> Stage4
    Stage2 <--> DB_Cache
    Stage2 -->|Short-circuiting Cascade| CR
    CR -.->|Fallback on miss| S2
    S2 -.->|Fallback on miss| OA
    Stage4 --> Upload_EP
    Upload_EP -->|Transactional Save| DB_Store
    Doc_EP -->|Query| DB_Store
    DocItem_EP -->|Query| DB_Store
    Rep_EP -->|Query| DB_Store
```

---

## 3. Runtime Verification & Flow Analysis

### 3.1 Document Ingestion Flow (`upload_and_analyze`)
1. **File Upload:** The client uploads a PDF via `POST /api/v1/documents/upload`.
2. **Ingestion Guard [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12) - FIXED]:** 
   - Checks `filename.endswith(".pdf")`.
   - Inspects `Content-Length` header — rejects payloads $>50\text{MB}$ before reading any bytes into memory (HTTP 413).
   - Reads bytes with a hard cap: `await file.read(_MAX_UPLOAD_BYTES + 1)`.
   - Validates `%PDF-` magic header bytes — rejects disguised binaries (HTTP 400).
3. **Extraction:** PyMuPDF extracts text and bibliography in under 100ms.
4. **Cascading Verification:** For each reference:
   - Queries `api_cache.db`. If cached and matched, returns immediately.
   - If not cached, queries CrossRef. If CrossRef returns a candidate and `tm.is_match == True` ([verification_service.py:293-303](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py#L293-L303)), **it returns immediately and short-circuits**.
   - If CrossRef misses or fails match threshold ($\ge 0.85$), it falls back to Semantic Scholar, then OpenAlex.
   - If a reference is fabricated, it queries all 3 providers sequentially, incurring 429 backoff delays on Semantic Scholar (3s + 4s + 8s = 15s) [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)].
5. **Neuro-Semantic Verification [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08) - FIXED]:** Deep learning models are resident in memory due to pre-warming in FastAPI lifespan; inference executes in $<40\text{ms}$ without cold-start delay.
6. **Relational Persistence [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01) - FIXED]:** The final report and document metadata are committed to SQLite `documents.db` via `DocumentStore`. Data survives application restarts and Docker rebuilds.

---

## 4. Priority Ranked Defect Overview (Open Findings)

| Priority | Finding ID | Title | Verified Impact | Root Cause & Location |
| :---: | :--- | :--- | :--- | :--- |
| **P0** | **FIND-02** | Semantic Scholar 1 req/s Public Rate Limit Storms | Multi-minute latency (15s backoff per failed query) whenever fallback queries S2 unauthenticated. | `semantic_scholar.py:91-130` retries at 3s, 4s, 8s without client-side request pacing. |
| **P0** | **FIND-03** | Missing OpenAlex Polite Mailto Configuration | OpenAlex queries default to 1.0 req/s floor unless email is configured in `.env`. | `config.py:31` defaults `OPENALEX_MAILTO` to empty string `""`. |
| **P1** | **FIND-05** | Upload Progress Callback Stalls in Real Mode | Upload progress modal sits frozen at 15% for up to 3.5 minutes. | `api.ts:213-225` bypasses `onStepChange` in real backend mode; request is monolithic blocking POST. |
| **P1** | **FIND-07** | Sequential Execution & Unused Concurrency Setting | Latency scales linearly with unresolved reference count. | `pipeline_service.py:178` loops synchronously; `MAX_CONCURRENT_API_CALLS` unused. |
| **P2** | **FIND-09** | Mock Authentication & Lack of API Authorization | Unauthenticated public endpoints; no data tenancy or user separation. | `analysis.py:95-153` stubs auth with `_DEMO_USER` ("Vo Hoang Phong") for demo. |
| **P2** | **FIND-13** | CrossRef False Positive Hits on Fake Titles | Fabricated papers risk false confirmation if threshold $< 0.85$. | `crossref_client.py:245` BM25 returns partial keyword hits (~0.51 score). |
| **P2** | **FIND-14** | Decision Rule Priority Masks Backward Orphans | Uncited references with year typos labeled only as `METADATA_MISMATCH`. | `rules.py:214` evaluates Rule 04 (Metadata) before Rule 06 (Orphan). |
| **P2** | **FIND-19** | Shallow Docker Healthcheck vs Pipeline Readiness | Container reports healthy even if ML/pipeline dependencies fail. | `docker-compose.yml:25` checks `/health` instead of `/api/v1/health/pipeline`. |

---

## 5. Clarified & Refuted Findings

### 1. Refuted: "Server-Side Request Forgery (SSRF) Risk" [[FIND-15](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-15)]
- **Previous Claim:** Uploaded papers could trigger SSRF by supplying internal IP addresses in citation DOIs or URLs.
- **Codebase Verification:** Outgoing HTTP calls in `crossref_client.py:92`, `semantic_scholar.py:91`, and `openalex_client.py:89` execute requests strictly against hardcoded base URLs.
- **Conclusion:** **REFUTED.** The application never executes HTTP requests against arbitrary hostnames or user-provided URLs.

### 2. Refuted / Resolved: "Database Subsystem has 0% Test Coverage" [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)]
- **Previous Claim:** The database layer has 0 tests and 0% test coverage.
- **Codebase Verification:** `backend/tests/test_validator.py` contains 10 unit tests for `CacheManager`. In addition, `backend/tests/test_api.py` now includes dedicated tests for `DocumentStore` persistence across process resets.
- **Conclusion:** **REFUTED / RESOLVED.** Both SQLite caching and document persistence are covered by automated tests.

### 3. Refuted: "Non-PDF File Upload Causes Unhandled Server Crash" [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)]
- **Previous Claim:** Uploading a renamed binary crashes PyMuPDF and causes an unhandled server exception.
- **Codebase Verification:** Handled gracefully via HTTP 500 JSON previously; now rejected cleanly with HTTP 400 at ingestion via magic-bytes check.
- **Conclusion:** **RESOLVED.**

### 4. Unverified: "Uvicorn Worker Hot-Reload Triggered by SQLite Writes" [[FIND-17](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-17)]
- **Current Status:** Not reproduced in current environment. Mitigated by isolating SQLite files inside named volume `vericite_data`.

### 5. Unverified / Unreproducible: "Benchmark Evaluation Claims (100% F1, 44ms/file)" [[FIND-18](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-18)]
- **Current Status:** `benchmarks/evaluate.py` remains empty (0 bytes). Metrics cannot be reproduced from existing codebase artifacts.

---

## 6. Strategic Recommendations

1. **API Rate Limiting & Concurrency (P0):**
   - Implement client-side token-bucket rate limiter for Semantic Scholar (0.9 req/s).
   - Refactor provider cascade into asynchronous parallel tasks (`httpx.AsyncClient`) with semaphore concurrency.
2. **Decoupled Job Queue & Progress Updates (P1):**
   - Replace blocking `POST /documents/upload` with an asynchronous job queue (`job_id`) and SSE / WebSocket progress streaming to eliminate the 15% progress freeze.
3. **Operational Hardening (P2):**
   - Point container healthcheck to `/api/v1/health/pipeline`.
   - Implement composite defect tagging in Decision Engine so backward orphans with typos are not obscured.
