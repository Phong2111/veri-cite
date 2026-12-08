"""
Unit tests for VeriCite Benchmark Group-Level Anti-Leakage Train/Dev/Test Split.

Validates:
1. Zero paper/document overlap across Train, Dev, and Test splits.
2. Zero referenced DOI overlap across Train, Dev, and Test splits.
3. Co-location of all adversarial variants and perturbations of the same paper.
4. Exact deterministic reproducibility with fixed seed.
5. Manifest integrity and SHA-256 dataset binding.
6. Subtype and label representation across all splits.
7. Unsafe/unverifiable sample detection (fail-fast instead of arbitrary assignment).
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
BACKEND_ROOT = PROJECT_ROOT / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from benchmarks.scripts.split_benchmark import (
    BenchmarkGroupSplitter,
    compute_file_sha256,
    normalize_doi,
)

DATASET_PATH = PROJECT_ROOT / "benchmarks" / "data" / "verified_citations_benchmark.json"
MANIFEST_PATH = PROJECT_ROOT / "benchmarks" / "data" / "benchmark_split_manifest.json"
SPLITS_DIR = PROJECT_ROOT / "benchmarks" / "data" / "splits"
REPORT_PATH = PROJECT_ROOT / "benchmarks" / "reports" / "split_distribution_report.md"


@pytest.fixture(scope="module")
def manifest_data():
    """Load split manifest."""
    assert MANIFEST_PATH.exists(), f"Manifest file missing: {MANIFEST_PATH}"
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def split_files():
    """Load individual train, dev, and test JSON files."""
    splits = {}
    for name in ["train", "dev", "test"]:
        file_path = SPLITS_DIR / f"{name}.json"
        assert file_path.exists(), f"Split file missing: {file_path}"
        with open(file_path, "r", encoding="utf-8") as f:
            splits[name] = json.load(f)
    return splits


def test_manifest_metadata_and_hash_integrity(manifest_data):
    """Verify manifest records the real SHA256 of the dataset and total counts match."""
    meta = manifest_data["metadata"]
    actual_sha = compute_file_sha256(DATASET_PATH)
    # Git checkouts on Linux normalize CRLF -> LF, whereas the frozen manifest was
    # generated on Windows (CRLF); accept either exact raw bytes or CRLF-normalized bytes.
    raw_bytes = DATASET_PATH.read_bytes()
    crlf_sha = hashlib.sha256(
        raw_bytes.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    ).hexdigest()
    assert meta["dataset_sha256"] in (actual_sha, crlf_sha), (
        "Manifest SHA-256 does not match dataset file"
    )

    total = meta["total_samples"]
    summ = manifest_data["summary_by_split"]
    assert total == summ["train"]["sample_count"] + summ["dev"]["sample_count"] + summ["test"]["sample_count"]
    assert meta["random_seed"] == 42
    assert "frozen_test_set_policy" in meta
    assert "FROZEN" in meta["frozen_test_set_policy"].upper()


def test_splits_pairwise_disjoint_document_ids(manifest_data):
    """Verify NO document_id appears in more than one split."""
    summ = manifest_data["summary_by_split"]
    docs_train = set(summ["train"]["documents"])
    docs_dev = set(summ["dev"]["documents"])
    docs_test = set(summ["test"]["documents"])

    assert len(docs_train & docs_dev) == 0, f"Document leakage Train-Dev: {docs_train & docs_dev}"
    assert len(docs_train & docs_test) == 0, f"Document leakage Train-Test: {docs_train & docs_test}"
    assert len(docs_dev & docs_test) == 0, f"Document leakage Dev-Test: {docs_dev & docs_test}"


def test_splits_pairwise_disjoint_referenced_dois(manifest_data):
    """Verify NO referenced paper DOI appears in more than one split."""
    citation_splits = manifest_data["citation_splits"]
    dois_by_split = {"train": set(), "dev": set(), "test": set()}

    for item in citation_splits:
        doi = item.get("doi")
        if doi:
            dois_by_split[item["split"]].add(doi)

    train_dois = dois_by_split["train"]
    dev_dois = dois_by_split["dev"]
    test_dois = dois_by_split["test"]

    assert len(train_dois & dev_dois) == 0, f"DOI leakage Train-Dev: {train_dois & dev_dois}"
    assert len(train_dois & test_dois) == 0, f"DOI leakage Train-Test: {train_dois & test_dois}"
    assert len(dev_dois & test_dois) == 0, f"DOI leakage Dev-Test: {dev_dois & test_dois}"


def test_splits_pairwise_disjoint_group_ids(manifest_data):
    """Verify group assignments are mutually exclusive across splits."""
    grp_to_split = manifest_data["group_to_split"]
    groups_by_split = {"train": set(), "dev": set(), "test": set()}

    for grp_id, split_name in grp_to_split.items():
        groups_by_split[split_name].add(grp_id)

    assert len(groups_by_split["train"] & groups_by_split["dev"]) == 0
    assert len(groups_by_split["train"] & groups_by_split["test"]) == 0
    assert len(groups_by_split["dev"] & groups_by_split["test"]) == 0
    assert len(grp_to_split) == 11


def test_adversarial_variants_and_clones_co_located(manifest_data):
    """Verify all adversarial variants and perturbations of a paper stay in the same split."""
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    cit_split = {item["citation_id"]: item["split"] for item in manifest_data["citation_splits"]}

    # Group by document_id: all citations in any document must have the exact same split
    doc_splits = {}
    for sample in dataset:
        cid = sample["citation_id"]
        did = sample["document_id"]
        sp = cit_split[cid]
        if did in doc_splits:
            assert doc_splits[did] == sp, f"Citation {cid} in doc {did} split {sp} differs from doc split {doc_splits[did]}"
        else:
            doc_splits[did] = sp

    # Group by normalized DOI: all citations referencing the same DOI must have the exact same split
    doi_splits = {}
    for sample in dataset:
        cid = sample["citation_id"]
        doi = normalize_doi(sample.get("doi"))
        if not doi:
            continue
        sp = cit_split[cid]
        if doi in doi_splits:
            assert doi_splits[doi] == sp, f"Citation {cid} referencing DOI {doi} in split {sp} contradicts {doi_splits[doi]}"
        else:
            doi_splits[doi] = sp


def test_split_reproducibility():
    """Verify that running the splitter with identical seed produces bitwise identical assignments."""
    splitter_a = BenchmarkGroupSplitter(dataset_path=DATASET_PATH, seed=42)
    splitter_a.load_and_validate_provenance()
    splitter_a.cluster_groups()
    tr_a, dv_a, te_a = splitter_a.partition_groups()

    splitter_b = BenchmarkGroupSplitter(dataset_path=DATASET_PATH, seed=42)
    splitter_b.load_and_validate_provenance()
    splitter_b.cluster_groups()
    tr_b, dv_b, te_b = splitter_b.partition_groups()

    assert tr_a == tr_b
    assert dv_a == dv_b
    assert te_a == te_b
    assert splitter_a.citation_split_map == splitter_b.citation_split_map


def test_all_subtypes_and_labels_represented_in_all_splits(split_files):
    """Verify every split has balanced representation across all 6 subtypes and primary labels."""
    expected_subtypes = {
        "valid_citation",
        "fabricated_source",
        "metadata_mismatch",
        "context_mismatch",
        "ghost_in_text",
        "orphan_reference",
    }
    expected_labels = {
        "VERIFIED",
        "HALLUCINATED",
        "SUSPICIOUS",
        "METADATA_MISMATCH",
    }

    for sp_name, sp_data in split_files.items():
        samples = sp_data["samples"]
        subs = set(s["subtype"] for s in samples)
        lbls = set(s["label"] for s in samples)

        assert expected_subtypes == subs, f"Split {sp_name} missing subtypes: {expected_subtypes - subs}"
        assert expected_labels == lbls, f"Split {sp_name} missing labels: {expected_labels - lbls}"


def test_frozen_test_set_isolation(split_files):
    """Verify test set has explicit frozen disclaimers and flags."""
    test_data = split_files["test"]
    assert test_data["frozen"] is True
    assert "FROZEN TEST SET" in test_data["disclaimer"].upper()
    assert test_data["count"] == 45


def test_unsafe_provenance_sample_fails_loudly():
    """Verify that an ambiguous/corrupt sample without provenance is rejected rather than split blindly."""
    corrupt_samples = [
        {
            "document_id": "test_doc.pdf",
            "citation_id": "CORRUPT_01",
            "raw_reference": "Unknown source without DOI",
            "doi": None,
            "doi_absence_reason": None,  # Missing absence reason
            "label": "VERIFIED",
            "subtype": "valid_citation",
        }
    ]

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(corrupt_samples, tmp)
        tmp_path = Path(tmp.name)

    try:
        splitter = BenchmarkGroupSplitter(dataset_path=tmp_path, seed=42)
        with pytest.raises(ValueError) as excinfo:
            splitter.load_and_validate_provenance()
        assert "invalid provenance for safe grouping" in str(excinfo.value)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
