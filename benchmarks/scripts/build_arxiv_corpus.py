"""
Dựng corpus đánh giá Parser (Tầng 1) từ bài báo cs.* trên arXiv có giấy phép mở (CC BY / BY-SA / CC0).

Ba giai đoạn (đều resume được, có throttle >= 3s/request theo khuyến nghị arXiv):

    python benchmarks/scripts/build_arxiv_corpus.py harvest            # metadata qua OAI-PMH
    python benchmarks/scripts/build_arxiv_corpus.py collect --target 1000
    python benchmarks/scripts/build_arxiv_corpus.py split              # train/dev/test + manifest

Nhãn (references, in-text citations, ghost/orphan) được suy ra xác định từ mã nguồn LaTeX
(.bbl / thebibliography + lệnh \\cite*) và kiểm chéo với PDF; KHÔNG dùng LLM / output VeriCite.
PDF tải về nằm ở ``benchmarks/raw_pdfs/arxiv_corpus/`` (bị .gitignore) — manifest lưu SHA-256.

Đặt ``ARXIV_CONTACT_EMAIL`` để đưa email liên hệ vào User-Agent (arXiv khuyến nghị).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.parse
from collections import Counter
from pathlib import Path
from typing import Dict, List

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from benchmarks.scripts import arxiv_corpus_lib as lib  # noqa: E402

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

OUT_DIR = PROJECT_ROOT / "benchmarks" / "data" / "arxiv_corpus"
CACHE_DIR = OUT_DIR / "_cache" / "eprint"
PDF_DIR = PROJECT_ROOT / "benchmarks" / "raw_pdfs" / "arxiv_corpus"
CANDIDATES = OUT_DIR / "candidates.jsonl"
LOG = OUT_DIR / "collect_log.jsonl"
DOCUMENTS = OUT_DIR / "documents.jsonl"
MANIFEST = OUT_DIR / "corpus_manifest.json"

OAI_URL = "https://oaipmh.arxiv.org/oai"
MAX_EPRINT_BYTES = 25 * 1024 * 1024
MAX_PDF_BYTES = 30 * 1024 * 1024
MIN_PDF_PAGES, MAX_PDF_PAGES = 4, 35


def make_client() -> lib.HttpClient:
    contact = os.environ.get("ARXIV_CONTACT_EMAIL", "set-ARXIV_CONTACT_EMAIL-env")
    ua = f"VeriCiteCorpusBuilder/1.0 (academic research, parser benchmark; mailto:{contact})"
    return lib.HttpClient(ua, min_interval=3.0)


def read_jsonl(path: Path) -> List[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def append_jsonl(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        f.flush()


def write_jsonl(path: Path, rows: List[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


# ─── Giai đoạn 1: harvest ────────────────────────────────────────────────────


def weekdays_between(start: dt.date, end: dt.date, n: int) -> List[dt.date]:
    days = [start + dt.timedelta(d) for d in range((end - start).days + 1)]
    days = [d for d in days if d.weekday() < 5]
    if n >= len(days):
        return days
    step = len(days) / n
    return [days[int(i * step)] for i in range(n)]


def cmd_harvest(args: argparse.Namespace) -> None:
    client = make_client()
    start, end = dt.date.fromisoformat(args.start), dt.date.fromisoformat(args.end)
    windows = weekdays_between(start, end, args.windows)
    pool: List[dict] = read_jsonl(CANDIDATES)
    have = {c["arxiv_id"] for c in pool}
    print(f"Harvest {len(windows)} cửa sổ ngày; đã có {len(have)} ứng viên.")
    for day in windows:
        params = {
            "verb": "ListRecords", "metadataPrefix": "arXiv", "set": "cs",
            "from": day.isoformat(), "until": day.isoformat(),
        }
        url, added, total = f"{OAI_URL}?{urllib.parse.urlencode(params)}", 0, 0
        while url:
            blob = client.get(url)
            if blob is None:
                break
            recs, token = lib.parse_oai_records(blob)
            total += len(recs)
            for c in lib.filter_candidates(recs):
                if c["arxiv_id"] not in have:
                    have.add(c["arxiv_id"])
                    append_jsonl(CANDIDATES, c)
                    added += 1
            url = f"{OAI_URL}?{urllib.parse.urlencode({'verb': 'ListRecords', 'resumptionToken': token})}" if token else ""
        print(f"  {day}: {total} bản ghi -> +{added} ứng viên (license mở, cs.*)")
    print(f"Tổng ứng viên: {len(have)} -> {CANDIDATES}")


# ─── Giai đoạn 2: collect ────────────────────────────────────────────────────


def _log(arxiv_id: str, status: str, reason: str = "") -> None:
    append_jsonl(LOG, {
        "arxiv_id": arxiv_id, "status": status, "reason": reason,
        "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    })


def process_candidate(client: lib.HttpClient, cand: dict) -> dict:
    """Trả record tài liệu hoàn chỉnh hoặc ném ``lib.Reject``."""
    aid, sid = cand["arxiv_id"], lib.safe_id(cand["arxiv_id"])

    cache = CACHE_DIR / f"{sid}.bin"
    if cache.exists():
        blob = cache.read_bytes()
    else:
        blob = client.get(f"https://export.arxiv.org/e-print/{aid}", max_bytes=MAX_EPRINT_BYTES)
        if blob is None:
            raise lib.Reject("eprint_unavailable_or_too_large")
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(blob)

    gt = lib.build_ground_truth(lib.read_eprint(blob))

    pdf_path = PDF_DIR / f"{sid}.pdf"
    if pdf_path.exists():
        pdf = pdf_path.read_bytes()
    else:
        pdf = client.get(f"https://export.arxiv.org/pdf/{aid}", max_bytes=MAX_PDF_BYTES)
        if pdf is None or pdf[:4] != b"%PDF":
            raise lib.Reject("pdf_unavailable")
        PDF_DIR.mkdir(parents=True, exist_ok=True)
        pdf_path.write_bytes(pdf)

    try:
        text, n_pages = lib.pdf_text(pdf)
    except Exception:
        pdf_path.unlink(missing_ok=True)
        raise lib.Reject("pdf_unreadable")
    if not (MIN_PDF_PAGES <= n_pages <= MAX_PDF_PAGES):
        pdf_path.unlink(missing_ok=True)
        raise lib.Reject("pdf_page_count_out_of_range")
    if len(text.strip()) < 3000:
        pdf_path.unlink(missing_ok=True)
        raise lib.Reject("pdf_no_text_layer")
    ratio = lib.ref_match_ratio(gt["references"], text)
    if ratio < lib.MIN_REF_MATCH_RATIO:
        pdf_path.unlink(missing_ok=True)
        raise lib.Reject(f"source_pdf_mismatch")

    return {
        "document_id": f"arxiv_{sid}",
        "arxiv_id": aid,
        "title": cand["title"],
        "authors": cand["authors"],
        "primary_category": cand["primary_category"],
        "categories": cand["categories"],
        "created": cand["created"],
        "doi": cand.get("doi"),
        "license": cand["license"],
        "license_url": cand["license_url"],
        "student_related": cand["student_related"],
        "source_url": f"https://arxiv.org/abs/{aid}",
        "pdf_file": f"benchmarks/raw_pdfs/arxiv_corpus/{sid}.pdf",
        "pdf_sha256": lib.sha256_bytes(pdf),
        "pdf_pages": n_pages,
        "pdf_word_count": len(text.split()),
        "marker_style": lib.detect_marker_style(text),
        "has_reference_heading": lib.has_reference_heading(text),
        "ref_pdf_match_ratio": round(ratio, 4),
        "ground_truth": gt,
        "provenance": {
            "labeler": "latex_source_deterministic",
            "label_confidence": "source_derived",
            "llm_used": False,
            "retrieved_at": dt.date.today().isoformat(),
        },
    }


def cmd_collect(args: argparse.Namespace) -> None:
    cands = lib.order_candidates(read_jsonl(CANDIDATES), seed=args.seed)
    if not cands:
        sys.exit("Chưa có ứng viên. Chạy `harvest` trước.")
    done = {r["arxiv_id"] for r in read_jsonl(LOG)}
    accepted = len([r for r in read_jsonl(LOG) if r["status"] == "accepted"])
    todo = [c for c in cands if c["arxiv_id"] not in done]
    print(f"Ứng viên {len(cands)} | đã xử lý {len(done)} | đã nhận {accepted} | còn {len(todo)} | mục tiêu {args.target}")
    client = make_client()
    tried = 0
    try:
        for cand in todo:
            if accepted >= args.target or (args.limit and tried >= args.limit):
                break
            tried += 1
            aid = cand["arxiv_id"]
            try:
                doc = process_candidate(client, cand)
            except lib.Reject as r:
                _log(aid, "rejected", r.reason)
                print(f"[{accepted}/{args.target}] ✗ {aid}: {r.reason}", flush=True)
                continue
            except RuntimeError as e:  # lỗi mạng bền vững: không ghi log để lần sau thử lại
                print(f"[{accepted}/{args.target}] ! {aid}: {e}", flush=True)
                continue
            append_jsonl(DOCUMENTS, doc)
            _log(aid, "accepted")
            accepted += 1
            st = doc["ground_truth"]["stats"]
            print(
                f"[{accepted}/{args.target}] ✓ {aid} refs={st['n_references']} "
                f"cites={st['n_in_text_citations']} ghost={st['n_ghost']} orphan={st['n_orphan']} "
                f"style={doc['marker_style']} ({client.requests} req)",
                flush=True,
            )
    except KeyboardInterrupt:
        print("Dừng theo yêu cầu — có thể chạy lại để resume.")
    print(f"Hoàn tất lượt này: nhận {accepted} | thử {tried} | request {client.requests}")


# ─── Giai đoạn 3: split ──────────────────────────────────────────────────────


def cmd_split(args: argparse.Namespace) -> None:
    docs = read_jsonl(DOCUMENTS)
    seen, uniq = set(), []
    for d in docs:  # phòng trường hợp resume ghi trùng
        if d["arxiv_id"] not in seen:
            seen.add(d["arxiv_id"])
            uniq.append(d)
    docs = uniq
    if len(docs) < 10:
        sys.exit(f"Quá ít tài liệu ({len(docs)}) để chia split.")
    parts = lib.split_documents(docs, seed=args.seed)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest: Dict = {
        "name": "VeriCite arXiv Parser Corpus",
        "version": "1.0",
        "seed": args.seed,
        "ratios_target": {"train": 0.70, "dev": 0.15, "test": 0.15},
        "n_documents": len(docs),
        "splits": {},
        "label_method": "latex_source_deterministic (no LLM, no VeriCite output)",
        "test_split_frozen": True,
    }
    for name, idxs in parts.items():
        rows = [docs[i] for i in idxs]
        path = OUT_DIR / f"{name}.jsonl"
        write_jsonl(path, rows)
        gts = [r["ground_truth"]["stats"] for r in rows]
        manifest["splits"][name] = {
            "file": path.name,
            "sha256": lib.sha256_bytes(path.read_bytes()),
            "n_documents": len(rows),
            "n_references": sum(g["n_references"] for g in gts),
            "n_in_text_citations": sum(g["n_in_text_citations"] for g in gts),
            "n_ghost": sum(g["n_ghost"] for g in gts),
            "n_orphan": sum(g["n_orphan"] for g in gts),
            "document_ids": [r["document_id"] for r in rows],
            "marker_style": dict(Counter(r["marker_style"] for r in rows)),
            "primary_category": dict(Counter(r["primary_category"] for r in rows).most_common()),
            "student_related": sum(1 for r in rows if r["student_related"]),
        }
    manifest["license_counts"] = dict(Counter(d["license"] for d in docs))
    manifest["bibliography_source"] = dict(
        Counter(d["ground_truth"]["bibliography_source"] for d in docs)
    )
    log = read_jsonl(LOG)
    manifest["collection"] = {
        "processed": len(log),
        "accepted": sum(1 for r in log if r["status"] == "accepted"),
        "reject_reasons": dict(Counter(r["reason"] for r in log if r["status"] == "rejected").most_common()),
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, s in manifest["splits"].items():
        print(f"{name:5s}: {s['n_documents']:5d} docs | {s['n_references']:6d} refs | {s['n_in_text_citations']:6d} cites")
    print(f"Manifest: {MANIFEST}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    h = sub.add_parser("harvest", help="Lấy metadata qua OAI-PMH, lọc license mở + cs.*")
    h.add_argument("--start", default="2023-01-02")
    h.add_argument("--end", default="2026-10-01")
    h.add_argument("--windows", type=int, default=45, help="Số ngày (cửa sổ) cần harvest")
    h.set_defaults(fn=cmd_harvest)

    c = sub.add_parser("collect", help="Tải e-print + PDF, sinh ground truth, kiểm chéo")
    c.add_argument("--target", type=int, default=1000, help="Số tài liệu được nhận cần đạt")
    c.add_argument("--limit", type=int, default=0, help="Tối đa số ứng viên thử trong lượt này (0 = không giới hạn)")
    c.add_argument("--seed", type=int, default=42)
    c.set_defaults(fn=cmd_collect)

    s = sub.add_parser("split", help="Chia train/dev/test chống rò rỉ + ghi manifest")
    s.add_argument("--seed", type=int, default=42)
    s.set_defaults(fn=cmd_split)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
