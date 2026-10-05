"""
VeriCite Benchmark Dataset Integrity & Provenance Validator.

Kiểm tra tự động và đối soát toàn diện bộ dữ liệu benchmark:
1. Schema & Mandatory Fields: Không thiếu bất kỳ trường nào trong schema.
2. Provenance Completeness: Kiểm tra nguồn chứng cứ, ngày kiểm, người gán nhãn, rationale.
3. DOI Integrity: Phải có DOI hợp lệ HOẶC doi_absence_reason giải thích rõ ràng.
4. Duplicate Detection: Phát hiện trùng lặp citation_id và cảnh báo trùng lặp DOI bất thường.
5. Subtype Orthogonality: Phân định rạch ròi giữa ghost_in_text và orphan_reference.
6. Class Imbalance Analysis: Đo lường độ cân bằng các lớp qua Shannon Entropy.
7. Scale Progress Tracking: Báo cáo số mẫu kiểm chứng thực tế vs chỉ tiêu 100–300.
"""

import argparse
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path
import re
import sys
from typing import Optional, List, Dict

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from benchmarks.schema import (
    BenchmarkCitationSample,
    CitationSubtype,
    PrimaryLabel,
    ReviewStatus,
    SampleType,
)


class BenchmarkDatasetValidator:
    """Validator toàn diện cho benchmark dataset của VeriCite."""

    def __init__(self, dataset_path: Path, queue_path: Optional[Path] = None):
        self.dataset_path = Path(dataset_path)
        self.queue_path = Path(queue_path) if queue_path else None
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.samples: list[BenchmarkCitationSample] = []
        self.raw_records: list[dict] = []
        self.queue_records: list[dict] = []

    def load_data(self) -> bool:
        """Đọc và parse dữ liệu JSON."""
        if not self.dataset_path.exists():
            self.errors.append(f"Không tìm thấy file dataset: {self.dataset_path}")
            return False

        try:
            with open(self.dataset_path, "r", encoding="utf-8") as f:
                self.raw_records = json.load(f)
        except Exception as exc:
            self.errors.append(f"Lỗi cú pháp JSON trong {self.dataset_path}: {exc}")
            return False

        if self.queue_path and self.queue_path.exists():
            try:
                with open(self.queue_path, "r", encoding="utf-8") as f:
                    self.queue_records = json.load(f)
            except Exception as exc:
                self.warnings.append(f"Không thể đọc review queue {self.queue_path}: {exc}")

        return True

    def validate(self) -> bool:
        """Thực thi toàn bộ bộ kiểm tra tính toàn vẹn."""
        if not self.load_data():
            return False

        self._check_schema_and_types()
        self._check_duplicates()
        self._check_doi_and_evidence()
        self._check_subtype_orthogonality()
        self._check_class_balance()

        return len(self.errors) == 0

    def _check_schema_and_types(self):
        """Kiểm tra schema và tính hợp lệ của từng record."""
        for idx, rec in enumerate(self.raw_records):
            cit_id = rec.get("citation_id", f"INDEX_{idx}")
            try:
                sample = BenchmarkCitationSample(**rec)
                self.samples.append(sample)
            except Exception as exc:
                self.errors.append(f"[{cit_id}] Schema validation failed: {exc}")

            # Kiểm tra định dạng ngày YYYY-MM-DD
            v_date = rec.get("verification_date")
            if v_date:
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(v_date)):
                    self.errors.append(
                        f"[{cit_id}] 'verification_date' ({v_date}) không đúng định dạng YYYY-MM-DD"
                    )

    def _check_duplicates(self):
        """Kiểm tra citation_id trùng lặp và thống kê DOI."""
        citation_ids = [r.get("citation_id") for r in self.raw_records if r.get("citation_id")]
        id_counts = Counter(citation_ids)
        for cid, count in id_counts.items():
            if count > 1:
                self.errors.append(f"Trùng lặp citation_id: '{cid}' xuất hiện {count} lần!")

        # Kiểm tra DOI trùng lặp giữa các tài liệu khác nhau
        dois = [r.get("doi") for r in self.raw_records if r.get("doi")]
        doi_counts = Counter(dois)
        for doi, count in doi_counts.items():
            if count > 3:
                self.warnings.append(
                    f"DOI '{doi}' xuất hiện {count} lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý)."
                )

    def _check_doi_and_evidence(self):
        """Kiểm tra tính nhất quán của DOI và đường dẫn chứng cứ."""
        for s in self.samples:
            if not s.doi and not s.doi_absence_reason:
                self.errors.append(
                    f"[{s.citation_id}] Thiếu DOI nhưng không có 'doi_absence_reason'."
                )

            # URL chứng cứ phải có định dạng hợp lệ
            if not (s.evidence_source_url.startswith("http://") or
                    s.evidence_source_url.startswith("https://") or
                    s.evidence_source_url.startswith("urn:")):
                self.warnings.append(
                    f"[{s.citation_id}] 'evidence_source_url' ({s.evidence_source_url}) không có tiền tố URL/URN chuẩn."
                )

    def _check_subtype_orthogonality(self):
        """Kiểm tra tính độc lập rạch ròi giữa ghost_in_text và orphan_reference."""
        for s in self.samples:
            if s.subtype == CitationSubtype.GHOST_IN_TEXT:
                if s.raw_reference is not None:
                    self.errors.append(
                        f"[{s.citation_id}] Mẫu ghost_in_text không được phép có raw_reference."
                    )
            elif s.subtype == CitationSubtype.ORPHAN_REFERENCE:
                if s.in_text_claim is not None:
                    self.errors.append(
                        f"[{s.citation_id}] Mẫu orphan_reference không được phép có in_text_claim."
                    )
                if not s.raw_reference:
                    self.errors.append(
                        f"[{s.citation_id}] Mẫu orphan_reference bắt buộc phải có raw_reference trong danh mục."
                    )

    def _check_class_balance(self):
        """Tính toán phân bố lớp và kiểm tra Class Imbalance."""
        if not self.samples:
            return

        total = len(self.samples)
        label_counts = Counter(s.label.value for s in self.samples)
        subtype_counts = Counter(s.subtype.value for s in self.samples)

        # Shannon Diversity Index cho nhãn chính
        # H = -sum(p * ln(p))
        k = len(label_counts)
        if k > 1:
            h = -sum((cnt / total) * math.log(cnt / total) for cnt in label_counts.values())
            h_max = math.log(k)
            balance_ratio = h / h_max
        else:
            balance_ratio = 0.0

        if balance_ratio < 0.65:
            self.warnings.append(
                f"Độ cân bằng lớp (Shannon Balance Index = {balance_ratio:.2f}) dưới ngưỡng tối ưu 0.65. "
                f"Phân bố hiện tại: {dict(label_counts)}"
            )

    def generate_report(self) -> str:
        """Tạo báo cáo chi tiết về kết quả thẩm định và tiến độ quy mô."""
        total = len(self.samples)
        label_counts = Counter(s.label.value for s in self.samples)
        subtype_counts = Counter(s.subtype.value for s in self.samples)
        type_counts = Counter(s.sample_type.value for s in self.samples)
        queue_count = len(self.queue_records)

        status_icon = "PASSED" if len(self.errors) == 0 else "FAILED"

        lines = [
            f"# VeriCite Benchmark Integrity & Provenance Validation Report",
            f"",
            f"- **Trạng thái thẩm định**: `{status_icon}`",
            f"- **Thời điểm kiểm tra**: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`",
            f"- **File dataset**: `{self.dataset_path}`",
            f"- **Tổng số mẫu đã kiểm chứng (Ground Truth)**: **{total}**",
            f"- **Hàng đợi kiểm duyệt (Review Queue)**: **{queue_count}** mẫu đang chờ",
            f"",
            f"---",
            f"",
            f"## 1. Phân bố Lớp & Subtypes",
            f"",
            f"### Phân bố Nhãn chính (Primary Labels):",
            f"| Nhãn (Primary Label) | Số lượng | Tỷ lệ (%) |",
            f"| :--- | :--- | :--- |",
        ]
        for lbl, cnt in label_counts.most_common():
            pct = (cnt / total) * 100 if total > 0 else 0
            lines.append(f"| `{lbl}` | {cnt} | {pct:.1f}% |")

        lines.extend([
            f"",
            f"### Phân bố Chi tiết Subtypes (Đặc biệt phân tách Ghost vs Orphan):",
            f"| Phân loại phụ (Subtype) | Định nghĩa nghiệp vụ | Số lượng | Tỷ lệ (%) |",
            f"| :--- | :--- | :--- | :--- |",
            f"| `valid_citation` | Trích dẫn hợp lệ, tồn tại thật, claim đúng | {subtype_counts.get('valid_citation', 0)} | {(subtype_counts.get('valid_citation', 0)/total)*100:.1f}% |",
            f"| `fabricated_source` | Nguồn bịa đặt hoàn toàn (Type 1) | {subtype_counts.get('fabricated_source', 0)} | {(subtype_counts.get('fabricated_source', 0)/total)*100:.1f}% |",
            f"| `metadata_mismatch` | Nguồn thật nhưng sai tên/năm/tác giả (Type 2) | {subtype_counts.get('metadata_mismatch', 0)} | {(subtype_counts.get('metadata_mismatch', 0)/total)*100:.1f}% |",
            f"| `context_mismatch` | Nguồn thật nhưng claim sai ngữ cảnh (Type 3) | {subtype_counts.get('context_mismatch', 0)} | {(subtype_counts.get('context_mismatch', 0)/total)*100:.1f}% |",
            f"| `ghost_in_text` | Có marker trong bài nhưng **thiếu References** | {subtype_counts.get('ghost_in_text', 0)} | {(subtype_counts.get('ghost_in_text', 0)/total)*100:.1f}% |",
            f"| `orphan_reference` | Có References nhưng **không dẫn trong bài** | {subtype_counts.get('orphan_reference', 0)} | {(subtype_counts.get('orphan_reference', 0)/total)*100:.1f}% |",
            f"",
            f"### Bản chất mẫu (Sample Origin):",
            f"- **Trích dẫn thực nghiệm thật (Real literature)**: {type_counts.get('real', 0)} mẫu ({(type_counts.get('real', 0)/total)*100:.1f}%)",
            f"- **Trích dẫn tạo dựng có kiểm soát (Synthetic/Adversarial)**: {type_counts.get('synthetic', 0)} mẫu ({(type_counts.get('synthetic', 0)/total)*100:.1f}%)",
            f"",
            f"---",
            f"",
            f"## 2. Tiến độ Quy mô Benchmark (Target: 100–300 citations)",
            f"",
            f"- **Mục tiêu khởi đầu tối thiểu**: 100 trích dẫn.",
            f"- **Số mẫu kiểm chứng hiện có**: **{total}** trích dẫn (Đạt **{min(100.0, (total/100)*100):.1f}%** mốc tối thiểu).",
            f"- **Mục tiêu quy mô luận văn**: 300 trích dẫn.",
            f"- **Khoảng cách cần bổ sung thêm**: **{max(0, 300 - total)}** mẫu.",
            f"- **Quy trình bổ sung**: Sử dụng `benchmarks/data/annotation_review_queue.json` ({queue_count} mẫu) để gán nhãn thủ công từng đợt theo protocol khoa học, **tuyệt đối không dùng LLM sinh nhãn bừa bãi** để ép số lượng.",
            f"",
            f"---",
            f"",
            f"## 3. Lỗi và Cảnh báo Thẩm định",
            f"",
            f"- **Tổng số lỗi vi phạm (Errors)**: **{len(self.errors)}**",
            f"- **Tổng số cảnh báo (Warnings)**: **{len(self.warnings)}**",
            f"",
        ])

        if self.errors:
            lines.append("### Danh sách lỗi bắt buộc sửa:")
            for err in self.errors:
                lines.append(f"- ❌ {err}")
            lines.append("")

        if self.warnings:
            lines.append("### Danh sách cảnh báo cần lưu ý:")
            for warn in self.warnings:
                lines.append(f"- ⚠️ {warn}")
            lines.append("")

        if not self.errors and not self.warnings:
            lines.append("✅ Bộ dữ liệu hoàn hảo, không có bất kỳ lỗi vi phạm provenance hay cảnh báo cấu trúc nào.")

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="VeriCite Benchmark Dataset Integrity Validator")
    parser.add_argument(
        "--dataset",
        default=str(PROJECT_ROOT / "benchmarks" / "data" / "verified_citations_benchmark.json"),
        help="Đường dẫn file JSON benchmark cần thẩm định",
    )
    parser.add_argument(
        "--queue",
        default=str(PROJECT_ROOT / "benchmarks" / "data" / "annotation_review_queue.json"),
        help="Đường dẫn file JSON annotation review queue",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Thoát với mã lỗi 1 nếu có bất kỳ error nào",
    )
    parser.add_argument(
        "--report",
        default=str(PROJECT_ROOT / "benchmarks" / "reports" / "dataset_validation_report.md"),
        help="Đường dẫn file Markdown lưu báo cáo thẩm định",
    )
    args = parser.parse_args()

    validator = BenchmarkDatasetValidator(
        dataset_path=Path(args.dataset),
        queue_path=Path(args.queue) if args.queue else None,
    )

    valid = validator.validate()
    report = validator.generate_report()

    print(report)

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\nĐã lưu báo cáo thẩm định vào: {report_path}")

    if args.strict and not valid:
        sys.exit(1)


if __name__ == "__main__":
    main()
