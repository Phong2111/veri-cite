# Feature Specification: Vietnamese Essay Checking & Experimental VJOL / National Source Integration

> **Status:** Approved (`/grill-me` Q1–Q9 Locked)
> **Scope:** Full Vietnamese Pipeline Readiness (Tiers 1–4) + Experimental Hybrid VJOL & National Open Source Integration

---

## 1. Objective & Resolved Scope (`/grill-me` Q1–Q9 Synthesis)

Audit results verified that **VeriCite currently handles English essays end-to-end**, whereas **Vietnamese essays** fail or incur false positives across multiple pipeline tiers due to:
1. **No Vietnamese scholarly index in Tier 2** (`CrossRef`, `OpenAlex`, and `Semantic Scholar` under-index domestic Vietnamese journals such as VJOL and university journals).
2. **Tier 1 ASCII regex & structural gaps** (`pdf_extractor.py`, `ref_list_parser.py`, `intext_parser.py`) missing uppercase Vietnamese diacritics, Vietnamese dot-numbered reference lists (`1. ...`), `"Tiếng Việt" / "Tiếng Anh"` sub-group headers, and Vietnamese `NON_AUTHOR_WORDS`.
3. **OpenAlex surname heuristic bug** (`openalex_client.py`) choosing wrong author tokens on Vietnamese names (`"Lê Hoàng Minh"` → picks `"Minh"` instead of surname `"Lê"`).
4. **Tier 3 English-only NLI model misuse** (`nli_checker.py`, `pipeline_service.py`) running `cross-encoder/nli-MiniLM2-L6-H768` on Vietnamese claims, triggering false-positive `SUSPICIOUS` (`TYPE_3_CONTEXT`) verdicts in the semantic similarity gray zone (`0.45–0.65`).
5. **Pre-warming & Benchmark Gaps:** Multilingual embedding (`paraphrase-multilingual-MiniLM-L12-v2`) is not pre-warmed in `main.py`, and `benchmarks/` contains zero Vietnamese ground-truth citations or PDFs.

### Locked Design Decisions (Q1–Q9)
- **Q1 (Scope):** Full Vietnamese Pipeline Readiness + Experimental Multi-Source DB Integration (Tier 1 + Tier 2 + Tier 3/4 + Vietnamese Mini-Benchmark).
- **Q2 (Architecture):** Hybrid Tier 2 — Local SQLite FTS5 Index harvested via OAI-PMH 2.0 + Live Open APIs (`OpenAlex`, `CrossRef`, `DOAJ`, optional `CORE`, fallback `Semantic Scholar`).
- **Q3 (VN Sources):** Multi-repo configurable OAI-PMH harvester defaulting to **VJOL** (`https://vjol.info.vn/index.php/index/oai`) + major Vietnamese university OJS/DSpace portals (`js.vnu.edu.vn`, `ctujsvn.ctu.edu.vn`, `journalofscience.ou.edu.vn`), **DOAJ API v2** (keyless JSON), and optional **CORE API v3** (gated on `CORE_API_KEY`). Authenticated portals (`vjol.vista.gov.vn` API gateway, `db.vista.gov.vn` STD/VISTA) are explicitly out of scope.
- **Q4 (Tier 3 NLI):** Skip English NLI when claim or abstract is non-English (`language != "en"`) and rely on Multilingual Sentence-BERT (`paraphrase-multilingual-MiniLM-L12-v2`) by default; add an optional toggle (`MULTILINGUAL_NLI_ENABLED`) for `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli`.
- **Q5 (Tier 1 Parser):** Full Vietnamese Unicode regex support in APA/IEEE detection and title-author splitting, Vietnamese `NON_AUTHOR_WORDS`, numbered dot-list reference segmentation (`1. ...`), `"Tiếng Việt" / "Tiếng Anh"` section splitting, and full Vietnamese multi-word name support in in-text citations.
- **Q6 (Language-Aware Routing):**
  - **With DOI:** Local VN Index (`search_by_doi`) → `CrossRef` → `OpenAlex` → `DOAJ` → `CORE` → `Semantic Scholar`.
  - **Vietnamese without DOI:** Local VN Index (FTS5 `<10ms`) → `OpenAlex` (improved) → `CrossRef` → `DOAJ` → `CORE` (if configured) → `Semantic Scholar` (pushed last to avoid `1 req/s` 429 stalls).
  - **English/International without DOI:** `CrossRef` → `OpenAlex` → `Semantic Scholar` → fallback to Local VN Index / `DOAJ` / `CORE` before marking `UNVERIFIED`.
- **Q7 (Safe Decision Rules):** Missing abstract → `VERIFIED` with clear notice (never fabricate `TYPE_3_CONTEXT`); gray zone when NLI is skipped on Vietnamese (`threshold_low <= sim < threshold_high`) → `VERIFIED` with medium-confidence advisory; only `SUSPICIOUS` if `sim < threshold_low` or enabled Multilingual NLI flags contradiction/neutral; expose separate configurable multilingual threshold.
- **Q8 (Operations & Minimal UI):** Standalone CLI OAI-PMH harvester (`--sources`, `--limit`, `--from`, `--resume`), expose `vjol_local`, `doaj`, and `core` in `pipeline_health` + minimal Settings toggles/fields matching existing Admin UI styles.
- **Q9 (Verification):** Deterministic offline pytest suite + live VJOL OAI-PMH PoC harvest script + Vietnamese Mini-Benchmark dataset & 1–2 Vietnamese/bilingual PDF test essays.

---

## 2. Technical Stack & Runtime Environment

| Component | Technology / Version | Purpose |
| :--- | :--- | :--- |
| Backend Runtime | Python 3.11+ / FastAPI / Uvicorn | Existing core API & async pipeline orchestration |
| Local VN Metadata Index | SQLite + FTS5 + `B-Tree` DOI index (`backend/data/vn_index.db`) | Zero-extra-dependency persistent local scholarly search across container restarts (`vericite_data` volume) |
| OAI-PMH 2.0 Harvester | `httpx` + stdlib `xml.etree.ElementTree` + CLI (`argparse`) | Incremental/capped harvesting of `oai_dc` XML with `resumptionToken` checkpointing |
| Live Academic Clients | `httpx` + `AcademicAPIClient` ABC | `VNLocalClient`, `DOAJClient`, `COREClient`, improved `OpenAlexClient` & `CrossRefClient` |
| Multilingual Semantics | `sentence-transformers` (`paraphrase-multilingual-MiniLM-L12-v2`) + optional `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli` | Semantic alignment for Vietnamese & English claims without English-only NLI false positives |
| Frontend Admin UI | React + TypeScript + Tailwind + CSS variables (`--bg-card`, `amber-500`) | Minimal toggles/thresholds in `AdminSettings.tsx` and automatic cards in `AdminPipeline.tsx` |

---

## 3. Commands

```bash
# Fast offline test suite
python -m pytest -m "not slow" -q

# Harvest PoC records from VJOL into backend/data/vn_index.db
python -m benchmarks.scripts.harvest_vn_sources --sources vjol --limit 200

# Resume multi-repo harvest
python -m benchmarks.scripts.harvest_vn_sources --sources vjol,vnu_js,ctu_js,ou_js --limit 500 --resume

# Vietnamese benchmark evaluation
python -m benchmarks.scripts.evaluate_vn_benchmark

# Frontend type-check & production build
cd frontend && npm run build
```

---

## 4. Boundaries

- **Always:** Preserve English pipeline accuracy; keep `backend/data/vn_index.db` in Docker-mounted volume; mask `CORE_API_KEY` in admin responses; preserve OAI-PMH source provenance (`source_repo`, `oai_identifier`).
- **Ask First:** Before bulk crawls exceeding `1,000` records per host or enabling `MULTILINGUAL_NLI_ENABLED=True` by default.
- **Never:** Bypass auth/CAPTCHAs on closed STD/VISTA gateways; download/redistribute copyrighted full-text PDFs (harvest `oai_dc` metadata/abstracts only); run English NLI silently on Vietnamese text or fabricate `TYPE_3_CONTEXT` when `abstract` is missing.
