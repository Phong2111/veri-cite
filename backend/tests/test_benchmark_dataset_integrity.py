"""
Unit tests for VeriCite Benchmark Dataset Integrity & Provenance.

Runs offline without external network calls.
Validates:
1. Schema conformity: every record satisfies BenchmarkCitationSample.
2. Sublabel orthogonality: ghost_in_text and orphan_reference are distinct.
3. Provenance completeness: DOI absence reasons, evidence URLs, rationales.
4. Real vs. Synthetic tagging: no fake data disguised as real.
5. Review queue separation: unverified samples are not counted in ground truth.
6. Class distribution balance.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
BACKEND_ROOT = PROJECT_ROOT / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

import json
import pytest

from benchmarks.schema import (
    BenchmarkCitationSample,
    CitationSubtype,
    PrimaryLabel,
    ReviewStatus,
    SampleType,
)
from benchmarks.scripts.validate_dataset import BenchmarkDatasetValidator

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATASET_PATH = PROJECT_ROOT / "benchmarks" / "data" / "verified_citations_benchmark.json"
QUEUE_PATH = PROJECT_ROOT / "benchmarks" / "data" / "annotation_review_queue.json"


@pytest.fixture(scope="module")
def benchmark_data():
    assert DATASET_PATH.exists(), f"Dataset file not found at {DATASET_PATH}"
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        records = json.load(f)
    samples = [BenchmarkCitationSample(**r) for r in records]
    return samples


def test_dataset_size_and_schema_conformity(benchmark_data):
    """Quy mô tối thiểu 100 mẫu và 100% bản ghi tuân thủ schema Pydantic."""
    assert len(benchmark_data) >= 100, f"Quy mô hiện tại ({len(benchmark_data)}) chưa đạt mốc tối thiểu 100"
    for sample in benchmark_data:
        assert isinstance(sample, BenchmarkCitationSample)
        assert sample.citation_id != ""
        assert len(sample.rationale) >= 10
        assert sample.verification_date != ""


def test_unique_citation_ids(benchmark_data):
    """Tất cả citation_id trong benchmark phải duy nhất tuyệt đối."""
    ids = [s.citation_id for s in benchmark_data]
    assert len(ids) == len(set(ids)), f"Có citation_id bị trùng lặp: {len(ids) - len(set(ids))}"


def test_sublabel_separation_ghost_vs_orphan(benchmark_data):
    """
    Tách biệt hoàn toàn giữa:
    - ghost_in_text: Có marker trong bài nhưng raw_reference = None.
    - orphan_reference: Có raw_reference nhưng in_text_claim = None.
    """
    ghosts = [s for s in benchmark_data if s.subtype == CitationSubtype.GHOST_IN_TEXT]
    orphans = [s for s in benchmark_data if s.subtype == CitationSubtype.ORPHAN_REFERENCE]

    assert len(ghosts) >= 10, f"Số lượng ghost citations ({len(ghosts)}) quá ít"
    assert len(orphans) >= 10, f"Số lượng orphan references ({len(orphans)}) quá ít"

    for g in ghosts:
        assert g.raw_reference is None, f"Ghost citation {g.citation_id} không được có raw_reference"
        assert g.in_text_claim is not None or g.marker is not None
        assert g.doi_absence_reason is not None

    for o in orphans:
        assert o.in_text_claim is None, f"Orphan reference {o.citation_id} không được có in_text_claim"
        assert o.raw_reference is not None, f"Orphan reference {o.citation_id} bắt buộc phải có raw_reference"
        assert o.doi is not None or o.doi_absence_reason is not None


def test_doi_integrity_and_absence_reason(benchmark_data):
    """Bắt buộc có DOI HOẶC doi_absence_reason cụ thể."""
    for s in benchmark_data:
        if s.doi is None:
            assert s.doi_absence_reason is not None and len(s.doi_absence_reason.strip()) > 3, (
                f"Mẫu {s.citation_id} thiếu DOI nhưng không có lý do thỏa đáng"
            )
        else:
            assert not s.doi.startswith("http"), (
                f"Mẫu {s.citation_id} có DOI chứa URL prefix: {s.doi}"
            )


def test_real_vs_synthetic_attribution(benchmark_data):
    """
    Phân định rạch ròi real vs synthetic.
    Mẫu real phải có DOI thật và xuất xứ từ tài liệu học thuật thật.
    """
    real_samples = [s for s in benchmark_data if s.sample_type == SampleType.REAL]
    synthetic_samples = [s for s in benchmark_data if s.sample_type == SampleType.SYNTHETIC]

    assert len(real_samples) >= 15, "Cần tối thiểu 15 mẫu real literature thật sự"
    assert len(synthetic_samples) >= 70, "Cần các mẫu synthetic/adversarial được kiểm soát"

    for r in real_samples:
        assert r.doi is not None, f"Mẫu real {r.citation_id} phải có DOI thật"
        assert r.subtype == CitationSubtype.VALID_CITATION
        assert r.label == PrimaryLabel.VERIFIED


def test_review_queue_isolation():
    """Hàng đợi kiểm duyệt tồn tại độc lập và các mẫu chưa thẩm định không bị gán nhãn ép buộc."""
    assert QUEUE_PATH.exists(), f"Không tìm thấy review queue tại {QUEUE_PATH}"
    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        queue_records = json.load(f)

    assert len(queue_records) >= 30, "Cần có danh sách ứng viên trong hàng đợi kiểm duyệt để mở rộng lên 300 mẫu"
    for q in queue_records:
        assert q["review_status"] == "queued_for_review"
        assert "notes" in q


def test_validator_execution_clean():
    """Chạy toàn bộ validator script và xác nhận 0 errors."""
    validator = BenchmarkDatasetValidator(dataset_path=DATASET_PATH, queue_path=QUEUE_PATH)
    success = validator.validate()
    assert success is True, f"Validator phát hiện lỗi: {validator.errors}"
    assert len(validator.errors) == 0
