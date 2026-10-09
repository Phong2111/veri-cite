"""
Generator for E2E Replay Records.
Stores recorded academic records for the 15 benchmark seed papers so that
End-to-End benchmark runs offline by default without calling external APIs.
"""

import json
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

BENCHMARK_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BENCHMARK_DIR / "data" / "e2e_replay_records.json"
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

from generate_decision_fixtures import SEED_PAPERS

def generate_records():
    records = {}
    for seed in SEED_PAPERS:
        doi_clean = seed["doi"].lower().replace("https://doi.org/", "").strip()
        rec = {
            "source": "crossref",
            "title": seed["title"],
            "authors": seed["authors"],
            "year": seed["year"],
            "doi": seed["doi"],
            "venue": seed["venue"],
            "abstract": seed["abstract"],
            "url": f"https://doi.org/{seed['doi']}",
            "external_id": seed["id"],
        }
        # Key by DOI
        records[f"doi:{doi_clean}"] = rec
        # Key by normalized title
        norm_title = "".join(c.lower() for c in seed["title"] if c.isalnum() or c.isspace()).strip()
        records[f"title:{norm_title}"] = rec

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    print(f"✅ Generated {len(records)} E2E replay records at: {OUTPUT_FILE}")
    return len(records)

if __name__ == "__main__":
    generate_records()
