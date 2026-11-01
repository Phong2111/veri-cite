"""
Merge synthetic essay PDFs into a single combined PDF for Turnitin baseline evaluation.

Default behavior merges the initial 15 synthetic essays (synthetic_essay_01.pdf .. synthetic_essay_15.pdf)
corresponding to Section 4.6 & Table 5 of the ICCIES 2027 paper.

Usage:
    python benchmarks/scripts/merge_turnitin_essays.py
    python benchmarks/scripts/merge_turnitin_essays.py --count 40 --output benchmarks/reports/turnitin_40_synthetic_essays.pdf
"""

import argparse
import sys
from pathlib import Path
import fitz  # PyMuPDF

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_PDF_DIR = PROJECT_ROOT / "benchmarks" / "raw_pdfs"
DEFAULT_OUTPUT = PROJECT_ROOT / "benchmarks" / "reports" / "turnitin_15_synthetic_essays.pdf"


def merge_synthetic_essays(count: int = 15, output_path: Path = DEFAULT_OUTPUT) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    merged_doc = fitz.open()
    merged_files = []

    for idx in range(1, count + 1):
        pdf_file = RAW_PDF_DIR / f"synthetic_essay_{idx:02d}.pdf"
        if not pdf_file.exists():
            raise FileNotFoundError(f"Không tìm thấy file: {pdf_file}")

        with fitz.open(str(pdf_file)) as src_doc:
            merged_doc.insert_pdf(src_doc)
            merged_files.append((pdf_file.name, len(src_doc)))

    merged_doc.save(str(output_path))
    total_pages = len(merged_doc)
    merged_doc.close()

    print("=" * 65)
    print(f"📄 ĐÃ GHÉP THÀNH CÔNG {len(merged_files)} FILE PDF CHO THỰC NGHIỆM TURNITIN")
    print("=" * 65)
    for idx, (fname, pages) in enumerate(merged_files, 1):
        print(f"  [{idx:02d}/{len(merged_files):02d}] {fname} (Trang {idx}: {pages} page)")
    print("-" * 65)
    print(f"✅ Tổng số bài tiểu luận : {len(merged_files)} bài ({len(merged_files) * 5} in-text citations)")
    print(f"✅ Tổng số trang PDF     : {total_pages} trang")
    print(f"📁 File xuất ra          : {output_path}")
    print("=" * 65)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ghép các file synthetic_essay_*.pdf thành một file PDF duy nhất để nộp kiểm tra Turnitin."
    )
    parser.add_argument(
        "--count",
        type=int,
        default=15,
        help="Số lượng bài synthetic essay cần ghép tính từ bài 01 (mặc định: 15).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Đường dẫn file PDF đầu ra.",
    )
    args = parser.parse_args()
    merge_synthetic_essays(count=args.count, output_path=args.output)


if __name__ == "__main__":
    main()

