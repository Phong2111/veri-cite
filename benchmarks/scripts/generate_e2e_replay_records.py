"""
Generate deterministic AcademicRecord replay cache for offline E2E benchmarking.
Maps all 40 seed papers to their real DOI and title so EndToEndBenchmark
can execute Tier 1 -> Tier 2 -> Tier 3 -> Tier 4 deterministically without
live external API failures.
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

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from benchmarks.scripts.generate_benchmark_data import SEED_PAPERS


def main():
    output_dir = PROJECT_ROOT / "benchmarks" / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "e2e_replay_records.json"

    records = {}
    for seed in SEED_PAPERS:
        doi = seed["doi"].lower().strip()
        authors = [a.strip() for a in seed["authors"].split(",")]
        records[doi] = {
            "title": seed["title"],
            "authors": authors,
            "year": seed["year"],
            "doi": seed["doi"],
            "abstract": seed["abstract"],
            "venue": seed["venue"],
            "source": "crossref",
            "url": f"https://doi.org/{seed['doi']}",
            "citation_count": 5000,
            "is_open_access": True,
        }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(records)} deterministic E2E replay records at {output_path}")


if __name__ == "__main__":
    main()
