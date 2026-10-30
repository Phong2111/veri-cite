"""
Paper-specific Tier-1 evaluation for the ICCIES 2027 manuscript (Table 4).

Runs the *current* (Week-9 upgraded) parser on the first 15 synthetic essays
(synthetic_essay_01..15, i.e. SEED_01..SEED_15 - the 15 annotated essays that the
paper describes) using exactly the same scoring logic as
benchmarks/evaluate.py::ExtractionBenchmark, but without importing the heavy
neural modules and without touching benchmarks/reports/.

Output: scratch/paper_eval_out/parser_table4.json (+ per-document CSV)
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "scripts"))

import importlib.util

from backend.app.modules.parser import CitationMapper, InTextParser, PDFExtractor, ReferenceListParser

# Reuse the exact PDF generator used to build the benchmark (no ground-truth rewrite).
spec = importlib.util.spec_from_file_location("gen", ROOT / "benchmarks" / "scripts" / "generate_benchmark_data.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

N_DOCS = int(sys.argv[1]) if len(sys.argv) > 1 else 15
OUT = ROOT / "scratch" / "paper_eval_out"
PDF_DIR = OUT / "pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)

gt = {d["document_id"]: d for d in json.load(open(ROOT / "benchmarks" / "ground_truth_dataset.json", encoding="utf-8")) if d.get("document_id")}

extractor, ref_parser, intext_parser, mapper = PDFExtractor(), ReferenceListParser(), InTextParser(), CitationMapper()

strict_tp = 0
rows, tot = [], dict(tp_ref=0, fp_ref=0, fn_ref=0, tp_it=0, fp_it=0, fn_it=0, tp_gh=0, fp_gh=0, fn_gh=0)
for idx in range(1, N_DOCS + 1):
    name = f"synthetic_essay_{idx:02d}.pdf"
    pdf = PDF_DIR / name
    # regenerate deterministically from the seed list; verify it matches the ground-truth annotations
    entry = gen.generate_synthetic_pdf(idx, gen.SEED_PAPERS[idx - 1], pdf)
    assert entry["citations"] == gt[name]["citations"], f"ground truth drift for {name}"
    gt_cits = gt[name]["citations"]

    doc = extractor.extract_from_file(str(pdf))
    parsed_refs = ref_parser.parse_references(doc.references_raw_text or "")
    parsed_intexts = intext_parser.parse(doc.body_text or "", style=doc.detected_style)
    mapping = mapper.map_citations(parsed_intexts, parsed_refs, style=doc.detected_style)

    # --- identical matching logic to ExtractionBenchmark ---
    expected_refs = [c for c in gt_cits if c.get("raw_reference")]
    matched_gt, matched_parsed = set(), set()
    for p in parsed_refs:
        p_title = (p.title or "").strip().lower()
        p_doi = (p.doi or "").strip().lower()
        for e in expected_refs:
            cid = e["citation_id"]
            if cid in matched_gt:
                continue
            e_doi = (e.get("expected_doi") or "").lower()
            e_txt = (e.get("raw_reference") or "").lower()
            e_marker = (e.get("marker") or "").strip("[] ")
            if (p.ref_id and e_marker and p.ref_id == e_marker) or (p_doi and e_doi and p_doi in e_doi) or (p_title and len(p_title) > 8 and p_title in e_txt):
                matched_gt.add(cid); matched_parsed.add(p.ref_id); break
    tp_ref = len(matched_gt); fp_ref = max(0, len(parsed_refs) - len(matched_parsed)); fn_ref = max(0, len(expected_refs) - tp_ref)

    # strict check: content (DOI or title) must match, marker id alone is not enough
    s_gt = set()
    for p in parsed_refs:
        p_title = (p.title or "").strip().lower(); p_doi = (p.doi or "").strip().lower()
        for e in expected_refs:
            if e["citation_id"] in s_gt:
                continue
            e_doi = (e.get("expected_doi") or "").lower(); e_txt = (e.get("raw_reference") or "").lower()
            if (p_doi and e_doi and p_doi in e_doi) or (p_title and len(p_title) > 8 and p_title in e_txt):
                s_gt.add(e["citation_id"]); break
    strict_tp += len(s_gt)

    exp_markers = {c["marker"].strip() for c in gt_cits if c.get("marker")}
    got_markers = {it.citation.marker.strip() for it in parsed_intexts if it.citation and it.citation.marker}
    tp_it, fp_it, fn_it = len(exp_markers & got_markers), len(got_markers - exp_markers), len(exp_markers - got_markers)

    exp_ghost = {c["marker"].strip() for c in gt_cits if c.get("hallucination_type") == "TYPE_4_GHOST_CITATION" or c.get("raw_reference") is None}
    got_ghost = {g.marker.strip() for g in mapping.ghost_citations if g.marker}
    tp_gh, fp_gh, fn_gh = len(exp_ghost & got_ghost), len(got_ghost - exp_ghost), len(exp_ghost - got_ghost)

    for k, v in dict(tp_ref=tp_ref, fp_ref=fp_ref, fn_ref=fn_ref, tp_it=tp_it, fp_it=fp_it, fn_it=fn_it, tp_gh=tp_gh, fp_gh=fp_gh, fn_gh=fn_gh).items():
        tot[k] += v
    rows.append(dict(doc=name, expected_refs=len(expected_refs), parsed_refs=len(parsed_refs), tp_ref=tp_ref, fp_ref=fp_ref, fn_ref=fn_ref,
                     tp_intext=tp_it, fp_intext=fp_it, fn_intext=fn_it, ghost_tp=tp_gh, ghost_fp=fp_gh, ghost_fn=fn_gh))


def prf(tp, fp, fn):
    p = tp / (tp + fp) * 100 if tp + fp else 0.0
    r = tp / (tp + fn) * 100 if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return round(p, 1), round(r, 1), round(f, 1)


summary = dict(
    n_documents=N_DOCS,
    reference_parsing=dict(zip(("precision", "recall", "f1"), prf(tot["tp_ref"], tot["fp_ref"], tot["fn_ref"])), tp=tot["tp_ref"], fp=tot["fp_ref"], fn=tot["fn_ref"]),
    intext_parsing=dict(zip(("precision", "recall", "f1"), prf(tot["tp_it"], tot["fp_it"], tot["fn_it"])), tp=tot["tp_it"], fp=tot["fp_it"], fn=tot["fn_it"]),
    ghost_detection=dict(zip(("precision", "recall", "f1"), prf(tot["tp_gh"], tot["fp_gh"], tot["fn_gh"])), tp=tot["tp_gh"], fp=tot["fp_gh"], fn=tot["fn_gh"]),
)
summary["strict_content_match"] = dict(tp=strict_tp, expected=tot["tp_ref"] + tot["fn_ref"], recall=round(strict_tp / (tot["tp_ref"] + tot["fn_ref"]) * 100, 1))
json.dump(summary, open(OUT / "parser_table4.json", "w", encoding="utf-8"), indent=2)
with open(OUT / "parser_per_doc.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps(summary, indent=2))
