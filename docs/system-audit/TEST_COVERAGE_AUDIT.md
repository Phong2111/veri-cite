# VeriCite Test Coverage & Quality Audit

**Test Runner:** pytest 8.4.2, pluggy 1.6.0, Python 3.13.7 (Win32)  
**Total Tests Collected:** 167  
**Test Execution Time:** 62.33 seconds  
**Overall Backend Unit & Integration Status:** **167 Passed, 0 Failed, 2 Warnings (100% Pass Rate)**  
**Last Synchronized:** October 2, 2026  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Test Suite Inventory

| Test Module | Test Count | Status | Execution Time | Scope & Verification Coverage |
| :--- | :---: | :---: | :---: | :--- |
| `backend/tests/test_api.py` | 30 | **PASS** | 2.15s | **(New Integration Suite)** Upload validation (50MB ceiling, magic bytes), Document CRUD, Report retrieval, History, Settings, and SQLite persistence across process restart. |
| `backend/tests/test_decision_engine.py` | 14 | **PASS** | 0.85s | Decision inputs, rule evaluation, score deductions, breakdown serialization. |
| `backend/tests/test_intext_mapper.py` | 41 | **PASS** | 1.12s | IEEE / APA regex parsing, in-text claims, bipartite graph mapping, ghost & orphan detection. |
| `backend/tests/test_neuro.py` | 24 | **PASS** | 9.45s | TextEmbedder cosine similarity, NLIChecker entailment/contradiction, real model integration. |
| `backend/tests/test_parser.py` | 12 | **PASS** | 0.42s | Reference list parsing, author initial extraction, publication year heuristics. |
| `backend/tests/test_pipeline.py` | 2 | **PASS** | 1.15s | End-to-end synthetic pipeline integration, report synthesis. |
| `backend/tests/test_validator.py` | 44 | **PASS** | 3.81s | RapidFuzz title/author matching, CacheManager operations (10 tests), mock API client lookups. |
| **TOTAL BACKEND SUITE** | **167** | **PASS** | **62.33s** | **High coverage of core algorithmic modules, database layer, and API endpoints.** |

---

## 2. Test Warnings & Deprecations

The test suite emits 2 library-level warnings:
1. `backend/app/modules/neuro_checker/embedder.py:81: FutureWarning: The get_sentence_embedding_dimension method has been renamed to get_embedding_dimension.`  
   *Fix:* Update method call in `embedder.py`.
2. `backend/tests/test_api.py`: PytestDeprecationWarning regarding event loop fixture in anyio.

---

## 3. Coverage Analysis & Resolved Gaps

```mermaid
pie title Codebase Test Coverage Distribution
    "Core Algorithms & NLP (Verified Unit Tests)" : 50
    "API Presentation Layer (test_api.py 30 tests)" : 20
    "SQLite CacheManager & DocumentStore (Verified)" : 15
    "Untested Frontend Components (0% Coverage)" : 15
```

### 1. API Presentation Layer: **RESOLVED (30 Tests Added)**
- In `backend/tests/test_api.py`, 6 test groups cover the API surface:
  - `TestUploadEndpoint` (6 cases): Valid PDF, empty file, non-PDF extension, fake binary magic-byte rejection, 50MB ceiling rejection.
  - `TestDocumentEndpoints` (5 cases): List documents, upload reflection, `GET /documents/{id}`, 404 handling.
  - `TestReportEndpoints` (5 cases): `GET /reports/{id}`, empty/populated citations, 404 handling, documentId resolution.
  - `TestHistoryEndpoint` (3 cases): `GET /history`, upload audit trail reflection.
  - `TestSettingsEndpoints` (5 cases): GET/PUT settings, enum validation, single/multi field updates.
  - `TestErrorResponses` (4 cases): 404/400 detail schemas, `/health`, `/api/v1/health/pipeline`.

### 2. Database & Persistence Layer: **RESOLVED**
- `TestCacheManager` (10 tests in `test_validator.py`): Tests `api_cache.db` caching operations, TTL expiration, negative caching, thread safety.
- `TestSQLitePersistence` (2 tests in `test_api.py`): Simulates process restart (`DocumentStore.reset_instance()` with same DB file) and verifies documents and reports survive across process lifecycle.

### 3. Remaining Gap: Provider Resilience & Network Fault Injection (Low Coverage)
- Most tests in `test_validator.py` use pre-canned mocks that return clean 200 responses.
- Missing live mock scenarios:
  - Semantic Scholar HTTP 429 exponential backoff recovery [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)].
  - OpenAlex HTTP 503 / 504 gateway timeouts.
  - Network disconnection propagation to `UNVERIFIED` status.

### 4. Remaining Gap: Frontend UI (0% Coverage)
- All files under `frontend/src/` currently lack automated unit and E2E tests.
- Recommended: Vitest for component testing, Playwright for full upload workflows.
