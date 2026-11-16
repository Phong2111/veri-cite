"""
VeriCite Benchmark Evaluation & Verification Harness (Refactored & Transparent).

Evaluates VeriCite citation verification pipeline with strict separation of concerns:
1. Mode 'extraction': Real parser & citation mapper on PDFs; compares with ground truth
   at reference-level, in-text citation level, and mapping/ghost level.
2. Mode 'decision': Evaluates Decision Engine using immutable fixtures with explicit provenance.
   Never peeks at ground truth labels during evaluation.
3. Mode 'e2e': Runs real pipeline across all 4 stages (parse -> verify -> neuro compare -> decide).
   Default: Offline replay fixture mode. Live mode requires explicit '--live' flag with rate limiting.
4. Mode 'all': Runs all 3 modes sequentially and generates consolidated reporting.

Supports '--split {all, train, dev, valid, test}' to evaluate and report metrics
independently on each Group-Level Anti-Leakage split.
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Set

# Set UTF-8 encoding for Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Backend modules
from backend.app.core.constants import APISource, ErrorType, MatchLevel, VerificationStatus
from backend.app.core.config import Settings, get_settings
from backend.app.modules.decision_engine.rules import DecisionInput, NeuroSymbolicRuleEngine, RuleDecision
from backend.app.modules.decision_engine import DecisionEngine
from backend.app.modules.neuro_checker.nli_checker import NLIChecker, NLIResult
from backend.app.modules.neuro_checker.similarity import SimilarityChecker, SimilarityResult
from backend.app.modules.parser import CitationMapper, InTextParser, PDFExtractor, ReferenceListParser
from backend.app.modules.validator.base import AcademicAPIClient, ExternalPaperRecord
from backend.app.modules.validator.fuzzy_matcher import FuzzyMatcher, MetadataComparisonResult
from backend.app.modules.validator.verification_service import VerificationResult, VerificationService
from backend.app.schemas.citation import CitationStyle, InTextCitation, ReferenceEntry
from backend.app.schemas.document import ExtractedDocument
from backend.app.services.pipeline_service import DocumentPipelineService


# =============================================================================
# Helper: Formatting and Metric Calculations
# =============================================================================

def format_metric(val: Optional[float], suffix: str = "%") -> str:
    """Format float metric or return 'N/A' if None."""
    if val is None:
        return "N/A"
    return f"{val:.1f}{suffix}"


def normalize_verdict_and_type(decision: Any) -> Tuple[str, str]:
    """
    Normalize RuleDecision or CitationVerificationReport verdict and error_type to benchmark labels:
    - 3-tier label: VERIFIED | SUSPICIOUS | HALLUCINATED | UNVERIFIABLE
    - error_type: NONE | TYPE_1_FABRICATED | TYPE_2_METADATA_MISMATCH |
                 TYPE_3_CONTEXT_MISMATCH | TYPE_4_GHOST_CITATION
    """
    verdict = getattr(decision, "verdict", getattr(decision, "final_status", None))
    err = getattr(decision, "error_type", getattr(decision, "final_error_type", None))

    # 3-tier label mapping
    if verdict == VerificationStatus.VERIFIED or str(verdict) == "VERIFIED":
        label = "VERIFIED"
    elif verdict in (
        VerificationStatus.SUSPICIOUS,
        VerificationStatus.METADATA_MISMATCH,
        getattr(VerificationStatus, "CONTEXT_MISMATCH", None),
        "SUSPICIOUS",
        "METADATA_MISMATCH",
    ):
        label = "SUSPICIOUS"
    elif verdict in (
        VerificationStatus.HALLUCINATED,
        getattr(VerificationStatus, "UNVERIFIED", None),
        "HALLUCINATED",
        "UNVERIFIED",
    ):
        label = "HALLUCINATED"
    elif verdict == VerificationStatus.UNVERIFIABLE or str(verdict) == "UNVERIFIABLE":
        label = "UNVERIFIABLE"
    else:
        label = str(verdict.value if hasattr(verdict, "value") else verdict)

    # Error type mapping
    err_val = err.value if hasattr(err, "value") else str(err) if err is not None else "NONE"
    if (
        err in (ErrorType.TYPE_1_FABRICATED, "TYPE_1", "TYPE_1_FABRICATED")
        or "TYPE_1" in err_val
        or "FABRICATED" in err_val
        or (err is None and verdict in (getattr(VerificationStatus, "UNVERIFIED", None), "UNVERIFIED"))
    ):
        err_str = "TYPE_1_FABRICATED"
    elif err in (ErrorType.TYPE_2_METADATA, "TYPE_2", "TYPE_2_METADATA_MISMATCH") or "TYPE_2" in err_val or "METADATA" in err_val:
        err_str = "TYPE_2_METADATA_MISMATCH"
    elif err in (ErrorType.TYPE_3_CONTEXT, "TYPE_3", "TYPE_3_CONTEXT_MISMATCH") or "TYPE_3" in err_val or "CONTEXT" in err_val or "UNSUPPORTED" in err_val:
        err_str = "TYPE_3_CONTEXT_MISMATCH"
    elif err in (ErrorType.TYPE_4_GHOST, "TYPE_4", "TYPE_4_GHOST_CITATION") or "TYPE_4" in err_val or "GHOST" in err_val or "ORPHAN" in err_val:
        err_str = "TYPE_4_GHOST_CITATION"
    else:
        err_str = "NONE"

    return label, err_str


def calculate_classification_metrics(
    eval_items: List[Dict[str, Any]],
    labels: List[str],
) -> Dict[str, Any]:
    """
    Dynamically computes Confusion Matrix, per-class Precision, Recall, F1,
    Macro F1, Weighted F1, and Overall Accuracy.
    Never hardcodes metrics. If support is 0, precision/recall return None.
    """
    total = len(eval_items)
    if total == 0:
        return {
            "total": 0,
            "accuracy": None,
            "macro_precision": None,
            "macro_recall": None,
            "macro_f1": None,
            "weighted_f1": None,
            "per_class": {l: {"precision": None, "recall": None, "f1_score": None, "support": 0} for l in labels},
            "confusion_matrix": {"labels": labels, "matrix": [[0] * len(labels) for _ in labels]},
            "binary_defect": {
                "accuracy": None,
                "precision": None,
                "recall": None,
                "f1_score": None,
                "support": 0,
            },
        }

    label_to_idx = {l: i for i, l in enumerate(labels)}
    num_labels = len(labels)
    cm = [[0 for _ in range(num_labels)] for _ in range(num_labels)]

    for item in eval_items:
        g_idx = label_to_idx.get(item.get("gt_label"))
        p_idx = label_to_idx.get(item.get("pred_label"))
        if g_idx is not None and p_idx is not None:
            cm[g_idx][p_idx] += 1

    per_class = {}
    precisions = []
    recalls = []
    f1s = []
    total_correct = 0

    for i, l in enumerate(labels):
        tp = cm[i][i]
        total_correct += tp
        fp = sum(cm[j][i] for j in range(num_labels) if j != i)
        fn = sum(cm[i][j] for j in range(num_labels) if j != i)
        sup = sum(cm[i][j] for j in range(num_labels))

        p = round((tp / (tp + fp) * 100.0), 1) if (tp + fp) > 0 else None
        r = round((tp / (tp + fn) * 100.0), 1) if (tp + fn) > 0 else None
        f1 = (
            round((2 * p * r / (p + r)), 1)
            if (p is not None and r is not None and (p + r) > 0)
            else (0.0 if (p is not None and r is not None) else None)
        )

        per_class[l] = {
            "precision": p,
            "recall": r,
            "f1_score": f1,
            "support": sup,
        }
        if p is not None:
            precisions.append(p)
        if r is not None:
            recalls.append(r)
        if f1 is not None:
            f1s.append(f1)

    acc = round(total_correct / total * 100.0, 1) if total > 0 else None
    macro_p = round(sum(precisions) / len(precisions), 1) if precisions else None
    macro_r = round(sum(recalls) / len(recalls), 1) if recalls else None
    macro_f1 = round(sum(f1s) / len(f1s), 1) if f1s else None

    # Weighted F1
    weighted_sum = sum(
        (per_class[l]["f1_score"] or 0.0) * per_class[l]["support"]
        for l in labels
    )
    weighted_f1 = round(weighted_sum / total, 1) if total > 0 else None

    # Binary Defect Detection (DEFECT = SUSPICIOUS | HALLUCINATED vs NORMAL = VERIFIED)
    tp_bin = sum(
        cm[i][j]
        for i, li in enumerate(labels)
        for j, lj in enumerate(labels)
        if li in ("SUSPICIOUS", "HALLUCINATED") and lj in ("SUSPICIOUS", "HALLUCINATED")
    )
    fp_bin = sum(
        cm[i][j]
        for i, li in enumerate(labels)
        for j, lj in enumerate(labels)
        if li == "VERIFIED" and lj in ("SUSPICIOUS", "HALLUCINATED")
    )
    fn_bin = sum(
        cm[i][j]
        for i, li in enumerate(labels)
        for j, lj in enumerate(labels)
        if li in ("SUSPICIOUS", "HALLUCINATED") and lj == "VERIFIED"
    )
    tn_bin = sum(
        cm[i][j]
        for i, li in enumerate(labels)
        for j, lj in enumerate(labels)
        if li == "VERIFIED" and lj == "VERIFIED"
    )

    bin_p = round(tp_bin / (tp_bin + fp_bin) * 100.0, 1) if (tp_bin + fp_bin) > 0 else None
    bin_r = round(tp_bin / (tp_bin + fn_bin) * 100.0, 1) if (tp_bin + fn_bin) > 0 else None
    bin_f1 = (
        round(2 * bin_p * bin_r / (bin_p + bin_r), 1)
        if (bin_p is not None and bin_r is not None and (bin_p + bin_r) > 0)
        else (0.0 if (bin_p is not None and bin_r is not None) else None)
    )
    bin_acc = round((tp_bin + tn_bin) / total * 100.0, 1) if total > 0 else None

    return {
        "total": total,
        "accuracy": acc,
        "macro_precision": macro_p,
        "macro_recall": macro_r,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "per_class": per_class,
        "confusion_matrix": {"labels": labels, "matrix": cm},
        "binary_defect": {
            "accuracy": bin_acc,
            "precision": bin_p,
            "recall": bin_r,
            "f1_score": bin_f1,
            "support": total,
        },
    }


# =============================================================================
# Split Loader Helper (Group-Level Anti-Leakage Splits)
# =============================================================================

def load_split_info(split_name: str = "all") -> Dict[str, Any]:
    """
    Loads document and sample filter for a given split ('all', 'train', 'dev', 'test').
    Normalizes 'valid' -> 'dev'.
    """
    norm_split = "dev" if split_name == "valid" else split_name
    manifest_path = PROJECT_ROOT / "benchmarks" / "data" / "benchmark_split_manifest.json"
    verified_path = PROJECT_ROOT / "benchmarks" / "data" / "verified_citations_benchmark.json"

    if norm_split == "all":
        total_verified = 0
        if verified_path.exists():
            with open(verified_path, "r", encoding="utf-8") as f:
                total_verified = len(json.load(f))
        return {
            "split": "all",
            "allowed_documents": None,
            "verified_samples_count": total_verified,
            "group_count": 11,
            "sample_percentage": 100.0,
        }

    if not manifest_path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy split manifest tại {manifest_path}. "
            f"Vui lòng chạy: python benchmarks/scripts/split_benchmark.py"
        )

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    summ = manifest["summary_by_split"].get(norm_split)
    if not summ:
        raise ValueError(f"Split không hợp lệ: {norm_split}")

    return {
        "split": norm_split,
        "allowed_documents": set(summ["documents"]),
        "verified_samples_count": summ["sample_count"],
        "group_count": summ["group_count"],
        "sample_percentage": summ["sample_percentage"],
    }


# =============================================================================
# Replay Provider Client for E2E Benchmark (Default Offline Replay)
# =============================================================================

class ReplayAcademicClient(AcademicAPIClient):
    """
    Deterministic replay academic client for offline E2E benchmarks.
    Resolves known seed DOIs and titles without querying external APIs.
    """

    def __init__(self, replay_records_path: Path):
        super().__init__()
        self._source = APISource.CROSSREF
        self._records: Dict[str, ExternalPaperRecord] = {}
        if replay_records_path.exists():
            with open(replay_records_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for k, rec_dict in data.items():
                rec = ExternalPaperRecord(**rec_dict)
                self._records[k] = rec
                if rec.doi:
                    clean_doi = rec.doi.lower().replace("https://doi.org/", "").strip()
                    self._records[f"doi:{clean_doi}"] = rec
                if rec.title:
                    norm_title = "".join(c.lower() for c in rec.title if c.isalnum() or c.isspace()).strip()
                    self._records[f"title:{norm_title}"] = rec

    @property
    def source_name(self) -> APISource:
        return self._source

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        clean = doi.lower().replace("https://doi.org/", "").strip()
        return self._records.get(f"doi:{clean}") or self._records.get(clean)

    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        norm = "".join(c.lower() for c in title if c.isalnum() or c.isspace()).strip()
        if not norm:
            return None
        # Direct key match
        if f"title:{norm}" in self._records:
            return self._records[f"title:{norm}"]
        # Substring / partial match with length guard to avoid matching fabricated titles
        for k, rec in self._records.items():
            if k.startswith("title:"):
                rec_title_norm = k.replace("title:", "")
                if norm in rec_title_norm or rec_title_norm in norm:
                    len_ratio = min(len(norm), len(rec_title_norm)) / max(1, max(len(norm), len(rec_title_norm)))
                    if len_ratio >= 0.85:
                        return rec
        return None


# =============================================================================
# Mode 1: Extraction / Parser Benchmark
# =============================================================================

class ExtractionBenchmark:
    """
    Stage 1 Parser and Citation Mapper Benchmark.
    Runs real PDFExtractor, ReferenceListParser, InTextParser, and CitationMapper.
    Compares against ground-truth annotations dynamically for annotated files.
    Clearly marks unannotated files (arXiv) as N/A for extraction accuracy.
    """

    def __init__(
        self,
        pdf_dir: Path,
        ground_truth_path: Path,
        output_dir: Path,
        quick_mode: bool = False,
        split: str = "all",
    ):
        self.pdf_dir = Path(pdf_dir)
        self.ground_truth_path = Path(ground_truth_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.quick_mode = quick_mode
        self.split_info = load_split_info(split)
        self.split = self.split_info["split"]

        self.extractor = PDFExtractor()
        self.ref_parser = ReferenceListParser()
        self.intext_parser = InTextParser()
        self.mapper = CitationMapper()
        self.fuzzy = FuzzyMatcher()

    def run(self) -> Dict[str, Any]:
        print("\n" + "=" * 70)
        print(f"📂 [MODE 1] CHẠY BENCHMARK: PARSER & EXTRACTION (TẦNG 1) | SPLIT: {self.split.upper()}")
        print("=" * 70)

        # 1. Load Ground Truth
        with open(self.ground_truth_path, "r", encoding="utf-8") as f:
            gt_data = json.load(f)
        gt_by_doc = {d["document_id"]: d for d in gt_data if d.get("document_id")}

        # 2. Collect PDF files (filtered by split if specified)
        all_pdfs = sorted(list(self.pdf_dir.glob("*.pdf")))
        allowed_docs = self.split_info["allowed_documents"]
        if allowed_docs is not None:
            all_pdfs = [p for p in all_pdfs if p.name in allowed_docs]

        synthetic_pdfs = [p for p in all_pdfs if p.name.startswith("synthetic_essay_")]
        arxiv_pdfs = [p for p in all_pdfs if not p.name.startswith("synthetic_essay_")]

        if self.quick_mode:
            eval_pdfs = synthetic_pdfs[:3] + arxiv_pdfs[:2]
            print("⚡ Quick Mode: Chạy tối đa 3 synthetic + 2 arXiv files")
        else:
            eval_pdfs = synthetic_pdfs + arxiv_pdfs

        print(f"📄 Tìm thấy tổng cộng {len(eval_pdfs)} PDF ({len(synthetic_pdfs)} synthetic + {len(arxiv_pdfs)} arXiv) cho split='{self.split}'.")

        file_rows = []
        annotated_eval = []
        t_start = time.perf_counter()

        for idx, pdf_path in enumerate(eval_pdfs, 1):
            gt_doc = gt_by_doc.get(pdf_path.name)
            is_synthetic = pdf_path.name.startswith("synthetic_essay_")

            # Stage 1 Execution
            t0 = time.perf_counter()
            doc = self.extractor.extract_from_file(str(pdf_path))
            t_extract_ms = (time.perf_counter() - t0) * 1000.0

            t0 = time.perf_counter()
            parsed_refs = self.ref_parser.parse_references(doc.references_raw_text or "")
            t_ref_ms = (time.perf_counter() - t0) * 1000.0

            t0 = time.perf_counter()
            parsed_intexts = self.intext_parser.parse(doc.body_text or "", style=doc.detected_style)
            t_intext_ms = (time.perf_counter() - t0) * 1000.0

            t0 = time.perf_counter()
            mapping = self.mapper.map_citations(parsed_intexts, parsed_refs, style=doc.detected_style)
            t_map_ms = (time.perf_counter() - t0) * 1000.0

            t_parser_total_ms = t_extract_ms + t_ref_ms + t_intext_ms + t_map_ms

            # Ground truth verification (if annotated)
            has_gt = bool(is_synthetic and gt_doc and gt_doc.get("citations"))
            ref_prec, ref_rec, ref_f1 = None, None, None
            intext_prec, intext_rec, intext_f1 = None, None, None
            ghost_tp, ghost_fp, ghost_fn, ghost_tn = None, None, None, None

            if has_gt:
                gt_cits = gt_doc["citations"]
                expected_refs = [c for c in gt_cits if c.get("raw_reference")]
                matched_gt_ref_ids = set()
                matched_parsed_ref_ids = set()

                for p_ref in parsed_refs:
                    p_title = (p_ref.title or "").strip().lower()
                    p_doi = (p_ref.doi or "").strip().lower()
                    for e_ref in expected_refs:
                        cid = e_ref["citation_id"]
                        if cid in matched_gt_ref_ids:
                            continue
                        e_doi = (e_ref.get("expected_doi") or "").lower()
                        e_ref_text = (e_ref.get("raw_reference") or "").lower()
                        e_marker = (e_ref.get("marker") or "").strip("[] ")
                        marker_match = bool(p_ref.ref_id and e_marker and p_ref.ref_id == e_marker)
                        doi_match = bool(p_doi and e_doi and p_doi in e_doi)
                        title_match = bool(p_title and len(p_title) > 8 and p_title in e_ref_text)
                        if marker_match or doi_match or title_match:
                            matched_gt_ref_ids.add(cid)
                            matched_parsed_ref_ids.add(p_ref.ref_id)
                            break

                tp_ref = len(matched_gt_ref_ids)
                fp_ref = max(0, len(parsed_refs) - len(matched_parsed_ref_ids))
                fn_ref = max(0, len(expected_refs) - tp_ref)
                ref_prec = round(tp_ref / (tp_ref + fp_ref) * 100.0, 1) if (tp_ref + fp_ref) > 0 else 0.0
                ref_rec = round(tp_ref / (tp_ref + fn_ref) * 100.0, 1) if (tp_ref + fn_ref) > 0 else 0.0
                ref_f1 = (
                    round(2 * ref_prec * ref_rec / (ref_prec + ref_rec), 1)
                    if (ref_prec + ref_rec) > 0
                    else 0.0
                )

                expected_markers = {c.get("marker", "").strip() for c in gt_cits if c.get("marker")}
                parsed_markers = {it.citation.marker.strip() for it in parsed_intexts if it.citation and it.citation.marker}
                tp_intext = len(expected_markers.intersection(parsed_markers))
                fp_intext = len(parsed_markers - expected_markers)
                fn_intext = len(expected_markers - parsed_markers)
                intext_prec = round(tp_intext / (tp_intext + fp_intext) * 100.0, 1) if (tp_intext + fp_intext) > 0 else 0.0
                intext_rec = round(tp_intext / (tp_intext + fn_intext) * 100.0, 1) if (tp_intext + fn_intext) > 0 else 0.0
                intext_f1 = (
                    round(2 * intext_prec * intext_rec / (intext_prec + intext_rec), 1)
                    if (intext_prec + intext_rec) > 0
                    else 0.0
                )

                expected_ghost_markers = {
                    c.get("marker", "").strip()
                    for c in gt_cits
                    if c.get("hallucination_type") == "TYPE_4_GHOST_CITATION" or c.get("raw_reference") is None
                }
                detected_ghost_markers = {g.marker.strip() for g in mapping.ghost_citations if g.marker}
                ghost_tp = len(expected_ghost_markers.intersection(detected_ghost_markers))
                ghost_fp = len(detected_ghost_markers - expected_ghost_markers)
                ghost_fn = len(expected_ghost_markers - detected_ghost_markers)
                ghost_tn = len(expected_markers - expected_ghost_markers - detected_ghost_markers)

                annotated_eval.append({
                    "doc_id": pdf_path.name,
                    "tp_ref": tp_ref,
                    "fp_ref": fp_ref,
                    "fn_ref": fn_ref,
                    "tp_intext": tp_intext,
                    "fp_intext": fp_intext,
                    "fn_intext": fn_intext,
                    "ghost_tp": ghost_tp,
                    "ghost_fp": ghost_fp,
                    "ghost_fn": ghost_fn,
                    "ghost_tn": ghost_tn,
                })

            file_rows.append({
                "file_idx": idx,
                "document_id": pdf_path.name,
                "cohort": "Annotated Synthetic" if has_gt else "Unannotated arXiv",
                "pages": doc.total_pages,
                "refs_extracted": len(parsed_refs),
                "intexts_extracted": len(parsed_intexts),
                "mapped_citations": len(mapping.mapped_citations),
                "ghost_citations": len(mapping.ghost_citations),
                "orphan_references": len(mapping.orphan_references),
                "mapping_rate": round(mapping.mapping_rate * 100.0, 1),
                "ref_f1": ref_f1,
                "intext_f1": intext_f1,
                "t_extract_ms": round(t_extract_ms, 2),
                "t_ref_ms": round(t_ref_ms, 2),
                "t_intext_ms": round(t_intext_ms, 2),
                "t_map_ms": round(t_map_ms, 2),
                "t_parser_total_ms": round(t_parser_total_ms, 2),
            })

            ref_f1_str = format_metric(ref_f1)
            print(
                f"[{idx:02d}/{len(eval_pdfs):02d}] {pdf_path.name[:38]:<38} | "
                f"Cohort: {('SYN' if has_gt else 'ARX'):>3} | "
                f"Refs: {len(parsed_refs):>3} | Intext: {len(parsed_intexts):>3} | "
                f"MapRate: {mapping.mapping_rate*100.0:>5.1f}% | "
                f"Ref-F1: {ref_f1_str:>5} | Time: {t_parser_total_ms:>6.2f}ms"
            )

        total_elapsed_sec = round(time.perf_counter() - t_start, 2)

        num_annotated = len(annotated_eval)
        num_unannotated = len(eval_pdfs) - num_annotated
        if num_annotated > 0:
            tot_tp_ref = sum(x["tp_ref"] for x in annotated_eval)
            tot_fp_ref = sum(x["fp_ref"] for x in annotated_eval)
            tot_fn_ref = sum(x["fn_ref"] for x in annotated_eval)
            macro_ref_p = round(tot_tp_ref / (tot_tp_ref + tot_fp_ref) * 100.0, 1) if (tot_tp_ref + tot_fp_ref) > 0 else 0.0
            macro_ref_r = round(tot_tp_ref / (tot_tp_ref + tot_fn_ref) * 100.0, 1) if (tot_tp_ref + tot_fn_ref) > 0 else 0.0
            macro_ref_f1 = round(2 * macro_ref_p * macro_ref_r / (macro_ref_p + macro_ref_r), 1) if (macro_ref_p + macro_ref_r) > 0 else 0.0

            tot_tp_it = sum(x["tp_intext"] for x in annotated_eval)
            tot_fp_it = sum(x["fp_intext"] for x in annotated_eval)
            tot_fn_it = sum(x["fn_intext"] for x in annotated_eval)
            macro_it_p = round(tot_tp_it / (tot_tp_it + tot_fp_it) * 100.0, 1) if (tot_tp_it + tot_fp_it) > 0 else 0.0
            macro_it_r = round(tot_tp_it / (tot_tp_it + tot_fn_it) * 100.0, 1) if (tot_tp_it + tot_fn_it) > 0 else 0.0
            macro_it_f1 = round(2 * macro_it_p * macro_it_r / (macro_it_p + macro_it_r), 1) if (macro_it_p + macro_it_r) > 0 else 0.0

            tot_tp_gh = sum(x["ghost_tp"] for x in annotated_eval)
            tot_fp_gh = sum(x["ghost_fp"] for x in annotated_eval)
            tot_fn_gh = sum(x["ghost_fn"] for x in annotated_eval)
            macro_gh_p = round(tot_tp_gh / (tot_tp_gh + tot_fp_gh) * 100.0, 1) if (tot_tp_gh + tot_fp_gh) > 0 else 0.0
            macro_gh_r = round(tot_tp_gh / (tot_tp_gh + tot_fn_gh) * 100.0, 1) if (tot_tp_gh + tot_fn_gh) > 0 else 0.0
            macro_gh_f1 = round(2 * macro_gh_p * macro_gh_r / (macro_gh_p + macro_gh_r), 1) if (macro_gh_p + macro_gh_r) > 0 else 0.0
        else:
            macro_ref_p, macro_ref_r, macro_ref_f1 = None, None, None
            macro_it_p, macro_it_r, macro_it_f1 = None, None, None
            macro_gh_p, macro_gh_r, macro_gh_f1 = None, None, None

        latencies = [r["t_parser_total_ms"] for r in file_rows]
        lat_sorted = sorted(latencies)
        avg_lat = round(sum(latencies) / len(latencies), 2)
        med_lat = round(lat_sorted[len(lat_sorted) // 2], 2)
        min_lat = round(min(latencies), 2)
        max_lat = round(max(latencies), 2)
        p95_lat = round(lat_sorted[min(int(0.95 * len(lat_sorted)), len(lat_sorted) - 1)], 2)

        breakdown = {
            "pdf_layout_extraction_ms": round(sum(r["t_extract_ms"] for r in file_rows) / len(file_rows), 2),
            "reference_parsing_ms": round(sum(r["t_ref_ms"] for r in file_rows) / len(file_rows), 2),
            "intext_parsing_ms": round(sum(r["t_intext_ms"] for r in file_rows) / len(file_rows), 2),
            "citation_mapping_ms": round(sum(r["t_map_ms"] for r in file_rows) / len(file_rows), 2),
        }

        cohort_desc = f"{num_annotated} annotated synthetic essays (split={self.split})"
        results = {
            "benchmark_mode": "extraction",
            "metadata": {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "split": self.split,
                "verified_benchmark_samples": self.split_info["verified_samples_count"],
                "total_documents": len(eval_pdfs),
                "labeled_documents_count": num_annotated,
                "unlabeled_documents_count": num_unannotated,
                "executed_stages": ["Tầng 1 (Layout, RefParser, InTextParser, CitationMapper)"],
                "data_provenance": f"{num_annotated} Synthetic Controlled PDFs (ground-truth annotated) + {num_unannotated} Real arXiv Research Papers (split={self.split})",
                "limitations": f"Accuracy/Recall/F1 metrics are evaluated strictly on annotated synthetic cohort ({num_annotated} documents in split={self.split}). arXiv papers lack full reference-list ground truth, so their extraction accuracy is reported as N/A.",
                "total_elapsed_sec": total_elapsed_sec,
            },
            "annotated_extraction_metrics": {
                "reference_extraction": {
                    "precision": macro_ref_p,
                    "recall": macro_ref_r,
                    "f1_score": macro_ref_f1,
                    "cohort": cohort_desc,
                },
                "intext_extraction": {
                    "precision": macro_it_p,
                    "recall": macro_it_r,
                    "f1_score": macro_it_f1,
                    "cohort": cohort_desc,
                },
                "ghost_citation_detection": {
                    "precision": macro_gh_p,
                    "recall": macro_gh_r,
                    "f1_score": macro_gh_f1,
                    "cohort": cohort_desc,
                },
            },
            "unannotated_arxiv_status": {
                "status": "N/A",
                "reason": f"Missing full reference-list ground truth annotations for {num_unannotated} arXiv files.",
            },
            "parser_latency": {
                "avg_ms": avg_lat,
                "median_ms": med_lat,
                "min_ms": min_lat,
                "max_ms": max_lat,
                "p95_ms": p95_lat,
                "breakdown_ms": breakdown,
                "note": "Parser/Extraction stage only. Does NOT include Provider API lookup, Embedding/NLI, or Decision Engine latency.",
            },
            "file_results": file_rows,
        }

        self._write_reports(results)
        return results

    def _write_reports(self, res: Dict[str, Any]) -> None:
        json_path = self.output_dir / "extraction_summary.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)

        csv_path = self.output_dir / "extraction_results.csv"
        headers = [
            "file_idx", "document_id", "cohort", "pages", "refs_extracted",
            "intexts_extracted", "mapped_citations", "ghost_citations", "orphan_references",
            "mapping_rate", "ref_f1", "intext_f1", "t_extract_ms", "t_ref_ms", "t_intext_ms",
            "t_map_ms", "t_parser_total_ms"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
            w.writeheader()
            for r in res["file_results"]:
                w.writerow(r)

        md_path = self.output_dir / "extraction_benchmark_report.md"
        meta = res["metadata"]
        ext = res["annotated_extraction_metrics"]
        lat = res["parser_latency"]

        md_content = f"""# Báo cáo Thực nghiệm: Parser & Extraction Benchmark (Tầng 1)

**Chế độ Benchmark:** `Mode 1: Extraction & Parsing`  
**Phân tập Đánh giá (Split):** `{meta['split'].upper()}` ({meta['verified_benchmark_samples']} verified benchmark samples)  
**Ngày thực nghiệm:** {meta['timestamp']}  
**Tổng số tài liệu:** {meta['total_documents']} files ({meta['labeled_documents_count']} Synthetic có nhãn + {meta['unlabeled_documents_count']} arXiv thực tế)  
**Tầng hệ thống đã chạy:** {', '.join(meta['executed_stages'])}  
**Nguồn dữ liệu:** {meta['data_provenance']}  
**Giới hạn thực nghiệm:** {meta['limitations']}  

---

## 1. Kết quả Bóc tách Đối chứng với Ground Truth (Trên tập có nhãn)

> [!NOTE]
> Các chỉ số dưới đây được tính toán động (dynamically evaluated) trên tập {meta['labeled_documents_count']} synthetic essays đã được gắn nhãn ground truth đầy đủ (split=`{meta['split']}`). {meta['unlabeled_documents_count']} bài arXiv thực tế không có nhãn ground truth ở cấp toàn bộ reference list nên chỉ số accuracy đối chứng được trả về **N/A**.

| Hạng mục Bóc tách | Precision | Recall | F1-Score | Đối tượng đánh giá |
| :--- | :---: | :---: | :---: | :--- |
| **Reference List Parsing** | **{format_metric(ext['reference_extraction']['precision'])}** | **{format_metric(ext['reference_extraction']['recall'])}** | **{format_metric(ext['reference_extraction']['f1_score'])}** | {ext['reference_extraction']['cohort']} |
| **In-Text Claims Parsing** | **{format_metric(ext['intext_extraction']['precision'])}** | **{format_metric(ext['intext_extraction']['recall'])}** | **{format_metric(ext['intext_extraction']['f1_score'])}** | {ext['intext_extraction']['cohort']} |
| **Ghost Citation Detection (Type 4)** | **{format_metric(ext['ghost_citation_detection']['precision'])}** | **{format_metric(ext['ghost_citation_detection']['recall'])}** | **{format_metric(ext['ghost_citation_detection']['f1_score'])}** | {ext['ghost_citation_detection']['cohort']} |
| **{meta['unlabeled_documents_count']} bài Real arXiv Papers** | *N/A* | *N/A* | *N/A* | {res['unannotated_arxiv_status']['reason']} |

---

## 2. Thống kê Độ trễ Bóc tách (Parser Latency Breakdown)

> [!WARNING]
> Bảng độ trễ dưới đây **CHỈ ĐO TẦNG 1 (Bóc tách Layout, Regex và Ghép cặp lưỡng phân)**. Không gọi đây là độ trễ End-to-End vì chưa thực hiện tra cứu API đa CSDL và so sánh Neuro Similarity/NLI.

| Phân đoạn Tầng 1 | Thời gian Trung bình (ms) |
| :--- | :---: |
| **Trích xuất Layout PDF (PyMuPDF)** | {lat['breakdown_ms']['pdf_layout_extraction_ms']} ms |
| **Parse danh mục References (Regex)** | {lat['breakdown_ms']['reference_parsing_ms']} ms |
| **Parse In-Text Citations & Claims** | {lat['breakdown_ms']['intext_parsing_ms']} ms |
| **Ghép cặp Lưỡng phân (CitationMapper)** | {lat['breakdown_ms']['citation_mapping_ms']} ms |
| **Độ trễ Parser trung bình mỗi file** | **{lat['avg_ms']} ms** |
| **Độ trễ trung vị (Median)** | {lat['median_ms']} ms |
| **Phân vị P95** | {lat['p95_ms']} ms |
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        print(f"📄 Đã xuất báo cáo Extraction: {md_path}")


# =============================================================================
# Mode 2: Decision Engine Benchmark
# =============================================================================

class DecisionBenchmark:
    """
    Evaluates Decision Engine using immutable fixtures with clear provenance.
    Strictly forbids synthesizing evidence based on expected labels at runtime.
    """

    def __init__(
        self,
        fixtures_path: Path,
        output_dir: Path,
        split: str = "all",
    ):
        self.fixtures_path = Path(fixtures_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.split_info = load_split_info(split)
        self.split = self.split_info["split"]
        self.engine = NeuroSymbolicRuleEngine()

    def _filter_fixtures_by_split(self, fixtures: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        allowed_docs = self.split_info["allowed_documents"]
        if allowed_docs is None or self.split == "all":
            return fixtures

        filtered = []
        for fix in fixtures:
            case_id = fix.get("case_id", "")
            m = re.search(r"_(\d+)$", case_id)
            idx_num = int(m.group(1)) if m else 1
            if case_id.startswith("DEC_UNVER_"):
                if self.split == "train" and idx_num in (1, 2, 3):
                    filtered.append(fix)
                elif self.split == "dev" and idx_num == 4:
                    filtered.append(fix)
                elif self.split == "test" and idx_num == 5:
                    filtered.append(fix)
            else:
                doc_name = f"synthetic_essay_{idx_num:02d}.pdf"
                if doc_name in allowed_docs:
                    filtered.append(fix)
        return filtered

    def run(self) -> Dict[str, Any]:
        print("\n" + "=" * 70)
        print(f"🧠 [MODE 2] CHẠY BENCHMARK: DECISION ENGINE (NEURO-SYMBOLIC RULES) | SPLIT: {self.split.upper()}")
        print("=" * 70)

        if not self.fixtures_path.exists():
            raise FileNotFoundError(
                f"Không tìm thấy file fixtures tại: {self.fixtures_path}\n"
                f"Vui lòng chạy: python benchmarks/scripts/generate_decision_fixtures.py"
            )

        with open(self.fixtures_path, "r", encoding="utf-8") as f:
            all_fixtures = json.load(f)

        fixtures = self._filter_fixtures_by_split(all_fixtures)
        print(f"📦 Đã nạp {len(fixtures)} decision fixtures (split='{self.split}') với provenance độc lập.")

        eval_rows = []
        eval_items = []
        error_type_stats = {
            "NONE": {"correct": 0, "support": 0},
            "TYPE_1_FABRICATED": {"correct": 0, "support": 0},
            "TYPE_2_METADATA_MISMATCH": {"correct": 0, "support": 0},
            "TYPE_3_CONTEXT_MISMATCH": {"correct": 0, "support": 0},
            "TYPE_4_GHOST_CITATION": {"correct": 0, "support": 0},
        }

        latencies_ms = []
        t_start = time.perf_counter()

        for idx, fix in enumerate(fixtures, 1):
            inp = fix["input"]
            gt = fix["ground_truth"]
            prov = fix.get("provenance", {})

            ref_data = inp["reference"]
            ref = ReferenceEntry(**ref_data)
            intexts = [InTextCitation(**it) for it in inp.get("in_text_citations", [])]

            v_res = None
            if inp.get("verification_result"):
                vr = dict(inp["verification_result"])
                if vr.get("metadata_comparison"):
                    vr["metadata_comparison"] = MetadataComparisonResult(**vr["metadata_comparison"])
                v_res = VerificationResult(**vr)

            s_res = SimilarityResult(**inp["similarity_result"]) if inp.get("similarity_result") else None
            n_res = NLIResult(**inp["nli_result"]) if inp.get("nli_result") else None

            d_input = DecisionInput(
                reference=ref,
                in_text_citations=intexts,
                verification_result=v_res,
                similarity_result=s_res,
                nli_result=n_res,
                is_orphan=inp.get("is_orphan", False),
                is_ghost=inp.get("is_ghost", False),
            )

            t0 = time.perf_counter()
            dec = self.engine.evaluate(d_input)
            t_ms = (time.perf_counter() - t0) * 1000.0
            latencies_ms.append(t_ms)

            pred_label, pred_type = normalize_verdict_and_type(dec)
            exp_label = gt.get("expected_verdict", "VERIFIED")
            exp_type = gt.get("expected_error_type", "NONE")

            match_label = (pred_label == exp_label)
            match_type = (pred_type == exp_type)

            eval_items.append({
                "case_id": fix["case_id"],
                "gt_label": exp_label,
                "pred_label": pred_label,
                "gt_type": exp_type,
                "pred_type": pred_type,
                "match": (match_label and match_type),
            })

            if exp_type in error_type_stats:
                error_type_stats[exp_type]["support"] += 1
                if match_type:
                    error_type_stats[exp_type]["correct"] += 1

            eval_rows.append({
                "case_id": fix["case_id"],
                "provenance_type": prov.get("provenance_type", "unknown"),
                "provenance_source": prov.get("source", "unknown"),
                "gt_label": exp_label,
                "pred_label": pred_label,
                "gt_type": exp_type,
                "pred_type": pred_type,
                "rule_id": dec.rule_id,
                "match": match_label and match_type,
                "decision_time_ms": round(t_ms, 3),
            })

        total_elapsed_sec = round(time.perf_counter() - t_start, 2)

        labels = ["VERIFIED", "SUSPICIOUS", "HALLUCINATED", "UNVERIFIABLE"]
        metrics = calculate_classification_metrics(eval_items, labels)

        error_type_perf = {}
        for et, s in error_type_stats.items():
            sup = s["support"]
            corr = s["correct"]
            acc = round(corr / sup * 100.0, 1) if sup > 0 else None
            error_type_perf[et] = {"support": sup, "correct": corr, "accuracy": acc}

        avg_lat = round(sum(latencies_ms) / len(latencies_ms), 3) if latencies_ms else 0.0
        med_lat = round(sorted(latencies_ms)[len(latencies_ms) // 2], 3) if latencies_ms else 0.0
        p95_lat = round(sorted(latencies_ms)[min(int(0.95 * len(latencies_ms)), len(latencies_ms) - 1)], 3) if latencies_ms else 0.0

        print(f"⏱️ Tổng thời gian chạy {len(fixtures)} cases: {total_elapsed_sec}s (Mean: {avg_lat}ms/decision)")
        print(f"🎯 Accuracy: {format_metric(metrics['accuracy'])} | Macro F1: {format_metric(metrics['macro_f1'])} | Binary F1: {format_metric(metrics['binary_defect']['f1_score'])}")

        results = {
            "benchmark_mode": "decision",
            "metadata": {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "split": self.split,
                "total_fixtures": len(fixtures),
                "labeled_fixtures_count": len(fixtures),
                "executed_stages": ["Tầng 4 (NeuroSymbolicRuleEngine)"],
                "data_provenance": f"{len(fixtures)} Pre-recorded & Frozen Fixtures (split={self.split}; Control, Fabricated 404, Mutated Metadata, Contradictory Claims, Ghosts, Orphans, Unverifiable)",
                "limitations": "Evaluates symbolic rule reasoning against pre-recorded evidence fixtures without calling external APIs at runtime.",
                "total_elapsed_sec": total_elapsed_sec,
            },
            "classification": metrics,
            "error_type_performance": error_type_perf,
            "decision_latency": {
                "avg_ms": avg_lat,
                "median_ms": med_lat,
                "p95_ms": p95_lat,
            },
            "eval_rows": eval_rows,
        }

        self._write_reports(results)
        return results

    def _write_reports(self, res: Dict[str, Any]) -> None:
        json_path = self.output_dir / "decision_summary.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)

        csv_path = self.output_dir / "decision_results.csv"
        headers = [
            "case_id", "provenance_type", "provenance_source", "gt_label",
            "pred_label", "gt_type", "pred_type", "rule_id", "match", "decision_time_ms"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
            w.writeheader()
            for r in res["eval_rows"]:
                w.writerow(r)

        md_path = self.output_dir / "decision_benchmark_report.md"
        meta = res["metadata"]
        c = res["classification"]
        et = res["error_type_performance"]
        lat = res["decision_latency"]
        cm = c["confusion_matrix"]["matrix"]
        pc = c["per_class"]

        md_content = f"""# Báo cáo Thực nghiệm: Decision Engine Benchmark (Tầng 4)

**Chế độ Benchmark:** `Mode 2: Decision Rule Engine`  
**Phân tập Đánh giá (Split):** `{meta['split'].upper()}`  
**Ngày thực nghiệm:** {meta['timestamp']}  
**Tổng số mẫu kiểm thử:** {meta['total_fixtures']} fixtures  
**Nguồn gốc dữ liệu (Provenance):** {meta['data_provenance']}  
**Giới hạn thực nghiệm:** {meta['limitations']}  

---

## 1. Bảng Chỉ số Phân loại Tổng thể

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Overall Accuracy** | **{format_metric(c['accuracy'])}** | Tỷ lệ dự đoán đúng chính xác nhãn |
| **Multi-Class Macro F1-Score** | **{format_metric(c['macro_f1'])}** | Trung bình F1 của 4 lớp nhãn |
| **Weighted Average F1-Score** | **{format_metric(c['weighted_f1'])}** | F1 có trọng số theo support |
| **Binary Defect Detection F1-Score** | **{format_metric(c['binary_defect']['f1_score'])}** | Phát hiện sai phạm học thuật (SUSPICIOUS + HALLUCINATED) |
| **Độ trễ trung bình mỗi phán quyết** | **{lat['avg_ms']} ms** | Quyết định dựa trên luật biểu tượng |

---

## 2. Ma trận Nhầm lẫn (Confusion Matrix)

| Ground Truth \\ Predicted | VERIFIED | SUSPICIOUS | HALLUCINATED | UNVERIFIABLE | Support |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **VERIFIED (Thực tế)** | **{cm[0][0]}** | {cm[0][1]} | {cm[0][2]} | {cm[0][3]} | {pc['VERIFIED']['support']} |
| **SUSPICIOUS (Thực tế)** | {cm[1][0]} | **{cm[1][1]}** | {cm[1][2]} | {cm[1][3]} | {pc['SUSPICIOUS']['support']} |
| **HALLUCINATED (Thực tế)** | {cm[2][0]} | {cm[2][1]} | **{cm[2][2]}** | {cm[2][3]} | {pc['HALLUCINATED']['support']} |
| **UNVERIFIABLE (Thực tế)** | {cm[3][0]} | {cm[3][1]} | {cm[3][2]} | **{cm[3][3]}** | {pc['UNVERIFIABLE']['support']} |

---

## 3. Độ Chính xác theo từng Loại Sai phạm Học thuật

| Loại Sai phạm (Hallucination Type) | Số mẫu | Đoán đúng | Độ chính xác (%) |
| :--- | :---: | :---: | :---: |
| **Control (Nguồn chuẩn xác)** | {et['NONE']['support']} | {et['NONE']['correct']} | **{format_metric(et['NONE']['accuracy'])}** |
| **Type 1: Nguồn Bịa đặt (Fabricated)** | {et['TYPE_1_FABRICATED']['support']} | {et['TYPE_1_FABRICATED']['correct']} | **{format_metric(et['TYPE_1_FABRICATED']['accuracy'])}** |
| **Type 2: Lệch Siêu dữ liệu (Metadata Mismatch)** | {et['TYPE_2_METADATA_MISMATCH']['support']} | {et['TYPE_2_METADATA_MISMATCH']['correct']} | **{format_metric(et['TYPE_2_METADATA_MISMATCH']['accuracy'])}** |
| **Type 3: Sai Ngữ cảnh (Context Mismatch)** | {et['TYPE_3_CONTEXT_MISMATCH']['support']} | {et['TYPE_3_CONTEXT_MISMATCH']['correct']} | **{format_metric(et['TYPE_3_CONTEXT_MISMATCH']['accuracy'])}** |
| **Type 4: Trích dẫn Ma (Ghost Citation)** | {et['TYPE_4_GHOST_CITATION']['support']} | {et['TYPE_4_GHOST_CITATION']['correct']} | **{format_metric(et['TYPE_4_GHOST_CITATION']['accuracy'])}** |
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        print(f"📄 Đã xuất báo cáo Decision: {md_path}")


# =============================================================================
# Mode 3: End-to-End Benchmark
# =============================================================================

class EndToEndBenchmark:
    """
    Runs the complete VeriCite pipeline across all 4 stages:
    Stage 1: Parser (PDFExtractor, ReferenceListParser, InTextParser, CitationMapper)
    Stage 2: Provider (VerificationService via Offline Replay or Explicit Live APIs)
    Stage 3: Neuro Similarity & NLI (SimilarityChecker & NLIChecker)
    Stage 4: Decision Engine (Rules, Explainability, Scoring)
    """

    def __init__(
        self,
        pdf_dir: Path,
        ground_truth_path: Path,
        replay_records_path: Path,
        output_dir: Path,
        live_mode: bool = False,
        max_citations: int = 5,
        rate_limit_delay: float = 1.0,
        quick_mode: bool = False,
        split: str = "all",
    ):
        self.pdf_dir = Path(pdf_dir)
        self.ground_truth_path = Path(ground_truth_path)
        self.replay_records_path = Path(replay_records_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.live_mode = live_mode
        self.max_citations = max_citations
        self.rate_limit_delay = rate_limit_delay
        self.quick_mode = quick_mode
        self.split_info = load_split_info(split)
        self.split = self.split_info["split"]

        self.settings = get_settings()

        if self.live_mode:
            print("🌐 [LIVE MODE ENABLED] Tra cứu API bên ngoài có giới hạn & rate-limit.")
            self.verification_service = VerificationService(settings=self.settings)
        else:
            print("🔒 [OFFLINE REPLAY MODE] Sử dụng recorded replay cache (Không gọi API trực tiếp).")
            replay_client = ReplayAcademicClient(self.replay_records_path)
            from unittest.mock import MagicMock
            mock_cache = MagicMock()
            mock_cache.get.return_value = None
            offline_settings = self.settings.model_copy(
                update={
                    "ENABLE_VN_LOCAL": False,
                    "ENABLE_DOAJ": False,
                    "ENABLE_CORE": False,
                }
            )
            self.verification_service = VerificationService(
                settings=offline_settings,
                cache_manager=mock_cache,
                crossref=replay_client,
                semantic_scholar=replay_client,
                openalex=replay_client,
            )

        self.pipeline = DocumentPipelineService(
            settings=self.settings,
            verification_service=self.verification_service,
        )

    def run(self) -> Dict[str, Any]:
        print("\n" + "=" * 70)
        mode_label = "LIVE API" if self.live_mode else "OFFLINE REPLAY / FIXTURES"
        print(f"🚀 [MODE 3] CHẠY BENCHMARK: END-TO-END PIPELINE ({mode_label}) | SPLIT: {self.split.upper()}")
        print("=" * 70)

        with open(self.ground_truth_path, "r", encoding="utf-8") as f:
            gt_data = json.load(f)
        gt_by_doc = {d["document_id"]: d for d in gt_data if d.get("document_id")}

        all_pdfs = sorted(list(self.pdf_dir.glob("*.pdf")))
        allowed_docs = self.split_info["allowed_documents"]
        if allowed_docs is not None:
            all_pdfs = [p for p in all_pdfs if p.name in allowed_docs]

        synthetic_pdfs = [p for p in all_pdfs if p.name.startswith("synthetic_essay_")]
        arxiv_pdfs = [p for p in all_pdfs if not p.name.startswith("synthetic_essay_")]

        if self.quick_mode:
            eval_pdfs = synthetic_pdfs[:3] + arxiv_pdfs[:2]
            print("⚡ Quick Mode: Chạy tối đa 3 synthetic + 2 arXiv files")
        else:
            eval_pdfs = synthetic_pdfs + arxiv_pdfs

        file_rows = []
        eval_items = []
        live_query_logs = []
        t_suite_start = time.perf_counter()

        for idx, pdf_path in enumerate(eval_pdfs, 1):
            gt_doc = gt_by_doc.get(pdf_path.name)
            is_synthetic = pdf_path.name.startswith("synthetic_essay_")
            has_gt = bool(is_synthetic and gt_doc and gt_doc.get("citations"))

            print(f"[{idx:02d}/{len(eval_pdfs):02d}] Bắt đầu xử lý: {pdf_path.name[:45]}")

            # Stage 1: Extraction
            t0 = time.perf_counter()
            doc = self.pipeline.pdf_extractor.extract_from_file(str(pdf_path))
            parsed_refs = self.pipeline.ref_parser.parse_references(doc.references_raw_text or "")
            parsed_intexts = self.pipeline.intext_parser.parse(doc.body_text or "", style=doc.detected_style)
            mapping = self.pipeline.citation_mapper.map_citations(parsed_intexts, parsed_refs, style=doc.detected_style)
            t_stage1_ms = (time.perf_counter() - t0) * 1000.0

            # Stage 2: Verification (Provider Lookup)
            t0 = time.perf_counter()
            verification_results = {}
            target_refs = parsed_refs[:self.max_citations] if (self.live_mode or self.quick_mode) else parsed_refs

            for ref in target_refs:
                if self.live_mode:
                    time.sleep(self.rate_limit_delay)
                    live_query_logs.append({
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "doc_id": pdf_path.name,
                        "ref_id": ref.ref_id,
                        "query": ref.doi or ref.title,
                    })
                v_res = self.verification_service.verify_reference(ref)
                verification_results[ref.ref_id] = v_res
            t_stage2_ms = (time.perf_counter() - t0) * 1000.0

            # Stage 3: Semantic Similarity & NLI
            t0 = time.perf_counter()
            similarity_results = {}
            nli_results = {}

            intext_by_ref = {}
            for cit in mapping.mapped_citations:
                if cit.matched_ref_id:
                    intext_by_ref.setdefault(cit.matched_ref_id, []).append(cit)

            for ref in target_refs:
                v_res = verification_results.get(ref.ref_id)
                matched_cits = intext_by_ref.get(ref.ref_id, [])
                if v_res and v_res.abstract_text and matched_cits:
                    claim_texts = [
                        c.claim_sentence.strip()
                        for c in matched_cits
                        if c.claim_sentence and len(c.claim_sentence.strip()) > 10
                    ]
                    if claim_texts:
                        claim = max(claim_texts, key=len)
                        s_res = self.pipeline.similarity_checker.compute_similarity_chunked(
                            claim, v_res.abstract_text
                        )
                        similarity_results[ref.ref_id] = s_res
                        if (
                            self.pipeline.nli_checker
                            and s_res.similarity_score >= self.pipeline.similarity_checker._threshold_low
                        ):
                            n_res = self.pipeline.nli_checker.check_entailment(
                                premise=s_res.best_matching_chunk or v_res.abstract_text,
                                hypothesis=claim,
                            )
                            nli_results[ref.ref_id] = n_res
            t_stage3_ms = (time.perf_counter() - t0) * 1000.0

            # Stage 4: Decision Engine
            t0 = time.perf_counter()
            citation_reports = []
            orphan_ids = {r.ref_id for r in mapping.orphan_references}

            for ref in target_refs:
                d_in = DecisionInput(
                    reference=ref,
                    in_text_citations=intext_by_ref.get(ref.ref_id, []),
                    verification_result=verification_results.get(ref.ref_id),
                    similarity_result=similarity_results.get(ref.ref_id),
                    nli_result=nli_results.get(ref.ref_id),
                    is_orphan=(ref.ref_id in orphan_ids),
                    is_ghost=False,
                )
                citation_reports.append(self.pipeline.decision_engine.process_citation(d_in))

            for ghost in mapping.ghost_citations:
                dummy = ReferenceEntry(
                    ref_id=ghost.marker,
                    raw_text=f"Trích dẫn ma: {ghost.marker}",
                    title=f"Ghost Citation: {ghost.marker}",
                )
                g_in = DecisionInput(
                    reference=dummy,
                    in_text_citations=[ghost],
                    is_ghost=True,
                )
                citation_reports.append(self.pipeline.decision_engine.process_citation(g_in))

            doc_report = self.pipeline.decision_engine.aggregate_document_report(
                citations=citation_reports,
                filename=pdf_path.name,
                ghost_warnings=[w.model_dump() for w in mapping.ghost_warnings],
                ghost_forward_count=len(mapping.ghost_citations),
                orphan_backward_count=len(mapping.orphan_references),
            )
            t_stage4_ms = (time.perf_counter() - t0) * 1000.0

            t_total_ms = t_stage1_ms + t_stage2_ms + t_stage3_ms + t_stage4_ms

            if has_gt:
                gt_cits = gt_doc["citations"]
                for rep in citation_reports:
                    ref_id = rep.ref_id.strip()
                    matched_gt = None
                    for c in gt_cits:
                        c_marker = c.get("marker", "").strip()
                        c_id = c.get("citation_id", "").strip()
                        c_num = c_marker.replace("[", "").replace("]", "").strip()
                        if ref_id in (c_marker, c_num, c_id):
                            matched_gt = c
                            break
                    if matched_gt:
                        gt_label = matched_gt.get("expected_label", "VERIFIED")
                        gt_type = matched_gt.get("hallucination_type") or "NONE"
                        pred_label, pred_type = normalize_verdict_and_type(rep)
                        eval_items.append({
                            "document_id": pdf_path.name,
                            "marker": matched_gt.get("marker"),
                            "gt_label": gt_label,
                            "pred_label": pred_label,
                            "gt_type": gt_type,
                            "pred_type": pred_type,
                        })

            file_rows.append({
                "file_idx": idx,
                "document_id": pdf_path.name,
                "cohort": "Annotated Synthetic" if has_gt else "Unannotated arXiv",
                "score": doc_report.integrity_score,
                "verdict": doc_report.verdict_status.value if hasattr(doc_report.verdict_status, "value") else str(doc_report.verdict_status),
                "refs_checked": len(target_refs),
                "ghosts": len(mapping.ghost_citations),
                "t_stage1_parser_ms": round(t_stage1_ms, 2),
                "t_stage2_provider_ms": round(t_stage2_ms, 2),
                "t_stage3_similarity_ms": round(t_stage3_ms, 2),
                "t_stage4_decision_ms": round(t_stage4_ms, 2),
                "t_e2e_total_ms": round(t_total_ms, 2),
            })

            print(
                f"   → Score: {doc_report.integrity_score:.1f}/100 | "
                f"T1(Parser): {t_stage1_ms:.1f}ms | T2(Verify): {t_stage2_ms:.1f}ms | "
                f"T3(Sim): {t_stage3_ms:.1f}ms | T4(Decide): {t_stage4_ms:.1f}ms | "
                f"Total: {t_total_ms:.1f}ms"
            )

        total_elapsed_sec = round(time.perf_counter() - t_suite_start, 2)

        labels = ["VERIFIED", "SUSPICIOUS", "HALLUCINATED", "UNVERIFIABLE"]
        metrics = calculate_classification_metrics(eval_items, labels)

        total_lats = [r["t_e2e_total_ms"] for r in file_rows]
        avg_total = round(sum(total_lats) / len(total_lats), 2)
        med_total = round(sorted(total_lats)[len(total_lats) // 2], 2)
        p95_total = round(sorted(total_lats)[min(int(0.95 * len(total_lats)), len(total_lats) - 1)], 2)

        stage_breakdown = {
            "stage1_parser_avg_ms": round(sum(r["t_stage1_parser_ms"] for r in file_rows) / len(file_rows), 2),
            "stage2_provider_avg_ms": round(sum(r["t_stage2_provider_ms"] for r in file_rows) / len(file_rows), 2),
            "stage3_similarity_avg_ms": round(sum(r["t_stage3_similarity_ms"] for r in file_rows) / len(file_rows), 2),
            "stage4_decision_avg_ms": round(sum(r["t_stage4_decision_ms"] for r in file_rows) / len(file_rows), 2),
        }

        num_labeled_docs = sum(1 for r in file_rows if r["cohort"] == "Annotated Synthetic")
        num_unlabeled_docs = sum(1 for r in file_rows if r["cohort"] == "Unannotated arXiv")

        results = {
            "benchmark_mode": "e2e_live" if self.live_mode else "e2e_replay",
            "metadata": {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "split": self.split,
                "verified_benchmark_samples": self.split_info["verified_samples_count"],
                "execution_mode": "LIVE EXTERNAL PROVIDER BENCHMARK" if self.live_mode else "OFFLINE REPLAY / FIXTURE BENCHMARK (Simulated Cache)",
                "total_documents": len(eval_pdfs),
                "labeled_documents_count": num_labeled_docs,
                "unlabeled_documents_count": num_unlabeled_docs,
                "total_labeled_citations_evaluated": len(eval_items),
                "executed_stages": [
                    "Tầng 1: PDF Extractor & Citation Mapper",
                    "Tầng 2: Verification Service (Replay / Live API)",
                    "Tầng 3: Semantic Similarity & NLI",
                    "Tầng 4: Neuro-Symbolic Decision Engine",
                ],
                "data_provenance": f"{num_labeled_docs} Synthetic PDFs + {num_unlabeled_docs} Real arXiv papers (split={self.split}); Verification resolved via " + ("Live Academic APIs" if self.live_mode else "Pre-recorded E2E Replay Records"),
                "limitations": "In offline replay mode, unrecorded papers return not found or unverified. Live mode is polite, rate-limited, and capped to avoid API exhaustion.",
                "total_elapsed_sec": total_elapsed_sec,
            },
            "classification": metrics,
            "latency": {
                "avg_total_ms": avg_total,
                "median_total_ms": med_total,
                "p95_total_ms": p95_total,
                "stage_breakdown_ms": stage_breakdown,
            },
            "live_query_logs": live_query_logs,
            "file_rows": file_rows,
        }

        self._write_reports(results)
        return results

    def _write_reports(self, res: Dict[str, Any]) -> None:
        json_path = self.output_dir / "e2e_summary.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)

        csv_path = self.output_dir / "e2e_results.csv"
        headers = [
            "file_idx", "document_id", "cohort", "score", "verdict",
            "refs_checked", "ghosts", "t_stage1_parser_ms", "t_stage2_provider_ms",
            "t_stage3_similarity_ms", "t_stage4_decision_ms", "t_e2e_total_ms"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
            w.writeheader()
            for r in res["file_rows"]:
                w.writerow(r)

        md_path = self.output_dir / "e2e_benchmark_report.md"
        meta = res["metadata"]
        c = res["classification"]
        lat = res["latency"]
        sb = lat["stage_breakdown_ms"]

        md_content = f"""# Báo cáo Thực nghiệm: End-to-End Pipeline Benchmark

**Chế độ Benchmark:** `{res['benchmark_mode']}`  
**Phân tập Đánh giá (Split):** `{meta['split'].upper()}` ({meta['verified_benchmark_samples']} verified benchmark samples)  
**Môi trường thực thi:** {meta['execution_mode']}  
**Ngày thực nghiệm:** {meta['timestamp']}  
**Tổng số tài liệu:** {meta['total_documents']} ({meta['labeled_documents_count']} có nhãn + {meta['unlabeled_documents_count']} chưa có nhãn)  
**Tầng hệ thống đã chạy:** {', '.join(meta['executed_stages'])}  
**Nguồn dữ liệu:** {meta['data_provenance']}  
**Giới hạn thực nghiệm:** {meta['limitations']}  

---

## 1. Phân bổ Thời gian Xử lý Chi tiết qua Cả 4 Tầng (End-to-End Latency)

> [!IMPORTANT]
> Thời gian dưới đây là độ trễ thực tế qua toàn bộ 4 tầng xử lý của VeriCite.

| Tầng Xử lý (Pipeline Stage) | Thời gian Trung bình (ms) | Tỷ trọng Thời gian (%) |
| :--- | :---: | :---: |
| **Tầng 1: Parser & Citation Mapper (PyMuPDF/Regex)** | {sb['stage1_parser_avg_ms']} ms | {sb['stage1_parser_avg_ms']/lat['avg_total_ms']*100:.1f}% |
| **Tầng 2: Provider Lookup (VerificationService)** | {sb['stage2_provider_avg_ms']} ms | {sb['stage2_provider_avg_ms']/lat['avg_total_ms']*100:.1f}% |
| **Tầng 3: Neuro Similarity & NLI (Sentence-Transformer)** | {sb['stage3_similarity_avg_ms']} ms | {sb['stage3_similarity_avg_ms']/lat['avg_total_ms']*100:.1f}% |
| **Tầng 4: Neuro-Symbolic Decision & XAI Report** | {sb['stage4_decision_avg_ms']} ms | {sb['stage4_decision_avg_ms']/lat['avg_total_ms']*100:.1f}% |
| **Tổng độ trễ End-to-End trung bình mỗi file** | **{lat['avg_total_ms']} ms ({lat['avg_total_ms']/1000.0:.3f}s)** | **100.0%** |
| **Độ trễ trung vị (Median)** | {lat['median_total_ms']} ms | — |
| **Phân vị P95** | {lat['p95_total_ms']} ms | — |

---

## 2. Kết quả Phân loại Đánh giá trên Citations có Nhãn Ground Truth

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Số citations có nhãn được đánh giá** | **{meta['total_labeled_citations_evaluated']}** | Mẫu citation từ {meta['labeled_documents_count']} bài synthetic (split=`{meta['split']}`) |
| **Overall Accuracy** | **{format_metric(c['accuracy'])}** | Tỷ lệ dự đoán đúng qua cả 4 tầng |
| **Multi-Class Macro F1-Score** | **{format_metric(c['macro_f1'])}** | Trung bình F1 các lớp nhãn |
| **Binary Defect Detection F1-Score** | **{format_metric(c['binary_defect']['f1_score'])}** | Phân loại Lỗi vs. Hợp lệ |
| **{meta['unlabeled_documents_count']} bài Real arXiv Papers** | *N/A* | Chưa có nhãn đối chứng toàn văn cho arXiv |
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        print(f"📄 Đã xuất báo cáo E2E: {md_path}")


# =============================================================================
# Consolidated Benchmark Runner & Chart Generation
# =============================================================================

def generate_benchmark_charts(
    output_dir: Path,
    decision_summary: Optional[Dict[str, Any]] = None,
    e2e_summary: Optional[Dict[str, Any]] = None,
    extraction_summary: Optional[Dict[str, Any]] = None,
) -> None:
    """Generates 4 analysis charts with robust exception handling."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        import seaborn as sns
    except ImportError as e:
        print(f"⚠️ Bỏ qua sinh biểu đồ vì thiếu thư viện: {e}")
        return

    sns.set_theme(style="whitegrid", palette="muted")
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]

    # 1. Confusion Matrix (from Decision Benchmark)
    if decision_summary and "classification" in decision_summary:
        try:
            c = decision_summary["classification"]
            cm = np.array(c["confusion_matrix"]["matrix"])
            labels = ["VERIFIED", "SUSPICIOUS", "HALLUCINATED", "UNVERIF"]
            fig, ax = plt.subplots(figsize=(6.5, 5.5))
            sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels, ax=ax)
            ax.set_title("Decision Engine Confusion Matrix", fontsize=12, weight="bold", pad=12)
            ax.set_xlabel("Predicted Label", fontsize=10)
            ax.set_ylabel("Ground Truth Label", fontsize=10)
            plt.tight_layout()
            p = output_dir / "confusion_matrix.png"
            plt.savefig(p, dpi=300)
            plt.close()
            print(f"📈 Đã vẽ: {p}")
        except Exception as ex:
            print(f"⚠️ Lỗi vẽ confusion_matrix.png: {ex}")

    # 2. Precision Recall F1 (from Decision Benchmark)
    if decision_summary and "classification" in decision_summary:
        try:
            c = decision_summary["classification"]
            pc = c["per_class"]
            groups = ["VERIFIED", "SUSPICIOUS", "HALLUCINATED"]
            p_vals = [pc[g]["precision"] or 0.0 for g in groups]
            r_vals = [pc[g]["recall"] or 0.0 for g in groups]
            f_vals = [pc[g]["f1_score"] or 0.0 for g in groups]

            x = np.arange(len(groups))
            width = 0.25
            fig, ax = plt.subplots(figsize=(7, 4.5))
            ax.bar(x - width, p_vals, width, label="Precision", color="#3b82f6")
            ax.bar(x, r_vals, width, label="Recall", color="#10b981")
            ax.bar(x + width, f_vals, width, label="F1-Score", color="#8b5cf6")
            ax.set_xticks(x)
            ax.set_xticklabels(groups)
            ax.set_ylim(0, 115)
            ax.legend()
            ax.set_title("Classification Metrics per Label Class", fontsize=12, weight="bold")
            plt.tight_layout()
            p = output_dir / "precision_recall_f1.png"
            plt.savefig(p, dpi=300)
            plt.close()
            print(f"📈 Đã vẽ: {p}")
        except Exception as ex:
            print(f"⚠️ Lỗi vẽ precision_recall_f1.png: {ex}")

    # 3. Latency Breakdown (from E2E or Extraction)
    lat_source = e2e_summary or extraction_summary
    if lat_source:
        try:
            fig, ax = plt.subplots(figsize=(8, 4.8))
            if e2e_summary and "latency" in e2e_summary:
                sb = e2e_summary["latency"]["stage_breakdown_ms"]
                stages = ["T1: Parser", "T2: Provider", "T3: Similarity", "T4: Decision"]
                vals = [
                    sb["stage1_parser_avg_ms"],
                    sb["stage2_provider_avg_ms"],
                    sb["stage3_similarity_avg_ms"],
                    sb["stage4_decision_avg_ms"],
                ]
                colors = ["#3b82f6", "#f59e0b", "#10b981", "#8b5cf6"]
            else:
                sb = extraction_summary["parser_latency"]["breakdown_ms"]
                stages = ["Layout", "Refs", "Intext", "Mapping"]
                vals = [
                    sb["pdf_layout_extraction_ms"],
                    sb["reference_parsing_ms"],
                    sb["intext_parsing_ms"],
                    sb["citation_mapping_ms"],
                ]
                colors = ["#3b82f6", "#60a5fa", "#93c5fd", "#bfdbfe"]

            bars = ax.bar(stages, vals, color=colors, width=0.5)
            ax.set_ylabel("Latency (ms)")
            ax.set_title("End-to-End Pipeline Stage Latency Breakdown", fontsize=12, weight="bold")
            for b in bars:
                h = b.get_height()
                ax.annotate(f"{h:.1f}ms", xy=(b.get_x() + b.get_width() / 2, h),
                            xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=9, weight="bold")
            plt.tight_layout()
            p = output_dir / "latency_breakdown.png"
            plt.savefig(p, dpi=300)
            plt.close()
            print(f"📈 Đã vẽ: {p}")
        except Exception as ex:
            print(f"⚠️ Lỗi vẽ latency_breakdown.png: {ex}")

    # 4. Error Type Performance (from Decision Benchmark)
    if decision_summary and "error_type_performance" in decision_summary:
        try:
            et = decision_summary["error_type_performance"]
            type_names = ["Control", "Type 1\nFabricated", "Type 2\nMetadata", "Type 3\nContext", "Type 4\nGhost"]
            keys = ["NONE", "TYPE_1_FABRICATED", "TYPE_2_METADATA_MISMATCH", "TYPE_3_CONTEXT_MISMATCH", "TYPE_4_GHOST_CITATION"]
            accuracies = [et[k]["accuracy"] or 0.0 for k in keys]
            colors = ["#10b981", "#ef4444", "#f97316", "#eab308", "#dc2626"]

            fig, ax = plt.subplots(figsize=(7.5, 4.5))
            bars = ax.bar(type_names, accuracies, color=colors, width=0.5)
            ax.set_ylabel("Accuracy (%)")
            ax.set_ylim(0, 115)
            ax.set_title("Detection Accuracy by Academic Hallucination Type", fontsize=12, weight="bold")
            for b in bars:
                h = b.get_height()
                ax.annotate(f"{h:.1f}%", xy=(b.get_x() + b.get_width() / 2, h),
                            xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=9, weight="bold")
            plt.tight_layout()
            p = output_dir / "error_type_performance.png"
            plt.savefig(p, dpi=300)
            plt.close()
            print(f"📈 Đã vẽ: {p}")
        except Exception as ex:
            print(f"⚠️ Lỗi vẽ error_type_performance.png: {ex}")


def generate_consolidated_report(
    output_dir: Path,
    extraction_res: Optional[Dict[str, Any]],
    decision_res: Optional[Dict[str, Any]],
    e2e_res: Optional[Dict[str, Any]],
    split: str = "all",
) -> None:
    """Generates the master evaluation_report.md that accurately synthesizes all executed modes."""
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    md_path = output_dir / "evaluation_report.md"
    split_info = load_split_info(split)

    superseded_notice = """
> [!NOTE]
> **LỊCH SỬ & TÍNH MINH BẠCH (TRANSPARENCY AUDIT)**
> Báo cáo này thay thế toàn diện cho báo cáo cũ (ngày 2026-10-02) vốn có các chỉ số bóc tách bị gán cứng 100% và đầu vào decision engine bị dựng giả lập.
> Báo cáo cũ đã được lưu trữ làm đối sánh tại: [superseded_evaluation_report_v1.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/superseded_evaluation_report_v1.md).
"""

    md_content = f"""# Báo cáo Thực nghiệm & Đánh giá Hiệu năng VeriCite (Phiên bản Minh bạch)

**Ngày thực nghiệm:** {now_str}  
**Phân tập Đánh giá (Split):** `{split_info['split'].upper()}` ({split_info['verified_samples_count']} verified benchmark citations / {split_info['group_count']} anti-leakage groups)  
**Các chế độ đã thực thi:**
- Mode 1: Extraction & Parsing ({'ĐÃ CHẠY' if extraction_res else 'CHƯA CHẠY'})
- Mode 2: Decision Engine Fixtures ({'ĐÃ CHẠY' if decision_res else 'CHƯA CHẠY'})
- Mode 3: End-to-End Pipeline ({'ĐÃ CHẠY (' + e2e_res['benchmark_mode'] + ')' if e2e_res else 'CHƯA CHẠY'})

{superseded_notice}

---

## 1. Bảng Tổng hợp Kết quả theo 3 Phân tầng Độc lập (Split: `{split_info['split'].upper()}`)

| Phân tầng Đánh giá | Trạng thái Thực thi | Chỉ số Chính Đạt được | Ghi chú & Giới hạn |
| :--- | :--- | :--- | :--- |
"""

    if extraction_res:
        em = extraction_res["annotated_extraction_metrics"]
        n_syn = extraction_res["metadata"]["labeled_documents_count"]
        n_arx = extraction_res["metadata"]["unlabeled_documents_count"]
        md_content += f"| **Mode 1: Extraction (Tầng 1)** | Đã chạy ({extraction_res['metadata']['total_documents']} files) | Ref F1: **{format_metric(em['reference_extraction']['f1_score'])}** &#124; Intext F1: **{format_metric(em['intext_extraction']['f1_score'])}** &#124; Ghost F1: **{format_metric(em['ghost_citation_detection']['f1_score'])}** | Tính động trên {n_syn} synthetic essays; {n_arx} arXiv không có nhãn -> N/A |\n"
    else:
        md_content += "| **Mode 1: Extraction (Tầng 1)** | *Chưa chạy* | N/A | Chạy lại với `--mode extraction` hoặc `--mode all` |\n"

    if decision_res:
        dc = decision_res["classification"]
        md_content += f"| **Mode 2: Decision Engine (Tầng 4)** | Đã chạy ({decision_res['metadata']['total_fixtures']} fixtures) | Macro F1: **{format_metric(dc['macro_f1'])}** &#124; Accuracy: **{format_metric(dc['accuracy'])}** &#124; Binary F1: **{format_metric(dc['binary_defect']['f1_score'])}** | Đánh giá trên fixture có provenance, không rò rỉ nhãn |\n"
    else:
        md_content += "| **Mode 2: Decision Engine (Tầng 4)** | *Chưa chạy* | N/A | Chạy lại với `--mode decision` hoặc `--mode all` |\n"

    if e2e_res:
        ec = e2e_res["classification"]
        el = e2e_res["latency"]
        n_cits = e2e_res["metadata"]["total_labeled_citations_evaluated"]
        md_content += f"| **Mode 3: End-to-End (Cả 4 Tầng)** | Đã chạy ({n_cits} citations) | E2E Latency: **{el['avg_total_ms']} ms** &#124; Accuracy: **{format_metric(ec['accuracy'])}** &#124; Macro F1: **{format_metric(ec['macro_f1'])}** | Đo đủ 4 tầng (Parser, Provider, Sim, Decision) |\n"
    else:
        md_content += "| **Mode 3: End-to-End (Cả 4 Tầng)** | *Chưa chạy* | N/A | Chạy lại với `--mode e2e` hoặc `--mode all` |\n"

    md_content += """
---

## 2. Báo cáo Chi tiết từng Chế độ

Vui lòng tham khảo các báo cáo chuyên sâu tương ứng:
- [extraction_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/extraction_benchmark_report.md)
- [decision_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/decision_benchmark_report.md)
- [e2e_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/e2e_benchmark_report.md)

## 3. Danh mục Biểu đồ Phân tích Đính kèm

1. `confusion_matrix.png`: Heatmap Ma trận nhầm lẫn của Decision Engine.
2. `precision_recall_f1.png`: Biểu đồ cột Precision, Recall và F1 giữa các lớp nhãn.
3. `latency_breakdown.png`: Biểu đồ phân bổ độ trễ từng tầng xử lý.
4. `error_type_performance.png`: Biểu đồ độ chính xác theo 4 loại ảo giác học thuật.
"""

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"📝 Đã cập nhật Báo cáo Tổng hợp: {md_path}")


# =============================================================================
# CLI Entry Point
# =============================================================================

def parse_args():
    parser = argparse.ArgumentParser(description="VeriCite Benchmark Evaluation Harness (Refactored)")
    parser.add_argument(
        "--mode",
        type=str,
        choices=["extraction", "decision", "e2e", "all"],
        default="all",
        help="Chế độ benchmark: extraction (Tầng 1), decision (Tầng 4), e2e (Cả 4 tầng), all (Mặc định: all)",
    )
    parser.add_argument(
        "--split",
        type=str,
        choices=["all", "train", "dev", "valid", "test"],
        default="all",
        help="Tập dữ liệu đánh giá theo anti-leakage split: train, dev (valid), test, hoặc all (Mặc định: all)",
    )
    parser.add_argument(
        "--pdf-dir",
        type=Path,
        default=PROJECT_ROOT / "benchmarks" / "raw_pdfs",
        help="Thư mục chứa các tệp PDF kiểm thử (mặc định: benchmarks/raw_pdfs)",
    )
    parser.add_argument(
        "--ground-truth",
        type=Path,
        default=PROJECT_ROOT / "benchmarks" / "ground_truth_dataset.json",
        help="Đường dẫn tệp Ground Truth JSON (mặc định: benchmarks/ground_truth_dataset.json)",
    )
    parser.add_argument(
        "--fixtures",
        type=Path,
        default=PROJECT_ROOT / "benchmarks" / "data" / "decision_fixtures.json",
        help="Đường dẫn tệp decision fixtures JSON (mặc định: benchmarks/data/decision_fixtures.json)",
    )
    parser.add_argument(
        "--replay-records",
        type=Path,
        default=PROJECT_ROOT / "benchmarks" / "data" / "e2e_replay_records.json",
        help="Đường dẫn tệp E2E replay records JSON (mặc định: benchmarks/data/e2e_replay_records.json)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "benchmarks" / "reports",
        help="Thư mục xuất báo cáo (mặc định: benchmarks/reports)",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Bật chế độ gọi API trực tiếp trong E2E benchmark (mặc định: tắt, dùng offline replay)",
    )
    parser.add_argument(
        "--max-citations",
        type=int,
        default=5,
        help="Số lượng citation tối đa tra cứu mỗi file trong chế độ live (mặc định: 5)",
    )
    parser.add_argument(
        "--rate-limit-delay",
        type=float,
        default=1.0,
        help="Độ trễ giãn cách giữa các truy vấn live API tính bằng giây (mặc định: 1.0s)",
    )
    parser.add_argument(
        "--no-plots",
        action="store_true",
        help="Bỏ qua việc vẽ biểu đồ matplotlib/seaborn",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Chạy nhanh trên một tập con nhỏ các file",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    norm_split = "dev" if args.split == "valid" else args.split
    print("=" * 70)
    print("🔬 VERICITE BENCHMARK HARNESS — PHIÊN BẢN ĐÃ RÀ SOÁT TÍNH CHUẨN XÁC")
    print(f"⚙️ Chế độ lựa chọn: --mode {args.mode.upper()} | --split {norm_split.upper()}")
    print("=" * 70)

    extraction_res = None
    decision_res = None
    e2e_res = None

    if args.mode in ("extraction", "all"):
        evaluator1 = ExtractionBenchmark(
            pdf_dir=args.pdf_dir,
            ground_truth_path=args.ground_truth,
            output_dir=args.output_dir,
            quick_mode=args.quick,
            split=norm_split,
        )
        extraction_res = evaluator1.run()

    if args.mode in ("decision", "all"):
        evaluator2 = DecisionBenchmark(
            fixtures_path=args.fixtures,
            output_dir=args.output_dir,
            split=norm_split,
        )
        decision_res = evaluator2.run()

    if args.mode in ("e2e", "all"):
        evaluator3 = EndToEndBenchmark(
            pdf_dir=args.pdf_dir,
            ground_truth_path=args.ground_truth,
            replay_records_path=args.replay_records,
            output_dir=args.output_dir,
            live_mode=args.live,
            max_citations=args.max_citations,
            rate_limit_delay=args.rate_limit_delay,
            quick_mode=args.quick,
            split=norm_split,
        )
        e2e_res = evaluator3.run()

    # Generate consolidated report
    generate_consolidated_report(args.output_dir, extraction_res, decision_res, e2e_res, split=norm_split)

    # Generate charts
    if not args.no_plots:
        generate_benchmark_charts(args.output_dir, decision_res, e2e_res, extraction_res)

    print("\n" + "=" * 70)
    print("🎉 TOÀN BỘ TIẾN TRÌNH BENCHMARK ĐÃ HOÀN TẤT THÀNH CÔNG")
    print(f"📁 Báo cáo và biểu đồ được lưu tại: {args.output_dir}")
    print("=" * 70)


if __name__ == "__main__":
    main()
