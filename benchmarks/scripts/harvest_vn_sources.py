"""CLI harvester to populate & resume the local Vietnamese OAI-PMH SQLite FTS5 index.

Examples:
    python -m benchmarks.scripts.harvest_vn_sources --sources vjol --limit 200
    python -m benchmarks.scripts.harvest_vn_sources --sources all --limit 100 --probe
    python -m benchmarks.scripts.harvest_vn_sources --sources vjol --resume --limit 500
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Dict, List

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from backend.app.core.config import get_settings
from backend.app.db.vn_index_store import VNIndexStore
from backend.app.modules.validator.oai_pmh_harvester import OAIPMHHarvester


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Harvest Vietnamese scholarly metadata (OAI-PMH oai_dc) into VeriCite SQLite FTS5 index."
    )
    parser.add_argument(
        "--sources",
        default="vjol",
        help="Comma-separated source IDs from VN_OAI_SOURCES (or 'all'). Default: vjol",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=200,
        help="Max records to ingest per source in this run (<=0 means unlimited). Default: 200",
    )
    parser.add_argument(
        "--from",
        dest="from_date",
        default=None,
        help="Optional OAI-PMH 'from' datestamp (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--until",
        dest="until_date",
        default=None,
        help="Optional OAI-PMH 'until' datestamp (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        default=True,
        help="Resume from stored resumptionToken / datestamp checkpoint (default: True).",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset stored checkpoint for selected sources before harvesting.",
    )
    parser.add_argument(
        "--probe",
        action="store_true",
        help="Run Identify probe only against selected endpoints without harvesting.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch & parse OAI-PMH pages without writing to SQLite.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Polite delay in seconds between paginated OAI-PMH requests. Default: 0.5",
    )
    parser.add_argument(
        "--db-path",
        default=None,
        help="Override target SQLite path (defaults to settings.vn_index_db_path).",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    settings = get_settings()
    sources_map: Dict[str, str] = settings.vn_oai_sources_map

    if args.sources.strip().lower() == "all":
        selected = list(sources_map.keys())
    else:
        selected = [s.strip() for s in args.sources.split(",") if s.strip()]

    unknown = [s for s in selected if s not in sources_map]
    if unknown:
        print(f"Unknown source keys {unknown}. Configured: {list(sources_map.keys())}", file=sys.stderr)
        return 2

    db_path = Path(args.db_path) if args.db_path else settings.vn_index_db_path
    store = None if args.probe else VNIndexStore(db_path=db_path)
    harvester = OAIPMHHarvester(store=store, delay_sec=max(0.0, args.delay))

    cap = args.limit if args.limit and args.limit > 0 else None
    if store is not None:
        print(f"Target VN Index DB: {db_path} (current total: {store.count_records()} records)")

    try:
        for repo in selected:
            url = sources_map[repo]
            if args.probe:
                ok, info = harvester.probe_identify(url)
                tag = "OK" if ok else "FAIL"
                print(f"[PROBE:{tag}] {repo} ({url}) -> {info}")
                continue

            if args.reset and not args.dry_run:
                store.reset_harvest_state(repo)

            print(f"[HARVEST] {repo} -> {url} (limit={cap}, resume={args.resume}, dry_run={args.dry_run})")
            summary = harvester.harvest_repository(
                source_repo=repo,
                base_url=url,
                limit=cap,
                from_date=args.from_date,
                until_date=args.until_date,
                resume=args.resume and not args.reset,
                dry_run=args.dry_run,
            )
            print(
                f"  -> status={summary.status}, pages={summary.pages_fetched}, "
                f"upserted={summary.upserted}, with_doi={summary.with_doi}, "
                f"deleted={summary.deleted}, next_token={'yes' if summary.next_resumption_token else 'no'}"
            )
            if summary.error:
                print(f"  -> error={summary.error}")
    finally:
        harvester.close()

    if store is not None and not args.probe and not args.dry_run:
        print(f"Done. Total indexed records: {store.count_records()} | Per repo: {store.get_repo_stats()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
