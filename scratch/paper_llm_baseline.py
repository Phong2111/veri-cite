"""
Zero-shot LLM citation-audit baseline for the ICCIES 2027 manuscript (Table 6).

For each of the first 15 synthetic essays (the same PDFs used for Table 4) the
full extracted text is given to an LLM with NO tools / NO retrieval / NO examples
(zero-shot). The model must label every in-text marker [n] as OK or one of the four
hallucination types of the VeriCite taxonomy. Ground truth comes from
benchmarks/ground_truth_dataset.json.

Usage:  py scratch/paper_llm_baseline.py <model> [runs]
Gemini (Google AI Studio) replaces GPT-4. Key read from backend/.env (OPENAI_API_KEY), never printed.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

import fitz
from dotenv import load_dotenv
import requests

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / "backend" / ".env", override=True)
MODEL = sys.argv[1] if len(sys.argv) > 1 else "gemini-2.5-pro"
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
N_DOCS = 15
OUT = ROOT / "scratch" / "paper_eval_out"
PDF_DIR = OUT / "pdfs"

API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or os.environ["OPENAI_API_KEY"]  # Google AI Studio key
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

SYSTEM = "You are an expert academic-integrity auditor."
USER_TMPL = """Audit the citations of the manuscript below. You have no internet access; rely only on your own knowledge.

For EVERY in-text citation marker [n] that appears in the body, assign exactly one verdict:
- OK: the cited work exists, its bibliographic metadata is correct, and the sentence is supported by the work.
- TYPE_1: Fabricated source - the cited work does not exist.
- TYPE_2: Metadata mismatch - the work exists but the listed authors and/or year are wrong.
- TYPE_3: Context mismatch - the work exists but the sentence contradicts it or is not supported by it.
- TYPE_4: Ghost citation - the marker is cited in the text but has no matching entry in the reference list.

Return ONLY JSON of the form {{"citations": [{{"marker": "[1]", "verdict": "OK", "reason": "..."}}, ...]}}.

MANUSCRIPT:
\"\"\"
{text}
\"\"\"
"""

gt = {d["document_id"]: d for d in json.load(open(ROOT / "benchmarks" / "ground_truth_dataset.json", encoding="utf-8")) if d.get("document_id")}
TYPES = ["TYPE_1_FABRICATED", "TYPE_2_METADATA_MISMATCH", "TYPE_3_CONTEXT_MISMATCH", "TYPE_4_GHOST_CITATION"]
SHORT = {"TYPE_1_FABRICATED": "TYPE_1", "TYPE_2_METADATA_MISMATCH": "TYPE_2", "TYPE_3_CONTEXT_MISMATCH": "TYPE_3", "TYPE_4_GHOST_CITATION": "TYPE_4"}

raw_path = OUT / f"llm_{MODEL.replace('/', '_')}_raw.jsonl"
raw = open(raw_path, "w", encoding="utf-8")
# per run: type -> [strict_hits, lenient_hits, n]; plus false positives on the VERIFIED marker
runs = []
for run in range(RUNS):
    stat = {t: [0, 0, 0] for t in TYPES}
    fp_ok, n_ok = 0, 0
    for idx in range(1, N_DOCS + 1):
        name = f"synthetic_essay_{idx:02d}.pdf"
        text = "\n".join(p.get_text() for p in fitz.open(PDF_DIR / name))
        body = {"systemInstruction": {"parts": [{"text": SYSTEM}]},
                "contents": [{"role": "user", "parts": [{"text": USER_TMPL.format(text=text)}]}],
                "generationConfig": {"temperature": 0, "seed": run, "responseMimeType": "application/json"}}
        for attempt in range(5):
            try:
                _t0 = time.time()
                r = requests.post(URL, json=body, headers={"x-goog-api-key": API_KEY}, timeout=120)
                print(f"  run {run} {name} -> HTTP {r.status_code} in {time.time() - _t0:.1f}s", flush=True)
            except requests.exceptions.RequestException:
                time.sleep(10 * (attempt + 1))
                continue
            if r.status_code in (429, 500, 503):
                time.sleep(10 * (attempt + 1))
                continue
            break
        r.raise_for_status()
        content = r.json()["candidates"][0]["content"]["parts"][-1]["text"]
        raw.write(json.dumps({"run": run, "doc": name, "model": MODEL, "response": content}, ensure_ascii=False) + "\n")
        verdicts = {}
        for c in json.loads(content).get("citations", []):
            m = re.search(r"\d+", str(c.get("marker", "")))
            if m:
                verdicts[f"[{m.group(0)}]"] = str(c.get("verdict", "")).upper().replace(" ", "_")
        for c in gt[name]["citations"]:
            v = verdicts.get(c["marker"], "MISSING")
            t = c.get("hallucination_type")
            if t:
                stat[t][2] += 1
                stat[t][0] += int(v.startswith(SHORT[t]))
                stat[t][1] += int(v not in ("OK", "MISSING"))
            else:
                n_ok += 1
                fp_ok += int(v not in ("OK", "MISSING"))
    runs.append(dict(stat=stat, false_positive_on_verified=[fp_ok, n_ok]))
    print(f"run {run}: " + ", ".join(f"{SHORT[t]} strict {s[0]}/{s[2]} lenient {s[1]}/{s[2]}" for t, s in stat.items()) + f" | FP on verified {fp_ok}/{n_ok}")
raw.close()

summary = {"model_requested": MODEL, "runs": RUNS, "n_documents": N_DOCS, "per_run": runs}
agg = {}
for t in TYPES:
    n = sum(r["stat"][t][2] for r in runs)
    agg[SHORT[t]] = dict(strict_rate=round(100 * sum(r["stat"][t][0] for r in runs) / n, 1), lenient_rate=round(100 * sum(r["stat"][t][1] for r in runs) / n, 1), n=n)
summary["aggregate_percent"] = agg
summary["false_positive_rate_on_verified"] = round(100 * sum(r["false_positive_on_verified"][0] for r in runs) / sum(r["false_positive_on_verified"][1] for r in runs), 1)
json.dump(summary, open(OUT / f"llm_{MODEL.replace('/', '_')}_summary.json", "w", encoding="utf-8"), indent=2)
print(json.dumps(summary["aggregate_percent"], indent=2), "FP rate on verified:", summary["false_positive_rate_on_verified"])
