# VeriCite Major Refactor Plan (Target Architectural Proposal)

> [!IMPORTANT]
> **Document Purpose:** This document is an **architectural proposal and implementation blueprint** for future refactoring phases. It does not reflect verified current-state behavior. For verified current-state findings, see [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md) and [FULL_SYSTEM_AUDIT.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FULL_SYSTEM_AUDIT.md).

**Status:** Target Proposal Only (No source code modifications applied).  
**Document Version:** 2.0  
**Target Release:** VeriCite 2.0  
**Author:** Senior Architecture & Engineering Review Board  

---

## 1. Architectural Goals

1. **Persistent State of Truth [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]:** Transition from volatile in-memory storage to a durable SQLite relational database for all documents, citations, and analysis reports. Ensure zero data loss on browser refresh, backend restart, or container redeployment.
2. **Sub-10-Second Analysis Latency [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02), [FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)]:** Reduce total analysis latency for standard essays (10–20 references) from >220 seconds to **under 10 seconds** through non-blocking asynchronous provider calls, intelligent caching, controlled concurrency, and model pre-warming.
3. **Decoupled Asynchronous Processing [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05)]:** Eliminate synchronous HTTP blocking during essay uploads by adopting a background task queue with job progress tracking (`UPLOADED` $\to$ `PROCESSING` $\to$ `COMPLETED` $\to$ `FAILED`).
4. **Resilient Multi-Provider Data Layer [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02), [FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)]:** Formalize provider abstractions with polite rate limiting, token bucket controls, and expanded coverage incorporating arXiv and DataCite.
5. **Contract & UI Integrity [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04), [FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)]:** Align REST contracts (`GET /documents/{id}`), resolve `IntegrityRing` layout overflow across all viewports and scores, and connect real user auth sessions.
6. **Comprehensive Automated Test Suite [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)]:** Attain >90% automated test coverage across API endpoints, relational persistence, provider mocks, and frontend workflows using Pytest and Playwright.

---

## 2. Target Architecture Overview

```mermaid
graph TD
    subgraph Client["Presentation Layer (React 18 + Vite)"]
        UI_Upload["Upload Zone"]
        UI_Progress["Progress Modal (SSE / Polling)"]
        UI_Docs["Documents View (Persisted)"]
        UI_Report["Report View & Drawer"]
    end

    subgraph API_GW["FastAPI Service Layer"]
        EP_Upload["POST /api/v1/documents/upload"]
        EP_Jobs["GET /api/v1/jobs/{id}"]
        EP_Docs["GET /api/v1/documents"]
        EP_DocItem["GET /api/v1/documents/{id}"]
        EP_Reports["GET /api/v1/reports/{id}"]
        Lifespan["FastAPI Lifespan (Pre-warm ML Models)"]
    end

    subgraph Job_Queue["Async Task Queue (BackgroundTasks / Celery)"]
        Worker["Analysis Pipeline Worker"]
    end

    subgraph Core_Pipeline["VeriCite Core Engine"]
        Parser["Symbolic Parser (PyMuPDF + Regex)"]
        QP["Query Planner"]
        Aggregator["Provider Aggregator (Async Concurrency)"]
        Fuzzy["Fuzzy Matcher (RapidFuzz)"]
        Neuro["Neural Embedder & NLI Checker (Pre-warmed in RAM)"]
        Decision["Decision Engine (Multi-Label Rules)"]
    end

    subgraph Storage["Relational & Cache Persistence (SQLite / Postgres)"]
        DB_Doc[("documents table")]
        DB_Cit[("citations table")]
        DB_Rep[("analysis_reports table")]
        DB_Cache[("api_cache table")]
    end

    subgraph Providers["External Academic APIs (Async Non-Blocking)"]
        CR["CrossRef API (Async, 5 req/s)"]
        OA["OpenAlex API (Async, Polite 10 req/s)"]
        S2["Semantic Scholar (Fallback, Token Bucket 0.9 req/s)"]
    end

    UI_Upload -->|POST file| EP_Upload
    EP_Upload -->|Return job_id| UI_Progress
    EP_Upload -->|Enqueue| Worker
    Worker --> Parser --> QP --> Aggregator
    Aggregator <--> DB_Cache
    Aggregator --> CR
    Aggregator --> OA
    Aggregator -.->|Fallback on miss| S2
    Aggregator --> Fuzzy --> Neuro --> Decision
    Decision --> DB_Doc & DB_Cit & DB_Rep
    Worker -->|Update progress| EP_Jobs
    UI_Progress -->|Poll / Stream events| EP_Jobs
    UI_Docs -->|Read persisted items| EP_Docs
    UI_Report -->|Read report| EP_Reports
```

---

## 3. Database Schema Proposal (Resolving FIND-01)

### 3.1 Proposed SQLite Relational Schema

```sql
-- 1. Documents Table
CREATE TABLE IF NOT EXISTS documents (
    id                TEXT PRIMARY KEY,
    filename          TEXT NOT NULL,
    file_size         TEXT NOT NULL,
    file_hash_sha256  TEXT NOT NULL,
    total_pages       INTEGER NOT NULL,
    detected_style    TEXT NOT NULL,
    status            TEXT NOT NULL CHECK(status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')),
    integrity_score   INTEGER,
    verdict           TEXT,
    error_message     TEXT,
    created_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. Citations Table
CREATE TABLE IF NOT EXISTS citations (
    id                TEXT PRIMARY KEY,
    document_id       TEXT NOT NULL,
    citation_number   INTEGER,
    marker_text       TEXT,
    raw_reference     TEXT NOT NULL,
    parsed_title      TEXT,
    parsed_authors    TEXT, -- JSON list
    parsed_year       INTEGER,
    parsed_doi        TEXT,
    verification_status TEXT NOT NULL CHECK(verification_status IN ('VERIFIED', 'SUSPICIOUS', 'HALLUCINATED', 'UNVERIFIED')),
    defect_type       TEXT,
    confidence_score  REAL NOT NULL,
    semantic_similarity REAL,
    nli_entailment    TEXT,
    created_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
);

-- 3. Analysis Reports Table
CREATE TABLE IF NOT EXISTS analysis_reports (
    id                TEXT PRIMARY KEY,
    document_id       TEXT NOT NULL UNIQUE,
    executive_summary TEXT NOT NULL,
    score_breakdown   TEXT NOT NULL, -- JSON payload
    pipeline_duration_ms INTEGER NOT NULL,
    created_at        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_documents_created ON documents(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_citations_document_id ON citations(document_id);
```

---

## 4. Provider Subsystem Refactoring (Resolving FIND-02, FIND-03, FIND-07)

### 4.1 Token Bucket Rate Limiter & Polite Headers

```python
import asyncio
import time

class TokenBucketRateLimiter:
    """Async Token Bucket Limiter for polite API consumption."""
    def __init__(self, rate_per_second: float):
        self._rate = rate_per_second
        self._capacity = 1.0
        self._tokens = 1.0
        self._last_time = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_time
            self._last_time = now
            self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)

            if self._tokens < 1.0:
                wait_time = (1.0 - self._tokens) / self._rate
                await asyncio.sleep(wait_time)
                self._tokens = 0.0
            else:
                self._tokens -= 1.0
```

### 4.2 Query Routing Logic
1. **CrossRef First:** Query CrossRef via async HTTP. If candidate found with fuzzy score $\ge 0.85$, accept and short-circuit.
2. **OpenAlex Second:** If CrossRef misses or fails match, query OpenAlex using registered mailto headers (`User-Agent: VeriCite/2.0 (mailto:...)`).
3. **Semantic Scholar Fallback Only:** Query S2 only if both CrossRef and OpenAlex fail to locate the work, governed by a 0.9 req/s token bucket.

---

## 5. Implementation Roadmap

| Phase | Milestone | Scope & Deliverables | Addressed Findings |
| :---: | :--- | :--- | :--- |
| **Phase 1** | **Database & Entity Persistence** | • Implement SQLite tables `documents`, `citations`, `analysis_reports`<br>• Replace volatile `deps.py` dicts with SQLAlchemy/SQLite repository<br>• Add `GET /documents/{id}` REST route | [FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)<br>[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04) |
| **Phase 2** | **Async Provider Engine & Polite Pool** | • Add default `OPENALEX_MAILTO` configuration<br>• Implement `TokenBucketRateLimiter` for Semantic Scholar<br>• Convert provider clients to `httpx.AsyncClient` with semaphore concurrency | [FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)<br>[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)<br>[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07) |
| **Phase 3** | **Decoupled Jobs & Progress Streaming** | • Non-blocking `POST /documents/upload` returning `job_id`<br>• Polling/SSE endpoint `GET /jobs/{id}` streaming pipeline stage transitions<br>• Wire frontend progress modal to real backend events | [FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05) |
| **Phase 4** | **Model Pre-Warming & Ingestion Security** | • Pre-warm `TextEmbedder` and `NLIChecker` in FastAPI lifespan<br>• Enforce 50MB file size ceiling and `%PDF-` magic byte validation<br>• Align Docker healthcheck to `/api/v1/health/pipeline` | [FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)<br>[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)<br>[FIND-19](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-19) |
| **Phase 5** | **UI Scaling & Frontend Polish** | • Scale `IntegrityRing` typography dynamically based on `size`<br>• Fix mock upload persistence in `mockDocuments`<br>• Wire user auth context dynamically from `/auth/me` | [FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)<br>[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10)<br>[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11) |
| **Phase 6** | **Decision Engine Multi-Tagging** | • Support composite citation flags (e.g., both orphan and metadata mismatch)<br>• Retain strict $\ge 0.85$ CrossRef title match threshold | [FIND-13](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-13)<br>[FIND-14](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-14) |
| **Phase 7** | **End-to-End Automated Testing** | • API endpoint integration tests (`pytest` + `httpx`)<br>• Relational persistence rollback tests<br>• Playwright cross-browser E2E suite | [FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16) |
