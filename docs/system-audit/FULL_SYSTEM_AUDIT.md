# VeriCite Full System Audit

**Audit Date:** September 30, 2026  
**Auditor Roles:** Senior Software Architect, QA Engineer, Backend Engineer, Frontend Engineer, Data Engineer, Performance Engineer  
**Repository:** VeriCite — Automated Citation Hallucination Checker  
**Target Environment:** Local Windows / Docker Compose (FastAPI + React Vite)  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)  
**Audit Policy:** Strict verification against source code and runtime behavior. No source code modifications applied in this phase.

---

## 1. Executive Summary & Readiness Assessment

VeriCite is a Neuro-Symbolic system designed to detect fabricated, mismatched, or out-of-context academic citations in student research papers and theses. The core concept integrates:
1. **Symbolic Parsing & Mapping:** Extracting in-text citations and reference entries using PyMuPDF and regex heuristics, and pairing them via bipartite matching.
2. **Academic Provider Verification:** Confirming publication existence and bibliographic metadata through CrossRef, Semantic Scholar, and OpenAlex.
3. **Neural Semantic Verification:** Running Sentence-Transformers embedders and Cross-Encoder NLI models to verify contextual citation claims against source abstracts.
4. **Deterministic Decision Engine:** Applying prioritized symbolic rules to classify citations (`VERIFIED`, `SUSPICIOUS`, `HALLUCINATED`, `UNVERIFIED`).

### Overall System Readiness: **PROTOTYPE / DEMO GRADE (Not Production Ready)**

While the algorithmic components (parsing, fuzzy matching, and decision logic) demonstrate high precision and pass 137 unit tests, the system cannot be deployed to production in its current state due to architectural and structural limitations:

| Domain | Readiness Status | Key Verified Findings |
| :--- | :---: | :--- |
| **Data Persistence** | 🔴 Critical Defect | Documents & reports reside only in RAM (`deps.py:31-34`). Database models are empty (`0 bytes`). All data lost on restart. [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)] |
| **Network Throughput** | 🔴 Critical Defect | Unauthenticated S2 calls hit 1 req/s rate limits with 15s backoff loops. Analysis takes 2–4 minutes. [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)] |
| **Frontend/Backend Contract** | 🟡 High Defect | Frontend calls `GET /documents/{id}` which does not exist in backend (returns 404/405). [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)] |
| **User Experience (Progress)**| 🟡 High Defect | Real upload ignores progress callback; UI freezes at 15% for minutes. [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)] |
| **UI Aesthetics / Layout** | 🟡 High Defect | `IntegrityRing` SVG text severely overflows when rendered at `size={44}` in document cards. [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)] |
| **Security & Auth** | 🟡 Demo Grade | Auth endpoints are hardcoded demo mocks (`_DEMO_USER`). APIs are completely public. [[FIND-09](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-09)] |
| **Algorithmic Core** | 🟢 Solid | PyMuPDF extraction (98ms), regex parsers, and decision engine pass all test suites. |

---

## 2. Verified System Architecture

```mermaid
graph TD
    subgraph Frontend["Frontend Layer (React 18 + Vite)"]
        UI_Doc["Documents.tsx (Grid/List)"]
        UI_Rep["AnalysisReport.tsx"]
        UI_Dash["Dashboard.tsx"]
        API_Client["services/api.ts (USE_MOCK toggle)"]
    end

    subgraph Backend_API["FastAPI Web Layer"]
        Upload_EP["POST /api/v1/documents/upload"]
        Doc_EP["GET /api/v1/documents"]
        Rep_EP["GET /api/v1/reports/{id}"]
        Diag_EP["GET /api/v1/health/pipeline"]
        Health_EP["GET /health (Shallow)"]
        Mem_Store["In-Memory Stores (_report_store, _document_list)"]
    end

    subgraph Pipeline["Neuro-Symbolic Pipeline (pipeline_service.py)"]
        Stage1["Stage 1: PDFExtractor & Parsers (PyMuPDF)"]
        Stage2["Stage 2: VerificationService (Cascading Lookup)"]
        Stage3["Stage 3: SimilarityChecker & NLIChecker (torch/hf)"]
        Stage4["Stage 4: DecisionEngine (Symbolic Rules)"]
    end

    subgraph Data_Layer["Data & Caching"]
        DB_Cache[("SQLite api_cache.db (api_cache table ONLY)")]
        DB_Models["db/models/ (EMPTY 0-byte files)"]
    end

    subgraph Providers["External Academic APIs (Sequential Sync)"]
        CR["CrossRef REST API (5 req/s)"]
        S2["Semantic Scholar API (1 req/s public limit)"]
        OA["OpenAlex Works API (Polite mailto unconfigured)"]
    end

    UI_Doc -->|HTTP POST (Blocks)| Upload_EP
    Upload_EP --> Pipeline
    Pipeline --> Stage1 --> Stage2 --> Stage3 --> Stage4
    Stage2 <--> DB_Cache
    Stage2 -->|Short-circuiting Cascade| CR
    CR -.->|Fallback on miss| S2
    S2 -.->|Fallback on miss| OA
    Stage4 --> Upload_EP
    Upload_EP -->|Insert in RAM| Mem_Store
    Doc_EP -->|Read from RAM| Mem_Store
    Rep_EP -->|Read from RAM| Mem_Store
```

---

## 3. Runtime Verification & Flow Analysis

### 3.1 Document Ingestion Flow (`upload_and_analyze`)
1. **File Upload:** The client uploads a PDF via `POST /api/v1/documents/upload`.
2. **Input Validation:** In [upload.py:110-120](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py#L110-L120), the backend checks `filename.endswith(".pdf")`. It reads the entire payload into RAM (`await file.read()`) without an explicit file size check [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)]. However, exceptions are trapped in `try...except Exception` and returned as HTTP 500 JSON, refuting claims of an unhandled crash.
3. **Extraction:** PyMuPDF extracts text and bibliography in under 100ms.
4. **Cascading Verification:** For each reference:
   - Queries `api_cache.db`. If cached and matched, returns immediately.
   - If not cached, queries CrossRef. If CrossRef returns a candidate and `tm.is_match == True` ([verification_service.py:293-303](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py#L293-L303)), **it returns immediately and short-circuits**.
   - If CrossRef misses or fails match threshold ($\ge 0.85$), it falls back to Semantic Scholar, then OpenAlex.
   - If a reference is fabricated, it queries all 3 providers sequentially, incurring 429 backoff delays on Semantic Scholar (3s + 4s + 8s = 15s) [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)].
5. **Neuro-Semantic Verification:** On cold start, model loading takes ~52.4 seconds [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)]. Once loaded, inference takes <40ms.
6. **Persistence:** The final report is saved to `_report_store[id]` and `_document_list` in volatile memory [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]. No relational records are written to SQLite.

---

## 4. Priority Ranked Defect Overview

| Priority | Finding ID | Title | Verified Impact | Root Cause & Location |
| :---: | :--- | :--- | :--- | :--- |
| **P0** | **FIND-01** | Missing Document & Report Database Persistence | Complete loss of documents and audit history upon server/container restart. | Models in `backend/app/db/models/` are 0-byte empty files. Storage is in `deps.py:31-34` RAM dicts. |
| **P0** | **FIND-02** | Semantic Scholar 1 req/s Public Rate Limit Storms | Multi-minute latency (15s backoff per failed query) whenever fallback queries S2 unauthenticated. | `semantic_scholar.py:91-130` retries at 3s, 4s, 8s without client-side request pacing. |
| **P0** | **FIND-03** | Missing OpenAlex Polite Mailto Configuration | OpenAlex queries share throttled public IP pool rather than dedicated 10 req/s polite pool. | `config.py:31` defaults `OPENALEX_MAILTO` to empty string `""`. |
| **P1** | **FIND-04** | API Contract Mismatch on `GET /documents/{id}` | Calling `api.getDocument(id)` in non-mock mode returns HTTP 404/405. | `frontend/src/services/api.ts:90` calls `/documents/${id}`, but `analysis.py:27` only defines `/documents`. |
| **P1** | **FIND-05** | Upload Progress Callback Stalls in Real Mode | Upload progress modal sits frozen at 15% for up to 3.5 minutes. | `api.ts:161-169` bypasses `onStepChange` in real backend mode. |
| **P1** | **FIND-06** | IntegrityRing SVG Text Overflow at `size={44}` | Scores and "SCORE" label spill outside circle in document card grid. | `IntegrityRing.tsx:80-88` hardcodes unscaled `text-2xl` inside 36px inner diameter. |
| **P1** | **FIND-07** | Sequential Execution & Unused Concurrency Setting | Latency scales linearly with unresolved reference count. | `pipeline_service.py:178` loops synchronously; `MAX_CONCURRENT_API_CALLS` unused. |
| **P1** | **FIND-08** | Cold Start ML Model Initialization in HTTP Worker | First upload request stalls for ~52.4 seconds while models load. | `embedder.py` and `nli_checker.py` load lazily; `main.py` lifespan startup is empty. |
| **P2** | **FIND-09** | Mock Authentication & Lack of API Authorization | Unauthenticated public endpoints; no data tenancy or user separation. | `analysis.py:95-153` stubs auth with `_DEMO_USER` ("Vo Hoang Phong") for demo. |
| **P2** | **FIND-10** | Mock Mode Upload Disappearance | Uploaded essays vanish on document list refresh in mock mode. | `api.ts:150-159` returns transient object without pushing to `mockDocuments`. |
| **P2** | **FIND-11** | Hardcoded User Greeting in Dashboard Shell | UI always greets "Vo" regardless of active session. | `Dashboard.tsx:74` references `mockCurrentUser.name` directly. |
| **P2** | **FIND-12** | Unbounded Ingestion Memory Consumption | Uploading massive files exhausts memory before validation. | `upload.py:118` reads entire payload with `await file.read()`. |
| **P2** | **FIND-13** | CrossRef False Positive Hits on Fake Titles | Fabricated papers risk false confirmation if threshold $< 0.85$. | `crossref_client.py:245` BM25 returns partial keyword hits (~0.51 score). |
| **P2** | **FIND-14** | Decision Rule Priority Masks Backward Orphans | Uncited references with year typos labeled only as `METADATA_MISMATCH`. | `rules.py:214` evaluates Rule 04 (Metadata) before Rule 06 (Orphan). |
| **P2** | **FIND-19** | Shallow Docker Healthcheck vs Pipeline Readiness | Container reports healthy even if ML/pipeline dependencies fail. | `docker-compose.yml:25` checks `/health` instead of `/api/v1/health/pipeline`. |

---

## 5. Clarified & Refuted Findings

During this audit, previous claims in earlier documentation were verified against the active source code, resulting in the following critical clarifications and refutations:

### 1. Refuted: "Server-Side Request Forgery (SSRF) Risk" [[FIND-15](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-15)]
- **Previous Claim:** Uploaded papers could trigger SSRF by supplying internal IP addresses (`127.0.0.1`, `169.254.169.254`) in citation DOIs or URLs.
- **Codebase Verification:** Outgoing HTTP calls in [crossref_client.py:92](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/crossref_client.py#L92), [semantic_scholar.py:91](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/semantic_scholar.py#L91), and [openalex_client.py:89](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/openalex_client.py#L89) execute requests strictly against hardcoded base URLs:
  - `https://api.crossref.org/works/{doi}`
  - `https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}`
  - `https://api.openalex.org/works/doi:{doi}`
- **Conclusion:** **REFUTED.** The application never executes HTTP requests against arbitrary hostnames or user-provided URLs.

### 2. Refuted: "Database Subsystem has 0% Test Coverage" [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)]
- **Previous Claim:** The database layer has 0 tests and 0% test coverage.
- **Codebase Verification:** [backend/tests/test_validator.py:82-175](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_validator.py#L82-L175) contains `TestCacheManager` with 10 comprehensive unit tests covering SQLite initialization, cache hits/misses, "not found" negative caching, overwrites, clearing, corrupted JSON handling, and multi-thread safety.
- **Conclusion:** **REFUTED / CLARIFIED.** The SQLite `api_cache` component has solid test coverage. The 0% test coverage applies strictly to business entity persistence (`documents`, `citations`, `reports`), which has not been implemented.

### 3. Refuted: "Non-PDF File Upload Causes Unhandled Server Crash" [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)]
- **Previous Claim:** Uploading a renamed binary crashes PyMuPDF and causes an unhandled server exception.
- **Codebase Verification:** In [upload.py:140-156](file:///c:/Project/DACNTT/veri-cite/backend/app/api/v1/endpoints/upload.py#L140-L156), all pipeline processing is enclosed in a `try...except Exception as e` block that logs full tracebacks and raises an `HTTPException(status_code=500, detail={"error": ..., "hint": ...})`.
- **Conclusion:** **CLARIFIED.** While input validation lacks magic byte headers (`%PDF-`) and file size limits, the error is handled gracefully with structured HTTP 500 JSON, not an unhandled process termination.

### 4. Unverified: "Uvicorn Worker Hot-Reload Triggered by SQLite Writes" [[FIND-17](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-17)]
- **Previous Claim:** Writing to `backend/data/api_cache.db` causes Uvicorn's file watcher to restart the worker and wipe in-memory state.
- **Codebase Verification:** In [backend/Dockerfile:31](file:///c:/Project/DACNTT/veri-cite/backend/Dockerfile#L31), Uvicorn runs with `--reload --reload-dir backend`. By default, Uvicorn's watchfiles module applies ignore filters. This reload behavior could not be reproduced under current execution.
- **Conclusion:** **UNVERIFIED.** Marked as a theoretical development concern rather than an empirical defect.

### 5. Unverified / Unreproducible: "Benchmark Evaluation Claims (100% F1, 44ms/file)" [[FIND-18](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-18)]
- **Previous Claim:** `benchmarks/reports/evaluation_report.md` asserts 100% Accuracy and 100% F1 across 45 test files with 44.4ms average latency per file.
- **Codebase Verification:** [benchmarks/evaluate.py](file:///c:/Project/DACNTT/veri-cite/benchmarks/evaluate.py) is an empty **0-byte file**. Furthermore, [benchmarks/reports/evaluation_results.csv](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/evaluation_results.csv) only records Stage 1 parser extraction times (which sum to ~2.0s), not end-to-end verification.
- **Conclusion:** **UNVERIFIED.** The 100% evaluation metrics cannot be reproduced from existing codebase artifacts and must not be presented as confirmed experimental findings.

---

## 6. Strategic Recommendations

1. **Immediate Stabilization (P0):**
   - Implement real relational persistence for `documents`, `citations`, and `reports` in SQLite.
   - Configure a valid default email for `OPENALEX_MAILTO`.
   - Add a token-bucket rate limiter to `SemanticScholarClient` and prioritize CrossRef/OpenAlex over S2.
2. **Contract & Interface Alignment (P1):**
   - Align frontend `getDocument(id)` and backend routing.
   - Replace blocking upload with asynchronous background processing and polling/WebSocket progress streaming.
   - Fix `IntegrityRing` typography scaling to eliminate visual overflow on compact containers.
3. **Operational Hardening (P2):**
   - Pre-warm `sentence-transformers` and `cross-encoder` models in FastAPI lifespan startup.
   - Enforce `%PDF-` magic byte check and 50MB file size limits on upload.
   - Clarify prototype demo authentication and plan production JWT user authentication.
