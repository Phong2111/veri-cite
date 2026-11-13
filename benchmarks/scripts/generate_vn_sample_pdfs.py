"""
Generate Vietnamese & Bilingual Sample Academic Essay PDFs for VeriCite E2E Testing.

Reads test cases from `benchmarks/data/vn_citations_benchmark.json` (or fallback
built-in fixtures) and renders clean multi-page A4 PDFs using bundled DejaVuSans
TrueType fonts so all Vietnamese Unicode diacritics (Ă, Â, Đ, Ê, Ô, Ơ, Ư, tone marks)
extract losslessly via PyMuPDF.

Generated files:
  - benchmarks/raw_pdfs/vn_essay_sample.pdf          (Pure Vietnamese APA-style essay)
  - benchmarks/raw_pdfs/vn_en_bilingual_sample.pdf   (VN/EN bilingual IEEE-style essay with subgroups)

Usage:
  python -m benchmarks.scripts.generate_vn_sample_pdfs
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FONT_DIR = PROJECT_ROOT / "backend" / "app" / "assets" / "fonts"
DEFAULT_BENCHMARK = PROJECT_ROOT / "benchmarks" / "data" / "vn_citations_benchmark.json"
DEFAULT_OUT_DIR = PROJECT_ROOT / "benchmarks" / "raw_pdfs"


def _resolve_fonts() -> Tuple[Path, Path]:
    regular = FONT_DIR / "DejaVuSans.ttf"
    bold = FONT_DIR / "DejaVuSans-Bold.ttf"
    if not regular.exists():
        raise FileNotFoundError(f"Bundled font missing: {regular}")
    if not bold.exists():
        bold = regular
    return regular, bold


def _wrap_text(text: str, font: pymupdf.Font, fontsize: float, max_width: float) -> List[str]:
    lines: List[str] = []
    for raw_line in text.split("\n"):
        words = raw_line.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if font.text_length(candidate, fontsize=fontsize) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def render_blocks_to_pdf(out_path: Path, blocks: List[Dict[str, Any]]) -> Path:
    """
    Render structured text blocks (`heading`, `subheading`, `body`, `ref`) to A4 PDF
    with embedded TrueType fonts preserving full Vietnamese UTF-8 codepoints.
    """
    regular_path, bold_path = _resolve_fonts()
    regular_font = pymupdf.Font(fontfile=str(regular_path))
    bold_font = pymupdf.Font(fontfile=str(bold_path))

    page_w, page_h = 595.0, 842.0  # A4
    margin_x = 54.0
    margin_top = 56.0
    margin_bottom = 54.0
    max_width = page_w - 2 * margin_x

    doc = pymupdf.open()

    def _new_page() -> pymupdf.Page:
        p = doc.new_page(width=page_w, height=page_h)
        p.insert_font(fontname="dv_reg", fontfile=str(regular_path))
        p.insert_font(fontname="dv_bold", fontfile=str(bold_path))
        return p

    page = _new_page()
    y = margin_top

    style_map = {
        "title": (14.5, True, "dv_bold", bold_font, 19.0, 8.0),
        "heading": (11.5, True, "dv_bold", bold_font, 16.0, 6.0),
        "subheading": (10.5, True, "dv_bold", bold_font, 14.5, 4.0),
        "body": (10.0, False, "dv_reg", regular_font, 14.2, 6.0),
        "ref": (9.5, False, "dv_reg", regular_font, 13.5, 5.0),
    }

    for blk in blocks:
        kind = blk.get("type", "body")
        text = str(blk.get("text", "")).strip()
        if not text:
            continue
        fontsize, _is_bold, fontname, measure_font, line_h, space_after = style_map.get(
            kind, style_map["body"]
        )
        indent = 16.0 if kind == "ref" else 0.0
        wrapped = _wrap_text(text, measure_font, fontsize, max_width - indent)

        for idx, line in enumerate(wrapped):
            if y + line_h > page_h - margin_bottom:
                page = _new_page()
                y = margin_top
            x = margin_x + (indent if idx > 0 else 0.0)
            page.insert_text(
                (x, y + fontsize),
                line,
                fontname=fontname,
                fontsize=fontsize,
                color=(0.08, 0.08, 0.1),
            )
            y += line_h
        y += space_after

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    doc.close()
    return out_path


def build_sample_documents(benchmark_data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    """Build block layouts for `vn_essay_sample.pdf` and `vn_en_bilingual_sample.pdf`."""
    samples = benchmark_data.get("samples", [])
    by_doc: Dict[str, List[Dict[str, Any]]] = {}
    for s in samples:
        by_doc.setdefault(s["document_id"], []).append(s)

    layouts: Dict[str, List[Dict[str, Any]]] = {}

    # 1. Pure Vietnamese APA-style essay
    vn_items = by_doc.get("vn_essay_sample.pdf", [])
    vn_blocks: List[Dict[str, Any]] = [
        {
            "type": "title",
            "text": "ỨNG DỤNG HỌC SÂU VÀ XỬ LÝ NGÔN NGỮ TỰ NHIÊN TRONG GIÁO DỤC ĐẠI HỌC VIỆT NAM",
        },
        {
            "type": "body",
            "text": (
                "Trong bối cảnh chuyển đổi số giáo dục đại học tại Việt Nam, việc kiểm chứng tính xác thực "
                "của tài liệu khoa học và phát hiện trích dẫn sai lệch đang ngày càng trở nên cấp thiết."
            ),
        },
        {"type": "heading", "text": "1. Tổng quan nghiên cứu và cơ sở lý thuyết"},
    ]
    for s in vn_items:
        claim = (s.get("in_text_claim") or "").strip()
        if claim:
            vn_blocks.append({"type": "body", "text": claim})

    vn_blocks.append({"type": "heading", "text": "TÀI LIỆU THAM KHẢO"})
    for s in vn_items:
        raw_ref = (s.get("raw_reference") or "").strip()
        if raw_ref:
            vn_blocks.append({"type": "ref", "text": raw_ref})
    layouts["vn_essay_sample.pdf"] = vn_blocks

    # 2. Bilingual Vietnamese-English IEEE-style essay with language subgroups
    bi_items = by_doc.get("vn_en_bilingual_sample.pdf", [])
    bi_blocks: List[Dict[str, Any]] = [
        {
            "type": "title",
            "text": "ĐÁNH GIÁ ĐỘ TIN CẬY TRÍCH DẪN HỌC THUẬT ĐA NGÔN NGỮ (VIỆT – ANH) TRONG HỆ THỐNG CHỨNG THỰC KHOA HỌC",
        },
        {
            "type": "body",
            "text": (
                "Nghiên cứu này trình bày kiến trúc kết hợp tra cứu chỉ mục địa phương tiếng Việt (VJOL OAI-PMH) "
                "và các cơ sở dữ liệu mở quốc tế nhằm xác minh đồng thời cả tài liệu tiếng Việt lẫn tiếng Anh."
            ),
        },
        {"type": "heading", "text": "2. Phân tích thực nghiệm đa ngôn ngữ"},
    ]
    for s in bi_items:
        claim = (s.get("in_text_claim") or "").strip()
        if claim:
            bi_blocks.append({"type": "body", "text": claim})

    bi_blocks.append({"type": "heading", "text": "Tài liệu tham khảo"})
    vn_refs = [s for s in bi_items if s.get("raw_reference") and s.get("language") == "vi"]
    en_refs = [s for s in bi_items if s.get("raw_reference") and s.get("language") != "vi"]
    if vn_refs:
        bi_blocks.append({"type": "subheading", "text": "Tiếng Việt"})
        for s in vn_refs:
            bi_blocks.append({"type": "ref", "text": s["raw_reference"]})
    if en_refs:
        bi_blocks.append({"type": "subheading", "text": "Tiếng Anh"})
        for s in en_refs:
            bi_blocks.append({"type": "ref", "text": s["raw_reference"]})
    layouts["vn_en_bilingual_sample.pdf"] = bi_blocks

    return layouts


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Vietnamese/bilingual test essay PDFs.")
    parser.add_argument("--benchmark", default=str(DEFAULT_BENCHMARK), help="Path to vn_citations_benchmark.json")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Output directory for PDFs")
    args = parser.parse_args()

    benchmark_path = Path(args.benchmark)
    out_dir = Path(args.out_dir)
    data = json.loads(benchmark_path.read_text(encoding="utf-8"))
    layouts = build_sample_documents(data)

    for filename, blocks in layouts.items():
        target = out_dir / filename
        render_blocks_to_pdf(target, blocks)
        print(f"Generated {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
