# VeriCite Academic Data Coverage Audit & Provider Forensics

**Objective:** Measure academic database recall, provider overlap, gap areas, and failure modes across 12 diverse scholarly reference types.  
**Audited Providers:** CrossRef, Semantic Scholar, OpenAlex.  
**Prospective Providers Evaluated:** arXiv, DataCite, Google Scholar.  
**Evidence Ledger:** Cross-referenced against [FINDINGS_REGISTER.md](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md)

---

## 1. Real Test PDF Reference Coverage

Below is the verified retrieval matrix for the 7 references in the test PDF (`dev_support/52300002_52300012_52300286.pdf`), verified via empirical forensic query logs:

| # | Reference Title | Type | CrossRef | Semantic Scholar | OpenAlex | Best Matched Provider | Final Match Confidence |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :-: |
| **1** | *The Elements of Statistical Learning* | Book | ✅ FOUND (1.00) | ❌ 429 Timeout | ✅ FOUND (1.00) | CrossRef / OpenAlex | 0.85 (Metadata Mismatch - Year) |
| **2** | *Learning From Data* | Book | ✅ FOUND (0.88) | ❌ 429 Timeout | ✅ FOUND (1.00) | OpenAlex | 0.55 (Typo Author + Year) |
| **3** | *Convolutional Neural Networks for Sentence Classification* | Conference Paper | ✅ FOUND (1.00) | ❌ 429 Timeout | ✅ FOUND (1.00) | CrossRef | 1.00 (Exact Match) |
| **4** | *Bidirectional recurrent neural networks* | Journal Article | ✅ FOUND (1.00) | ❌ 429 Timeout | ✅ FOUND (1.00) | CrossRef | 1.00 (Exact Match) |
| **5** | *Consumer Complaint Database* | Gov / Open Dataset | ❌ MISMATCH (0.27) | ✅ FOUND (1.00) | ✅ FOUND (1.00) | OpenAlex | 1.00 (Exact Match) |
| **6** | *Efficient Estimation of Word Representations in Vector Space* | Preprint / ArXiv | ✅ FOUND (1.00) | ❌ 429 Timeout | ✅ FOUND (1.00) | OpenAlex | 1.00 (Exact Match) |
| **7** | *Focal Loss for Dense Object Detection* | Conference Paper | ✅ FOUND (1.00) | ✅ FOUND (1.00) | ✅ FOUND (1.00) | CrossRef | 1.00 (Exact Match) |

**Empirical Summary on Test PDF:**
- Total Real Sources: **7 / 7 (100%)**
- CrossRef Coverage: **6 / 7 (85.7%)** — Failed on government database (CFPB).
- OpenAlex Coverage: **7 / 7 (100.0%)** — Successfully indexed all papers, books, preprints, and government datasets.
- Semantic Scholar Coverage: **2 / 7 (28.6%)** — 5 queries failed due to unauthenticated 429 rate-limiting [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)].

---

## 2. Provider Forensics: 12 Stress Test Scenarios

To measure resilience against hallucinations, typos, edge cases, and non-traditional scholarly works, 12 controlled scenarios were benchmarked independently:

| # | Scenario Description | Test Query | CrossRef Result | Semantic Scholar Result | OpenAlex Result | Forensic Finding & Failure Mode |
| :-: | :--- | :--- | :---: | :---: | :---: | :--- |
| **1** | **Known Real Paper** | *Attention Is All You Need* (Vaswani, 2017) | ✅ FOUND (1.00) | ❌ 429 (0.00) | ✅ FOUND (1.00) | High agreement between CrossRef and OpenAlex. |
| **2** | **Known Fake Paper** | *Hyper-Quantum Neural Holographic...* | ⚠️ FALSE HIT (0.51) | ✅ NOT_FOUND (0.00) | ✅ NOT_FOUND (0.00) | **CRITICAL [[FIND-13](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-13)]:** CrossRef BM25 returns unrelated paper with 0.51 score. Fuzzy threshold must remain $\ge 0.85$. |
| **3** | **Typo Title** | *Atention Is All You Ned* (Missing letters) | ✅ FOUND (0.96) | ❌ 429 (0.00) | ❌ NOT_FOUND (0.00) | CrossRef fuzzy search engine recovers from typos; OpenAlex exact match fails. |
| **4** | **Missing DOI** | *Deep Residual Learning...* (Title search only) | ✅ FOUND (1.00) | ❌ 429 (0.00) | ✅ FOUND (1.00) | Title + Author query reliably locates paper without DOI. |
| **5** | **Wrong DOI** | Real paper + Bogus DOI (`10.1145/999999999999`) | ✅ FOUND (1.00) | ✅ FOUND (1.00) | ✅ FOUND (1.00) | Fallback from DOI to Title search succeeds across all providers. |
| **6** | **Correct Title + Wrong Author** | *Attention Is All You Need* (by Donald Duck) | ❌ MISMATCH (0.50) | ❌ 429 (0.00) | ⚠️ FOUND (1.00) | CrossRef filters author strictly; OpenAlex matches on title alone if author filter isn't forced. |
| **7** | **Correct Author + Wrong Title** | Real author + Fake cooking title | ❌ NO MATCH (0.44) | ✅ NOT_FOUND (0.00) | ✅ NOT_FOUND (0.00) | Correctly classified as not found / hallucinated across providers. |
| **8** | **Old Paper (1948)** | *A Mathematical Theory of Communication* | ✅ FOUND (1.00) | ❌ 429 (0.00) | ✅ FOUND (1.00) | Classic mid-century papers are fully indexed by CrossRef and OpenAlex. |
| **9** | **Academic Book** | *The Elements of Statistical Learning* | ✅ FOUND (1.00) | ✅ FOUND (1.00) | ✅ FOUND (1.00) | All providers locate the book; CrossRef requires fallback to main title to avoid chapter matches. |
| **10** | **Academic Dataset** | *ImageNet: A Large-Scale Hierarchical...* | ✅ FOUND (1.00) | ✅ FOUND (1.00) | ✅ FOUND (1.00) | High visibility dataset; 100% agreement. |
| **11** | **Government Source** | *Consumer Complaint Database* (CFPB) | ❌ MISMATCH (0.27) | ❌ 429 (0.00) | ✅ FOUND (1.00) | **CRITICAL:** Only OpenAlex indexes non-traditional government datasets. CrossRef misses completely. |
| **12** | **Preprint (arXiv)** | *BERT: Pre-training...* (arXiv:1810.04805) | ✅ FOUND (1.00) | ❌ 429 (0.00) | ✅ FOUND (1.00) | Preprints are well-indexed by CrossRef (via arXiv DOI) and OpenAlex. |

---

## 3. Provider Strengths & Gaps Summary

```mermaid
pie title Academic Coverage by Source Type
    "CrossRef Only (Traditional Journals, Books)" : 30
    "OpenAlex Only (Datasets, Reports, Global)" : 25
    "Shared CrossRef + OpenAlex" : 35
    "Semantic Scholar CS/Bio Specialization" : 10
```

1. **CrossRef:** Authoritative for DOIs and traditional publisher journals (IEEE, ACM, Springer, Wiley). Resilient to typos. Weak on datasets, government sources, and raw preprints.
2. **OpenAlex:** Largest catalog (>250M works); excellent coverage of datasets, institutional reports, and preprints. Requires `OPENALEX_MAILTO` to unlock polite rate limits [[FIND-03](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-03)].
3. **Semantic Scholar:** High quality abstracts and citation graphs for CS/Bio, but severely throttled (1 req/s) under unauthenticated use [[FIND-02](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-02)].

---

## 4. Benchmark Dataset & Evaluation Reproducibility Audit [[FIND-18](file:///c:/Project/DACNTT/veri-cite/docs/system-audit/FINDINGS_REGISTER.md#FIND-18)]

An audit of the `benchmarks/` directory was conducted to verify previously documented performance metrics (such as the claims in `benchmarks/reports/evaluation_report.md` of 100% Accuracy and 100% F1 across 45 papers):

1. **Empty Evaluation Script:** `benchmarks/evaluate.py` is currently an **empty 0-byte file**. There is no executable script to run the benchmark evaluation pipeline over the dataset.
2. **CSV Evidence Limitation:** `benchmarks/reports/evaluation_results.csv` contains rows for 45 files (`synthetic_essay_01.pdf` through `arxiv_*.pdf`), but only measures **Stage 1 extraction latencies** (`t_extract_ms`, `t_ref_ms`, `t_intext_ms`, `t_map_ms`), totaling ~2.0 seconds. It does not contain provider verification calls or hallucination classification scores.
3. **Status:** **UNVERIFIED / UNREPRODUCIBLE.** The published 100% F1 and 44.4ms latency metrics cannot be reproduced from existing codebase artifacts and must be considered an unverified historical benchmark claim until an executable evaluation harness is restored.

---

## 5. Evaluation of Prospective Providers (Future Proposals)

### 1. DataCite API (Recommended for Phase 2)
- **Scope:** Primary DOI registration agency for research data, software, datasets, and institutional repository preprints.
- **Protocol:** Public REST API (`https://api.datacite.org/dois`).
- **Cost:** Free, open access; up to 30 req/s.
- **Value:** Fills CrossRef dataset blind spots.

### 2. arXiv API (Recommended for Phase 2)
- **Scope:** 2.4+ million preprints in Physics, Math, CS, and AI.
- **Protocol:** Atom XML / REST API (`http://export.arxiv.org/api/query`).
- **Cost:** Free open access (rate limited to 1 req / 3s).
- **Value:** Direct extraction of latest AI and CS student citations that cite `arXiv:YYMM.NNNNN` before journal publication.

### 3. Google Scholar (NOT Recommended for Automated Pipeline)
- **Status:** **REJECTED.** No official API exists. Scraping violates Google Terms of Service and triggers IP bans/reCAPTCHA. Commercial proxies introduce prohibitive recurring costs ($50–$250/mo). Instead, provide a one-click human redirect link (`"Search in Google Scholar"`) in the frontend UI.
