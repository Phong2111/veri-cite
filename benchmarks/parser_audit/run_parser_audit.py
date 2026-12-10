"""Run the current VeriCite Tier-1 parser against the 10-essay audit suite.

Produces:
  - benchmarks/parser_audit/audit_results.json
  - benchmarks/parser_audit/audit_report.md

Usage:
    python -m benchmarks.parser_audit.run_parser_audit
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.text_utils import fold_diacritics
from backend.app.modules.parser import (
    CitationMapper,
    InTextParser,
    PDFExtractor,
    ReferenceListParser,
)
from backend.app.modules.parser.unicode_patterns import normalize_academic_text
from backend.app.schemas.citation import CitationStyle, ReferenceEntry

AUDIT_DIR = Path(__file__).resolve().parent
ESSAYS_DIR = AUDIT_DIR / "essays"
GROUND_TRUTH_PATH = AUDIT_DIR / "ground_truth.json"
RESULTS_JSON_PATH = AUDIT_DIR / "audit_results.json"
REPORT_MD_PATH = AUDIT_DIR / "audit_report.md"


def _norm(text: str) -> str:
    if not text:
        return ""
    s = normalize_academic_text(text, join_hyphens=False)
    s = unicodedata.normalize("NFKC", s)
    s = fold_diacritics(s).lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _tokens(text: str) -> Set[str]:
    return {t for t in _norm(text).split() if len(t) > 1}


def _token_f1(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    if inter == 0:
        return 0.0
    p = inter / len(ta)
    r = inter / len(tb)
    return 2 * p * r / (p + r)


def _norm_doi(doi: Optional[str]) -> str:
    if not doi:
        return ""
    return re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi.strip(), flags=re.I).lower()


def _norm_url(url: Optional[str]) -> str:
    if not url:
        return ""
    return url.strip().rstrip("/.").lower()


def _score_ref_pair(parsed: ReferenceEntry, gt: Dict[str, Any]) -> float:
    """Content-based similarity score in [0, 1] between a parsed ref and a GT ref."""
    score = 0.0
    p_doi = _norm_doi(parsed.doi)
    g_doi = _norm_doi(gt.get("doi"))
    if p_doi and g_doi and (p_doi == g_doi or g_doi in p_doi or p_doi in g_doi):
        score += 0.65

    p_url = _norm_url(parsed.url)
    g_url = _norm_url(gt.get("url"))
    if p_url and g_url and (p_url == g_url or g_url in p_url or p_url in g_url):
        score += 0.55

    g_title = gt.get("title") or ""
    p_title = parsed.title or ""
    t_f1 = _token_f1(p_title, g_title)
    raw_f1 = _token_f1(parsed.raw_text, g_title)
    n_p_title = _norm(p_title)
    n_g_title = _norm(g_title)
    if n_p_title and n_g_title and (n_g_title in n_p_title or (len(n_p_title) >= 12 and n_p_title in n_g_title)):
        t_f1 = max(t_f1, 0.85)

    score += 0.55 * max(t_f1, 0.75 * raw_f1)

    # First author + year bonus
    g_auths = gt.get("authors") or []
    if g_auths and parsed.authors:
        g_first = _norm(g_auths[0]).split()[0] if _norm(g_auths[0]) else ""
        p_first = _norm(" ".join(parsed.authors))
        if g_first and g_first in p_first:
            score += 0.15
    if gt.get("year") and parsed.year == gt.get("year"):
        score += 0.10

    return min(score, 1.0)


def _match_references(
    parsed_refs: List[ReferenceEntry],
    gt_refs: List[Dict[str, Any]],
) -> Tuple[List[Tuple[int, int, float]], List[int], List[int]]:
    """Greedy bipartite matching by content similarity (threshold >= 0.45)."""
    candidates: List[Tuple[float, int, int]] = []
    for pi, pr in enumerate(parsed_refs):
        for gi, gr in enumerate(gt_refs):
            sc = _score_ref_pair(pr, gr)
            if sc >= 0.45:
                candidates.append((sc, pi, gi))
    candidates.sort(key=lambda x: x[0], reverse=True)

    used_p: Set[int] = set()
    used_g: Set[int] = set()
    matches: List[Tuple[int, int, float]] = []
    for sc, pi, gi in candidates:
        if pi in used_p or gi in used_g:
            continue
        used_p.add(pi)
        used_g.add(gi)
        matches.append((pi, gi, sc))

    fp_indices = [i for i in range(len(parsed_refs)) if i not in used_p]
    fn_indices = [i for i in range(len(gt_refs)) if i not in used_g]
    return matches, fp_indices, fn_indices


def _classify_fp_ref(pr: ReferenceEntry, essay_gt: Dict[str, Any]) -> str:
    raw_low = pr.raw_text.lower()
    noise = (essay_gt.get("trailing_noise_section") or "").lower()
    if noise and noise in raw_low:
        return "leaked_trailing_section"
    if re.match(r"^\s*(?:tài liệu|tiếng việt|tiếng anh|i+\.|ii+\.|iii+\.)", raw_low):
        return "subgroup_or_header_noise"
    if len(pr.raw_text) < 75 or not pr.authors:
        return "split_fragment"
    return "other_spurious"


def _check_fields(pr: ReferenceEntry, gt: Dict[str, Any]) -> Dict[str, Any]:
    g_title = gt.get("title") or ""
    p_title = pr.title or ""
    n_p = _norm(p_title)
    n_g = _norm(g_title)
    title_f1 = _token_f1(p_title, g_title)
    title_ok = bool(n_p and n_g and (title_f1 >= 0.70 or n_g in n_p))
    # Penalize if parsed title swallowed full venue or trailing garbage (>1.6x words of GT title)
    if title_ok and len(_tokens(p_title)) > max(6, int(len(_tokens(g_title)) * 1.65)):
        title_ok = False

    year_ok = pr.year == gt.get("year")

    g_auths = gt.get("authors") or []
    if not g_auths:
        author_ok = len(pr.authors) == 0
    else:
        g_first_toks = _tokens(g_auths[0])
        p_first = pr.authors[0] if pr.authors else ""
        p_first_toks = _tokens(p_first)
        # Check no obvious garbage inside author list
        joined_auths = " ".join(pr.authors)
        has_garbage = bool(
            re.search(r"\[accessed|https?://|available:|•|\.\.\.", joined_auths, re.I)
            or len(p_first) > 60
            or re.match(r"^(?:and|&)\s+", p_first.strip(), re.I)
        )
        author_ok = bool(g_first_toks & p_first_toks) and not has_garbage

    g_doi = _norm_doi(gt.get("doi"))
    g_url = _norm_url(gt.get("url"))
    doi_url_applicable = bool(g_doi or g_url)
    if not doi_url_applicable:
        doi_url_ok = True
    else:
        doi_ok = bool(g_doi and g_doi in _norm_doi(pr.doi))
        url_ok = bool(g_url and g_url in _norm_url(pr.url))
        doi_url_ok = doi_ok if g_doi else url_ok

    g_venue = gt.get("venue")
    venue_applicable = bool(g_venue)
    if not venue_applicable:
        venue_ok = True
    else:
        p_venue = pr.venue or ""
        v_f1 = _token_f1(p_venue, g_venue)
        bad_tail = bool(re.search(r"[\(\[]\s*$", p_venue.strip()))
        venue_ok = bool(p_venue and (_norm(g_venue) in _norm(p_venue) or v_f1 >= 0.55) and not bad_tail)

    return {
        "title_ok": title_ok,
        "year_ok": year_ok,
        "author_ok": author_ok,
        "doi_url_applicable": doi_url_applicable,
        "doi_url_ok": doi_url_ok,
        "venue_applicable": venue_applicable,
        "venue_ok": venue_ok,
    }


def _match_intext(
    parsed_cits: List[Any],
    gt_cits: List[Dict[str, Any]],
) -> Tuple[int, int, int, List[str], List[Dict[str, Any]]]:
    """Match parsed in-text citations to ground-truth list."""
    used_p: Set[int] = set()
    used_g: Set[int] = set()

    for gi, gc in enumerate(gt_cits):
        g_num = gc.get("number_hint")
        g_auth = _norm(gc.get("author_hint") or "")
        g_yr = (gc.get("year_hint") or "").lower()
        g_yr_4 = g_yr[:4] if g_yr else ""

        for pi, pc in enumerate(parsed_cits):
            if pi in used_p:
                continue
            if g_num is not None:
                if pc.ieee_ref_number == g_num:
                    used_p.add(pi)
                    used_g.add(gi)
                    break
            else:
                p_auth = _norm(pc.apa_author_key or "")
                p_yr = (pc.apa_year or "").lower()
                p_yr_4 = p_yr[:4] if p_yr else ""
                if not p_auth or not g_auth:
                    continue
                auth_match = (
                    p_auth == g_auth
                    or g_auth in p_auth
                    or p_auth in g_auth
                    or bool(_tokens(p_auth) & _tokens(g_auth))
                )
                yr_match = (p_yr == g_yr) if (len(g_yr) == 5) else (p_yr_4 == g_yr_4)
                if auth_match and yr_match:
                    used_p.add(pi)
                    used_g.add(gi)
                    break

    tp = len(used_g)
    fp_list = [parsed_cits[i].citation.marker for i in range(len(parsed_cits)) if i not in used_p]
    fn_list = [gt_cits[i] for i in range(len(gt_cits)) if i not in used_g]
    return tp, len(fp_list), len(fn_list), fp_list, fn_list


def _prf(tp: int, fp: int, fn: int) -> Tuple[float, float, float]:
    p = (tp / (tp + fp) * 100.0) if (tp + fp) else 0.0
    r = (tp / (tp + fn) * 100.0) if (tp + fn) else 0.0
    f = (2 * p * r / (p + r)) if (p + r) else 0.0
    return round(p, 1), round(r, 1), round(f, 1)


def run_audit() -> Dict[str, Any]:
    with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as f:
        gt_essays: List[Dict[str, Any]] = json.load(f)

    extractor = PDFExtractor()
    ref_parser = ReferenceListParser()
    intext_parser = InTextParser()
    mapper = CitationMapper()

    essay_reports: List[Dict[str, Any]] = []
    totals = {
        "ref_tp": 0, "ref_fp": 0, "ref_fn": 0,
        "it_tp": 0, "it_fp": 0, "it_fn": 0,
        "title_ok": 0, "year_ok": 0, "author_ok": 0, "matched_refs": 0,
        "doi_ok": 0, "doi_app": 0, "venue_ok": 0, "venue_app": 0,
        "false_ghosts": 0, "false_orphans": 0,
    }

    for gt in gt_essays:
        pdf_path = ESSAYS_DIR / gt["filename"]
        doc = extractor.extract_from_file(str(pdf_path))

        # Mirror DocumentPipelineService.process_extracted_document (lines 196-230)
        raw_ref_text = doc.references_raw_text or ""
        body_text = doc.body_text or ""
        fallback_used = False
        if not raw_ref_text.strip() and doc.full_text:
            raw_ref_text = doc.full_text
            fallback_used = True

        expected_ref_style = (
            doc.detected_style if doc.detected_style != CitationStyle.UNKNOWN else None
        )
        parsed_refs = ref_parser.parse_references(raw_ref_text, expected_style=expected_ref_style)
        if doc.detected_style != CitationStyle.UNKNOWN:
            detected_style = doc.detected_style
        elif parsed_refs:
            detected_style = parsed_refs[0].style
            if detected_style == CitationStyle.UNKNOWN:
                detected_style = CitationStyle.IEEE
        else:
            detected_style = CitationStyle.IEEE

        paren_num_refs = sum(
            1 for r in parsed_refs
            if re.match(r"^\s*(?:\d{1,3}\)|\(\d{1,3}\))\s+", r.raw_text or "")
        )
        apa_style_refs = sum(1 for r in parsed_refs if r.style == CitationStyle.APA)
        allow_paren_numeric = (paren_num_refs >= 2 and apa_style_refs < 2)
        ref_styles = {r.style for r in parsed_refs if r.style != CitationStyle.UNKNOWN}
        has_bracket_refs = any(re.match(r"^\s*\[\d+\]", r.raw_text or "") for r in parsed_refs)
        allow_mixed = (
            len(ref_styles) >= 2
            or (
                has_bracket_refs
                and bool(re.search(r"\[[1-9]\d*(?:\s*[-–,;]\s*[1-9]\d*)*\]", body_text))
                and bool(re.search(r"\([A-Za-zÀ-ỹ][^()]{1,80}(?:19|20)\d{2}[a-z]?\)", body_text))
            )
        )
        parsed_cits = intext_parser.parse(
            body_text,
            style=detected_style,
            allow_paren_numeric=allow_paren_numeric,
            allow_mixed=allow_mixed,
        )
        mapping = mapper.map_citations(parsed_cits, parsed_refs, style=detected_style)

        # Reference matching
        matches, fp_idx, fn_idx = _match_references(parsed_refs, gt["expected_references"])
        ref_tp = len(matches)
        ref_fp = len(fp_idx)
        ref_fn = len(fn_idx)

        fp_samples = [
            {
                "ref_id": parsed_refs[i].ref_id,
                "category": _classify_fp_ref(parsed_refs[i], gt),
                "raw_text": parsed_refs[i].raw_text[:140],
            }
            for i in fp_idx
        ]
        fn_samples = [
            {
                "ref_id": gt["expected_references"][i]["ref_id"],
                "title": gt["expected_references"][i]["title"],
                "authors": gt["expected_references"][i]["authors"][:2],
                "year": gt["expected_references"][i]["year"],
            }
            for i in fn_idx
        ]

        # Field accuracy on matched references
        field_errors: List[Dict[str, Any]] = []
        t_ok = y_ok = a_ok = d_ok = d_app = v_ok = v_app = 0
        for pi, gi, _sc in matches:
            pr = parsed_refs[pi]
            gr = gt["expected_references"][gi]
            fc = _check_fields(pr, gr)
            t_ok += int(fc["title_ok"])
            y_ok += int(fc["year_ok"])
            a_ok += int(fc["author_ok"])
            if fc["doi_url_applicable"]:
                d_app += 1
                d_ok += int(fc["doi_url_ok"])
            if fc["venue_applicable"]:
                v_app += 1
                v_ok += int(fc["venue_ok"])

            if not (fc["title_ok"] and fc["year_ok"] and fc["author_ok"] and fc["doi_url_ok"] and fc["venue_ok"]):
                field_errors.append({
                    "gt_ref_id": gr["ref_id"],
                    "parsed_ref_id": pr.ref_id,
                    "checks": fc,
                    "gt": {
                        "authors": gr["authors"][:2],
                        "year": gr["year"],
                        "title": gr["title"],
                        "venue": gr["venue"],
                        "doi": gr["doi"],
                        "url": gr["url"],
                    },
                    "parsed": {
                        "authors": pr.authors[:3],
                        "year": pr.year,
                        "title": pr.title,
                        "venue": pr.venue,
                        "doi": pr.doi,
                        "url": pr.url,
                    },
                })

        # Trailing noise leak check
        trailing_noise = gt.get("trailing_noise_section")
        trailing_leaked = bool(
            trailing_noise
            and (
                trailing_noise.lower() in raw_ref_text.lower()
                or any(trailing_noise.lower() in r.raw_text.lower() for r in parsed_refs)
            )
        )

        # In-text matching
        it_tp, it_fp, it_fn, it_fp_markers, it_fn_items = _match_intext(
            parsed_cits, gt["expected_intext"]
        )

        # Trap hits (how many false-positive traps got parsed as citations)
        trap_hits: List[str] = []
        for trap in gt.get("false_positive_traps", []):
            trap_n = _norm(trap)
            for pc in parsed_cits:
                m_str = pc.citation.marker
                if trap in m_str or (trap_n and trap_n in _norm(m_str)):
                    trap_hits.append(f"{trap} -> {m_str}")
                    break

        # Mapping quality: false ghosts & false orphans
        false_ghosts = max(0, len(mapping.ghost_citations) - gt["expected_ghost_count"])
        false_orphans = max(0, len(mapping.orphan_references) - len(gt["expected_orphan_ref_ids"]))

        # Accumulate totals
        totals["ref_tp"] += ref_tp
        totals["ref_fp"] += ref_fp
        totals["ref_fn"] += ref_fn
        totals["it_tp"] += it_tp
        totals["it_fp"] += it_fp
        totals["it_fn"] += it_fn
        totals["matched_refs"] += len(matches)
        totals["title_ok"] += t_ok
        totals["year_ok"] += y_ok
        totals["author_ok"] += a_ok
        totals["doi_ok"] += d_ok
        totals["doi_app"] += d_app
        totals["venue_ok"] += v_ok
        totals["venue_app"] += v_app
        totals["false_ghosts"] += false_ghosts
        totals["false_orphans"] += false_orphans

        essay_reports.append({
            "essay_id": gt["essay_id"],
            "filename": gt["filename"],
            "source_type": gt["source_type"],
            "style_category": gt["style_category"],
            "expected_style": gt["expected_style"],
            "detected_style": doc.detected_style.value,
            "effective_style": detected_style.value,
            "has_references": doc.has_references,
            "fallback_to_full_text": fallback_used,
            "trailing_noise_leaked": trailing_leaked,
            "gt_ref_count": len(gt["expected_references"]),
            "parsed_ref_count": len(parsed_refs),
            "ref_tp": ref_tp,
            "ref_fp": ref_fp,
            "ref_fn": ref_fn,
            "ref_prf": _prf(ref_tp, ref_fp, ref_fn),
            "field_accuracy": {
                "matched": len(matches),
                "title_ok": t_ok,
                "year_ok": y_ok,
                "author_ok": a_ok,
                "doi_url_ok": d_ok,
                "doi_url_app": d_app,
                "venue_ok": v_ok,
                "venue_app": v_app,
            },
            "gt_intext_count": len(gt["expected_intext"]),
            "parsed_intext_count": len(parsed_cits),
            "it_tp": it_tp,
            "it_fp": it_fp,
            "it_fn": it_fn,
            "it_prf": _prf(it_tp, it_fp, it_fn),
            "trap_hits": trap_hits,
            "expected_ghost_count": gt["expected_ghost_count"],
            "parsed_ghost_count": len(mapping.ghost_citations),
            "false_ghosts": false_ghosts,
            "expected_orphan_count": len(gt["expected_orphan_ref_ids"]),
            "parsed_orphan_count": len(mapping.orphan_references),
            "false_orphans": false_orphans,
            "mapping_rate": mapping.mapping_rate,
            "fp_ref_samples": fp_samples[:8],
            "fn_ref_samples": fn_samples[:8],
            "field_error_samples": field_errors[:8],
            "it_fp_markers": it_fp_markers[:10],
            "it_fn_samples": [
                {"marker": x["marker"], "author_hint": x.get("author_hint"), "year_hint": x.get("year_hint"), "number_hint": x.get("number_hint")}
                for x in it_fn_items[:12]
            ],
        })

    ref_p, ref_r, ref_f1 = _prf(totals["ref_tp"], totals["ref_fp"], totals["ref_fn"])
    it_p, it_r, it_f1 = _prf(totals["it_tp"], totals["it_fp"], totals["it_fn"])
    m = totals["matched_refs"] or 1
    summary = {
        "total_essays": len(essay_reports),
        "reference_parsing": {
            "precision": ref_p, "recall": ref_r, "f1": ref_f1,
            "tp": totals["ref_tp"], "fp": totals["ref_fp"], "fn": totals["ref_fn"],
        },
        "field_accuracy_on_matched": {
            "matched_refs": totals["matched_refs"],
            "title_acc": round(totals["title_ok"] / m * 100.0, 1),
            "year_acc": round(totals["year_ok"] / m * 100.0, 1),
            "author_acc": round(totals["author_ok"] / m * 100.0, 1),
            "doi_url_acc": round(totals["doi_ok"] / (totals["doi_app"] or 1) * 100.0, 1),
            "venue_acc": round(totals["venue_ok"] / (totals["venue_app"] or 1) * 100.0, 1),
        },
        "intext_parsing": {
            "precision": it_p, "recall": it_r, "f1": it_f1,
            "tp": totals["it_tp"], "fp": totals["it_fp"], "fn": totals["it_fn"],
        },
        "mapping_anomalies": {
            "false_ghosts": totals["false_ghosts"],
            "false_orphans": totals["false_orphans"],
        },
        "essays": essay_reports,
    }

    with open(RESULTS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    _write_markdown_report(summary)
    return summary


def _write_markdown_report(summary: Dict[str, Any]) -> None:
    lines: List[str] = []
    rp = summary["reference_parsing"]
    fa = summary["field_accuracy_on_matched"]
    ip = summary["intext_parsing"]
    ma = summary["mapping_anomalies"]

    lines.append("# Báo cáo Kiểm tra Thực nghiệm Parser Hiện tại (10 Essays)")
    lines.append("")
    lines.append("## 1. Tổng hợp Toàn cục")
    lines.append("")
    lines.append(f"- **Số bài kiểm tra:** {summary['total_essays']} essays (7 crafted đa phong cách + 3 real PDFs)")
    lines.append(f"- **Reference List Parsing:** Precision = **{rp['precision']}%**, Recall = **{rp['recall']}%**, F1 = **{rp['f1']}%** (TP={rp['tp']}, FP thừa={rp['fp']}, FN thiếu={rp['fn']})")
    lines.append(
        f"- **Field Accuracy (trên {fa['matched_refs']} refs đã khớp):** "
        f"Title = **{fa['title_acc']}%**, Year = **{fa['year_acc']}%**, Author = **{fa['author_acc']}%**, "
        f"DOI/URL = **{fa['doi_url_acc']}%**, Venue = **{fa['venue_acc']}%**"
    )
    lines.append(f"- **In-Text Citation Parsing:** Precision = **{ip['precision']}%**, Recall = **{ip['recall']}%**, F1 = **{ip['f1']}%** (TP={ip['tp']}, FP thừa={ip['fp']}, FN thiếu={ip['fn']})")
    lines.append(f"- **Lỗi Mapping Dây chuyền:** False Ghosts = **{ma['false_ghosts']}**, False Orphans = **{ma['false_orphans']}**")
    lines.append("")

    lines.append("## 2. Bảng So sánh Từng Essay (Thực tế vs Parser)")
    lines.append("")
    lines.append("| Essay | Style (GT / Detected) | Refs (GT / Parsed / TP / FP thừa / FN thiếu) | Field Acc (A / Y / T) | In-Text (GT / Parsed / TP / FP / FN) | Traps Hit | False Ghost / Orphan | Noise Leak |")
    lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
    for e in summary["essays"]:
        fa_e = e["field_accuracy"]
        m = fa_e["matched"] or 1
        a_pct = round(fa_e["author_ok"] / m * 100)
        y_pct = round(fa_e["year_ok"] / m * 100)
        t_pct = round(fa_e["title_ok"] / m * 100)
        lines.append(
            f"| `{e['essay_id']}` | {e['expected_style']} / {e['detected_style']} | "
            f"{e['gt_ref_count']} / {e['parsed_ref_count']} / {e['ref_tp']} / {e['ref_fp']} / {e['ref_fn']} | "
            f"{a_pct}% / {y_pct}% / {t_pct}% | "
            f"{e['gt_intext_count']} / {e['parsed_intext_count']} / {e['it_tp']} / {e['it_fp']} / {e['it_fn']} | "
            f"{len(e['trap_hits'])} | {e['false_ghosts']} / {e['false_orphans']} | "
            f"{'YES' if e['trailing_noise_leaked'] else 'No'} |"
        )
    lines.append("")

    lines.append("## 3. Chi tiết Lỗi Thực tế theo Từng Essay")
    lines.append("")
    for e in summary["essays"]:
        lines.append(f"### `{e['essay_id']}` — {e['style_category']}")
        lines.append(f"- **has_references:** `{e['has_references']}`, **detected_style:** `{e['detected_style']}`, **effective_style:** `{e['effective_style']}`, **mapping_rate:** `{e['mapping_rate']}`")
        if e["trailing_noise_leaked"]:
            lines.append("- **Lọt vùng nhiễu cuối bài (Appendix / Notes / Supplementary):** CÓ")
        if e["fp_ref_samples"]:
            lines.append("- **Parse Thừa (Reference FP):**")
            for s in e["fp_ref_samples"]:
                lines.append(f"  - `[{s['ref_id']}]` ({s['category']}): `{s['raw_text']}`")
        if e["fn_ref_samples"]:
            lines.append("- **Parse Thiếu (Reference FN):**")
            for s in e["fn_ref_samples"]:
                lines.append(f"  - `[{s['ref_id']}]` ({s['authors']}, {s['year']}): `{s['title']}`")
        if e["field_error_samples"]:
            lines.append("- **Parse Sai (Field Errors trên refs khớp):**")
            for s in e["field_error_samples"]:
                bad = [k for k, v in s["checks"].items() if k.endswith("_ok") and not v]
                lines.append(f"  - `{s['gt_ref_id']}` -> parsed `{s['parsed_ref_id']}` | Lỗi: `{', '.join(bad)}`")
                lines.append(f"    - GT: auth={s['gt']['authors']}, yr={s['gt']['year']}, title={s['gt']['title']!r}, venue={s['gt']['venue']!r}")
                lines.append(f"    - Parsed: auth={s['parsed']['authors']}, yr={s['parsed']['year']}, title={s['parsed']['title']!r}, venue={s['parsed']['venue']!r}")
        if e["it_fp_markers"] or e["trap_hits"]:
            lines.append(f"- **In-Text Parse Thừa (FP={e['it_fp']}):** markers={e['it_fp_markers']} | traps={e['trap_hits']}")
        if e["it_fn_samples"]:
            lines.append(f"- **In-Text Parse Thiếu (FN={e['it_fn']}):** {e['it_fn_samples'][:6]}")
        lines.append("")

    with open(REPORT_MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    res = run_audit()
    print(json.dumps({
        "reference_parsing": res["reference_parsing"],
        "field_accuracy_on_matched": res["field_accuracy_on_matched"],
        "intext_parsing": res["intext_parsing"],
        "mapping_anomalies": res["mapping_anomalies"],
    }, indent=2, ensure_ascii=False))
    print(f"Report written to {REPORT_MD_PATH}")
