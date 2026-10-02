# VeriCite Major Refactor Plan (Target Architectural Proposal)

> [!IMPORTANT]
> **Document Purpose:** This document is an **architectural proposal and implementation blueprint** for future refactoring phases. For verified current-state findings and recently resolved issues, see [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md) and [FULL_SYSTEM_AUDIT.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FULL_SYSTEM_AUDIT.md).

**Status:** Target Proposal (Updated with Completed Phase 1 Milestones).  
**Document Version:** 2.2  
**Target Release:** VeriCite 2.0  
**Author:** Senior Architecture & Engineering Review Board  

---

## 1. Architectural Goals & Progress Tracking

1. **Persistent State of Truth [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01) - COMPLETED ✅]:** Transitioned from volatile in-memory storage to a durable SQLite database (`documents.db`) via `DocumentStore` inside Docker named volume `vericite_data`.
2. **Sub-10-Second Analysis Latency [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02), [FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07) - OPEN]:** Reduce analysis latency for standard essays from >220 seconds to **under 10 seconds** through non-blocking asynchronous provider calls, intelligent caching, controlled concurrency, and polite rate-limit pacing.
3. **Decoupled Asynchronous Processing [[FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05) - OPEN]:** Eliminate synchronous HTTP blocking during essay uploads by adopting a background task queue with job progress tracking (`UPLOADED` $\to$ `PROCESSING` $\to$ `COMPLETED` $\to$ `FAILED`).
4. **Resilient Multi-Provider Data Layer [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02), [FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03) - IN PROGRESS]:** Formalize provider abstractions with polite rate limiting, token bucket controls, and expanded coverage incorporating arXiv and DataCite.
5. **Contract & UI Integrity [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04), [FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06), [FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10), [FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11) - COMPLETED ✅]:** Implemented `GET /documents/{document_id}`, dynamically scaled `IntegrityRing` typography, persisted mock uploads, and connected dynamic user session greeting.
6. **Comprehensive Automated Test Suite [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16) - BACKEND COMPLETED ✅]:** Implemented `backend/tests/test_api.py` with 30 integration tests; all 167 backend tests pass. Frontend testing (Playwright/Vitest) remains to be implemented.

---

## 2. Target Architecture Overview

```mermaid
graph TD
    subgraph Client["Presentation Layer (React 18 + Vite)"]
        UI_Upload["Upload Zone"]
        UI_Progress["Progress Modal (SSE / Polling)"]
        UI_Docs["Documents View (Persisted in documents.db)"]
        UI_Report["Report View & Drawer"]
    end

    subgraph API_GW["FastAPI Service Layer"]
        EP_Upload["POST /api/v1/documents/upload"]
        EP_Jobs["GET /api/v1/jobs/{id}"]
        EP_Docs["GET /api/v1/documents"]
        EP_DocItem["GET /api/v1/documents/{document_id}"]
        EP_Reports["GET /api/v1/reports/{id}"]
        Lifespan["FastAPI Lifespan (Pre-warms ML Models) [DONE]"]
    end

    subgraph Job_Queue["Async Task Queue (BackgroundTasks / Celery)"]
        Worker["Analysis Pipeline Worker"]
    end

    subgraph Core_Pipeline["VeriCite Core Engine"]
        Parser["Symbolic Parser (PyMuPDF + Regex)"]
        QP["Query Planner"]
        Aggregator["Provider Aggregator (Async Concurrency)"]
        Fuzzy["Fuzzy Matcher (RapidFuzz)"]
        Neuro["Neural Embedder & NLI Checker (Pre-warmed in RAM) [DONE]"]
        Decision["Decision Engine (Multi-Label Rules)"]
    end

    subgraph Storage["Persistent Storage Layer (Named Volume: vericite_data) [DONE]"]
        DB_Store[("SQLite documents.db (documents & reports tables) [DONE]")]
        DB_Cache[("SQLite api_cache.db (api_cache table) [DONE]")]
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
    Decision --> DB_Store
    Worker -->|Update progress| EP_Jobs
    UI_Progress -->|Poll / Stream events| EP_Jobs
    UI_Docs -->|Read persisted items| EP_Docs
    UI_Report -->|Read report| EP_Reports
```

---

## 3. Provider Subsystem Refactoring (Targeting FIND-02, FIND-03, FIND-07)

### 3.1 Token Bucket Rate Limiter Specification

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

### 3.2 Target Query Routing Logic
1. **CrossRef First:** Query CrossRef via async HTTP. If candidate found with fuzzy score $\ge 0.85$, accept and short-circuit.
2. **OpenAlex Second:** If CrossRef misses or fails match, query OpenAlex using registered mailto headers (`User-Agent: VeriCite/2.0 (mailto:...)`).
3. **Semantic Scholar Fallback Only:** Query S2 only if both CrossRef and OpenAlex fail to locate the work, governed by a 0.9 req/s token bucket.

---

## 4. Implementation Roadmap & Current Progress

| Milestone | Scope & Deliverables | Status | Addressed Findings |
| :--- | :--- | :---: | :--- |
| **Milestone 1: Database & Entity Persistence** | • Implement `DocumentStore` with `documents` and `reports` SQLite tables<br>• Replace volatile in-memory stores in `deps.py`<br>• Mount Docker volume `vericite_data`<br>• Add `GET /documents/{document_id}` REST route | **COMPLETED ✅** | [FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)<br>[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04) |
| **Milestone 2: UI Scaling & Mock State** | • Scale `IntegrityRing` typography dynamically; hide subtitle at `size < 60`<br>• Persist mock upload in `mockDocuments` and `mockReports`<br>• Wire dynamic user session greeting from `api.getCurrentUser()` | **COMPLETED ✅** | [FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)<br>[FIND-10](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-10)<br>[FIND-11](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-11) |
| **Milestone 3: Ingestion Security & Pre-Warming** | • Pre-warm ML models in FastAPI lifespan startup hook<br>• Enforce Content-Length check, 50MB ceiling, and `%PDF-` magic-bytes check<br>• Add 30 API integration tests in `test_api.py` (167 total passing) | **COMPLETED ✅** | [FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)<br>[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)<br>[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16) |
| **Milestone 4: Async Provider Engine & Polite Pool** | • Implement `TokenBucketRateLimiter` for Semantic Scholar (0.9 req/s)<br>• Convert provider clients to `httpx.AsyncClient` with semaphore concurrency<br>• Pass default polite mailto for OpenAlex | **OPEN (P0)** | [FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)<br>[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)<br>[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07) |
| **Milestone 5: Decoupled Jobs & Progress Streaming** | • Non-blocking `POST /documents/upload` returning `job_id`<br>• Polling/SSE endpoint `GET /jobs/{id}` streaming pipeline stage transitions<br>• Wire frontend progress modal to real backend events (eliminating 15% freeze) | **OPEN (P1)** | [FIND-05](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-05) |
| **Milestone 6: Production Auth & Multi-Tenancy** | • Transition from `_DEMO_USER` stub to JWT-based user authentication<br>• Scope `DocumentStore` queries by authenticated `user_id` | **ROADMAP (P2)** | [FIND-09](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-09) |
| **Milestone 7: Decision Engine Multi-Tagging** | • Support composite citation flags (both orphan and metadata mismatch)<br>• Retain strict $\ge 0.85$ CrossRef title match threshold | **ROADMAP (P2)** | [FIND-13](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-13)<br>[FIND-14](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-14) |
| **Milestone 8: Frontend Automated Testing** | • Vitest component unit tests for UI elements and theme states<br>• Playwright cross-browser E2E suite covering upload-to-report lifecycle | **ROADMAP (P2)** | Test Coverage |
