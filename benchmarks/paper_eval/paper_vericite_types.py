"""
Per-type detection rate of VeriCite on the first 15 synthetic essays (paper Table 6, last row).

Re-uses benchmarks/evaluate.py::EndToEndBenchmark unchanged (4-tier pipeline), capturing the
per-citation (ground-truth vs predicted) pairs that the harness normally only aggregates.

Usage: python benchmarks/paper_eval/paper_vericite_types.py replay|live
Outputs benchmarks/paper_eval/out/vericite_<mode>_types.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks"))

import evaluate as ev  # noqa: E402

MODE = sys.argv[1] if len(sys.argv) > 1 else "replay"
OUT = HERE / "out"
captured = {}
_orig = ev.calculate_classification_metrics


def _capture(items, labels):
    captured["items"] = list(items)
    return _orig(items, labels)


ev.calculate_classification_metrics = _capture

bench = ev.EndToEndBenchmark(
    pdf_dir=OUT / "pdfs",
    ground_truth_path=ROOT / "benchmarks" / "ground_truth_dataset.json",
    replay_records_path=ROOT / "benchmarks" / "data" / "e2e_replay_records.json",
    output_dir=OUT / f"e2e_{MODE}_reports",
    live_mode=(MODE == "live"),
    max_citations=10,
    rate_limit_delay=1.0,
    split="all",
)
bench.run()

items = captured["items"]
types = ["TYPE_1_FABRICATED", "TYPE_2_METADATA_MISMATCH", "TYPE_3_CONTEXT_MISMATCH", "TYPE_4_GHOST_CITATION"]
res = {"mode": MODE, "n_documents": 15, "per_type": {}}
for t in types:
    sub = [i for i in items if i["gt_type"] == t]
    res["per_type"][t] = dict(
        n=len(sub),
        strict_type_correct=sum(i["pred_type"] == t for i in sub),
        flagged_as_any_defect=sum(i["pred_label"] in ("SUSPICIOUS", "HALLUCINATED") for i in sub),
        strict_rate=round(100 * sum(i["pred_type"] == t for i in sub) / max(1, len(sub)), 1),
    )
ok = [i for i in items if i["gt_type"] == "NONE"]
res["verified_control"] = dict(n=len(ok), correct=sum(i["pred_label"] == "VERIFIED" for i in ok), false_positives=sum(i["pred_label"] != "VERIFIED" for i in ok))
res["items"] = items
json.dump(res, open(OUT / f"vericite_{MODE}_types.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "items"}, indent=2))
