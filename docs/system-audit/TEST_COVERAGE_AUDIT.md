# VeriCite Test Coverage & Quality Audit

**Test Runner:** pytest 9.1.1, pluggy 1.6.0, Python 3.13.7 (Win32)  
**Total Tests Collected:** 137  
**Test Execution Time:** 16.80 seconds  
**Overall Backend Unit Status:** **137 Passed, 0 Failed, 3 Warnings (100% Pass Rate)**  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Test Suite Inventory

| Test Module | Test Count | Status | Execution Time | Scope & Verification Coverage |
| :--- | :---: | :---: | :---: | :--- |
| `backend/tests/test_decision_engine.py` | 15 | **PASS** | 0.85s | Decision inputs, rule evaluation, score deductions, breakdown serialization. |
| `backend/tests/test_intext_mapper.py` | 41 | **PASS** | 1.12s | IEEE / APA regex parsing, in-text claims, bipartite graph mapping, ghost & orphan detection. |
| `backend/tests/test_neuro.py` | 26 | **PASS** | 9.45s | TextEmbedder cosine similarity, NLIChecker entailment/contradiction, real model integration. |
| `backend/tests/test_parser.py` | 12 | **PASS** | 0.42s | Reference list parsing, author initial extraction, publication year heuristics. |
| `backend/tests/test_pipeline.py` | 2 | **PASS** | 1.15s | End-to-end synthetic pipeline integration, report synthesis. |
| `backend/tests/test_validator.py` | 41 | **PASS** | 3.81s | RapidFuzz title/author matching, CacheManager operations (10 tests), mock API client lookups. |
| **TOTAL BACKEND UNIT SUITE** | **137** | **PASS** | **16.80s** | **High coverage of core algorithmic modules.** |

---

## 2. Test Warnings & Deprecations

The test suite emits 3 warnings:
1. `backend/tests/test_neuro.py: Class-scoped fixture defined as instance method is deprecated.`  
   *Fix:* Add `@classmethod` decorator to fixture method in test class.
2. `backend/app/modules/neuro_checker/embedder.py:81: FutureWarning: The get_sentence_embedding_dimension method has been renamed to get_embedding_dimension.`  
   *Fix:* Update method call in `embedder.py`.
3. `PytestUnknownMarkWarning: Unknown pytest.mark.slow`: Custom mark `@pytest.mark.slow` is not registered in `pytest.ini`.

---

## 3. Coverage Analysis & Boundary Gaps

### Clarification on Database Test Coverage [[FIND-16](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-16)]
Earlier documentation mistakenly asserted that the "entire database layer has 0% test coverage". Forensic code inspection refutes this generalization:
- In [backend/tests/test_validator.py:82-175](file:///c:/Project/DACNTT/veri-cite/backend/tests/test_validator.py#L82-L175), `TestCacheManager` contains **10 comprehensive unit tests** exercising `CacheManager` methods:
  - `test_set_and_get_hit`: Verifies cache hit on valid DOI.
  - `test_get_miss`: Verifies miss on unknown query.
  - `test_cache_not_found`: Verifies negative caching ("not found" entries).
  - `test_cache_overwrite`: Verifies idempotency and key overwrites.
  - `test_clear_all` & `test_clear_expired`: Verifies TTL and manual cache purging.
  - `test_stats`: Verifies hit/miss metric tracking.
  - `test_corrupted_json_handled_gracefully`: Verifies error handling on payload corruption.
  - `test_thread_safety`: Verifies connection-per-thread behavior.
- **The True Persistence Gap:** 0% test coverage applies strictly to **business entity persistence** (`documents`, `citations`, `reports`), which are completely missing from the database layer and stored solely in volatile RAM [[FIND-01](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-01)].

```mermaid
pie title Codebase Test Coverage Distribution
    "Core Algorithms & NLP (Verified Unit Tests)" : 55
    "SQLite CacheManager (Verified Unit Tests)" : 10
    "Untested API Endpoints (0% Coverage)" : 15
    "Untested Business Persistence (Unimplemented)" : 10
    "Untested Frontend Components (0% Coverage)" : 10
```

### Gap 1: API Presentation Layer (0% Coverage)
- **Untested Endpoints:**
  - `POST /api/v1/documents/upload`: No integration tests for valid PDF, empty PDF, corrupt PDF, or oversized payload [[FIND-12](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-12)].
  - `GET /api/v1/documents`: No tests for empty list, sorting, or pagination.
  - `GET /api/v1/reports/{id}`: No tests for 404 handling or ID resolution.
  - `PUT /api/v1/settings`: No validation tests for out-of-range thresholds.
  - `GET /health` vs `GET /api/v1/health/pipeline`: No automated verification of health probes [[FIND-19](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-19)].

### Gap 2: Provider Resilience & Fault Injection (Low Coverage)
- Tests in `test_validator.py` primarily test happy-path mocks.
- Missing failure scenarios:
  - Semantic Scholar HTTP 429 exponential backoff recovery [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)].
  - OpenAlex HTTP 503 / 504 timeouts.
  - Network disconnection propagation to `UNVERIFIED` status.

### Gap 3: Frontend UI & E2E Workflows (0% Coverage)
- All files under `frontend/src/` have zero automated tests.
- Missing automated verification:
  - Visual regression testing for `IntegrityRing` at `size={44}` [[FIND-06](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-06)].
  - Contract validation for `api.getDocument(id)` [[FIND-04](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-04)].
  - End-to-end user journey: PDF Upload $\to$ Progress Modal $\to$ Report View $\to$ Documents List.

---

## 4. Target Test Strategy for Refactor Phase

| Layer | Target Tooling | Target Coverage | Key Test Scenarios |
| :--- | :--- | :---: | :--- |
| **API Endpoints** | `pytest` + `httpx.AsyncClient` | 90% | Ingestion validation, error JSON schema, status polling, settings mutation. |
| **Relational DB** | `pytest` + SQLite in-memory | 95% | CRUD for Document, Citation, AnalysisRun; transactional rollback; foreign keys. |
| **Provider Mocks** | `respx` / `unittest.mock` | 90% | 429 throttling, backoff recovery, 503 gateway outages, polite-pool header assertions. |
| **Frontend Unit** | `vitest` + React Testing Library | 80% | `IntegrityRing` typography scaling, badge colors, search and tab filtering. |
| **End-to-End** | `@playwright/test` | 100% Core Flows | Upload PDF $\to$ Progress Bar $\to$ Report Drawer $\to$ Reload $\to$ Verify Persistence. |
