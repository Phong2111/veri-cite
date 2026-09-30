# VeriCite Performance Audit & Latency Profile

**Benchmark Environment:** Windows 11, Intel Core i7 / 16GB RAM, Python 3.13 (.venv)  
**Test Subject:** `dev_support/52300002_52300012_52300286.pdf` (61 pages, 86,602 characters body text, 7 references)  
**Methodology:** High-resolution timers (`time.perf_counter()`), isolated network trace, and cold/warm model profiling.  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Latency Breakdown Table

The table below reflects empirical measurements collected on the real student PDF test case using the forensic profiler harness.

> **Methodological Note on Academic APIs:** In the standalone forensic profiler, all 3 providers were queried for each reference to measure individual provider baseline response times and rate-limiting behavior under unauthenticated conditions. In the production pipeline ([verification_service.py:293-303](file:///c:/Project/DACNTT/veri-cite/backend/app/modules/validator/verification_service.py#L293-L303)), the service short-circuits when CrossRef returns a match ($\ge 0.85$). However, when citations are fabricated or fail CrossRef, the service falls through the entire cascade, encountering the full latency below [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02), [FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)].

| Stage | Calls | Time (s) | % of Total Time | Bottleneck Status | Primary Cause / Recommendation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **1. PDF Text Extraction** | 1 | 0.098s | 0.04% | Optimal | PyMuPDF C-bindings extract 61 pages in under 100ms. |
| **2. Reference List Parsing** | 1 | 0.001s | <0.01% | Optimal | Regex parsing extracts 7 bibliography entries in 1ms. |
| **3. In-Text Citation Parsing**| 1 | 0.000s | <0.01% | Optimal | Scanning 86k characters takes <1ms. |
| **4. Citation Mapping** | 1 | 0.000s | <0.01% | Optimal | In-memory bipartite mapping takes <1ms. |
| **5. CrossRef Provider** | 7 | 10.63s | 4.63% | Normal | Fast REST API (~1.52s/call); 6/7 exact hits. |
| **6. Semantic Scholar Provider**| 7 | 115.57s | 50.38% | **CRITICAL** | Strict 1 req/s public limit triggers 429 backoffs (3s+4s+8s) [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)]. |
| **7. OpenAlex Provider** | 7 | 92.07s | 40.13% | **CRITICAL** | Unconfigured `OPENALEX_MAILTO` triggers throttled burst pool [[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)]. |
| **8. Fuzzy Metadata Matcher** | 7 | 0.008s | <0.01% | Optimal | RapidFuzz compares 7 metadata tuples in 8ms. |
| **9. Embedder Cold Load** | 1 | 21.16s | N/A (Cold) | **HIGH** | PyTorch model loaded lazily during HTTP request [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)]. |
| **10. Embedder Inference** | 5 | 0.083s | 0.04% | Optimal | 16.64ms per sentence inference on CPU. |
| **11. NLI Model Cold Load** | 1 | 31.24s | N/A (Cold) | **HIGH** | CrossEncoder model loaded lazily during HTTP request [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)]. |
| **12. NLI Model Inference** | 3 | 0.063s | 0.03% | Optimal | 21.17ms per pair inference on CPU. |
| **13. Decision Engine** | 7 | 0.001s | <0.01% | Optimal | 7 rule evaluations in 1ms. |
| **14. Database Persistence** | 0 | 0.000s | 0.00% | **DEFECT** | Zero DB writes occurred (models empty, in-memory only) [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)]. |
| **15. API Serialization** | 1 | 0.005s | <0.01% | Optimal | Pydantic model serialization takes 5ms. |
| **TOTAL (Worst-Case Cascade)**| — | **229.40s** | **100.0%** | **SEVERE** | **Over 3.8 minutes total execution time.** |
| **TOTAL (Cold Pipeline)** | — | **281.80s** | — | **UNACCEPTABLE** | **Over 4.6 minutes when loading models on first request.** |

---

## 2. Bottleneck Analysis

### Bottleneck 1: Unauthenticated Semantic Scholar Rate Limit Lockouts (50.4% of runtime) [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)]
- **Observed Behavior:** Without an API key, Semantic Scholar limits clients to 1 request per second globally per IP. When requests arrive in rapid succession during reference verification, S2 responds with HTTP 429.
- **Measured Cost:** 115.57 seconds across 7 references (~16.5 seconds per reference).
- **Mechanism:** The exponential backoff strategy sleeps for 3s, then 4s, then 8s (= 15s delay per query).
- **Impact:** Semantic Scholar accounts for over half the total runtime while returning only 2 hits out of 7 requests on this dataset.

### Bottleneck 2: OpenAlex Missing Polite Mailto Configuration [[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)]
- **Observed Behavior:** In `config.py:31`, `OPENALEX_MAILTO` defaults to `""`.
- **Measured Cost:** 92.07 seconds across 7 references.
- **Mechanism:** Without a valid mailto parameter, requests cannot enter OpenAlex's fast "polite pool" (10 req/s, 100k requests/day) and are throttled under burst queries.

### Bottleneck 3: Synchronous ML Model Cold Loading (52.4s on first request) [[FIND-08](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-08)]
- **Observed Behavior:** `sentence-transformers/all-MiniLM-L6-v2` and `cross-encoder/nli-MiniLM2-L6-H768` weights are instantiated in RAM only when the first essay upload executes.
- **Measured Cost:** 21.16s for the embedder + 31.24s for the NLI cross-encoder.
- **Root Cause:** Empty FastAPI `lifespan` hook in `main.py`.
- **Impact:** The first user uploading a paper experiences a 52-second freeze before any analysis begins, risking HTTP 504 gateway timeouts.

### Bottleneck 4: Sequential Network Execution & Unused Concurrency Setting [[FIND-07](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-07)]
- **Observed Behavior:** Network queries are processed in synchronous `for` loops inside thread locks.
- **Setting Status:** `MAX_CONCURRENT_API_CALLS = 3` in `config.py:23` is never referenced in code.
- **Impact:** For essays containing hallucinated citations or citations requiring fallback, latency scales linearly with reference count ($O(N)$).

---

## 3. Target Performance Architecture (Future Proposal)

To achieve sub-10-second analysis for an essay with 15–20 references, the refactored architecture must decouple network I/O, apply intelligent provider routing, and pre-warm computational models.

```mermaid
graph TD
    subgraph Client["Client (Browser)"]
        UI["Upload PDF"]
        Poll["Poll /api/v1/jobs/{id}"]
    end

    subgraph API["FastAPI Web Server"]
        EP["POST /upload → Enqueue Job"]
        Lifespan["Startup Lifespan: Pre-warm PyTorch Models"]
    end

    subgraph Worker["Background Async Worker (BackgroundTasks / Celery)"]
        Extr["PyMuPDF Extract (<100ms)"]
        Parse["Parse References (<5ms)"]
        CacheCheck["Check SQLite Cache (Indexed SHA-256)"]
        
        subgraph Concurrency["Controlled Async Provider Engine"]
            QP["Query Planner"]
            CR_Task["CrossRef (Async, 5 req/s)"]
            OA_Task["OpenAlex (Async + Polite mailto, 10 req/s)"]
            S2_Task["Semantic Scholar (Conditional / Fallback ONLY)"]
        end

        Neuro["Batch Sentence-Transformers Inference (<50ms)"]
        DE["Decision Engine Evaluation (<5ms)"]
        DB_Write["Transactional DB Insert (<10ms)"]
    end

    UI --> EP
    Lifespan --> Neuro
    EP -->|Job ID| Client
    Client --> Poll
    EP --> Extr --> Parse --> CacheCheck
    CacheCheck --> QP
    QP --> CR_Task
    QP --> OA_Task
    CR_Task -.->|If not found| S2_Task
    CR_Task --> Neuro
    OA_Task --> Neuro
```
