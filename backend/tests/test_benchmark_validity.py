"""
Unit and integration tests for VeriCite Benchmark Evaluation Validity.

Verifies:
1. Metric sensitivity: changing input predictions directly alters accuracy, recall, and F1.
2. Missing annotations do NOT produce default 100% (return None / N/A).
3. Decision benchmark fixtures possess explicit provenance and prevent label leakage.
4. Generated report metadata accurately documents mode, labeled counts, executed tiers, and limitations.
5. Split-aware evaluation (--split {train, dev, test}) accurately filters benchmark documents and fixtures.
"""

import json
from pathlib import Path
import pytest

from benchmarks.evaluate import (
    calculate_classification_metrics,
    format_metric,
    load_split_info,
    normalize_verdict_and_type,
    ExtractionBenchmark,
    DecisionBenchmark,
)
from backend.app.modules.decision_engine.rules import (
    DecisionInput,
    NeuroSymbolicRuleEngine,
    RuleDecision,
)
from backend.app.schemas.citation import ReferenceEntry, InTextCitation
from backend.app.modules.validator.verification_service import VerificationResult
from backend.app.modules.neuro_checker.similarity import SimilarityResult
from backend.app.modules.neuro_checker.nli_checker import NLIResult
from backend.app.core.constants import VerificationStatus, ErrorType, APISource


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def test_metric_sensitivity_to_prediction_changes():
    """Chứng minh: Thay đổi dự đoán đầu vào làm thay đổi metrics tương ứng."""
    labels = ["VERIFIED", "SUSPICIOUS", "HALLUCINATED"]

    # 1. Tập dự đoán đúng 100%
    perfect_items = [
        {"gt_label": "VERIFIED", "pred_label": "VERIFIED"},
        {"gt_label": "VERIFIED", "pred_label": "VERIFIED"},
        {"gt_label": "SUSPICIOUS", "pred_label": "SUSPICIOUS"},
        {"gt_label": "SUSPICIOUS", "pred_label": "SUSPICIOUS"},
        {"gt_label": "HALLUCINATED", "pred_label": "HALLUCINATED"},
        {"gt_label": "HALLUCINATED", "pred_label": "HALLUCINATED"},
    ]
    perfect_metrics = calculate_classification_metrics(perfect_items, labels)
    assert perfect_metrics["accuracy"] == 100.0
    assert perfect_metrics["macro_f1"] == 100.0
    assert perfect_metrics["binary_defect"]["f1_score"] == 100.0

    # 2. Thay đổi dự đoán: làm sai lệch 2 mẫu
    corrupted_items = [
        {"gt_label": "VERIFIED", "pred_label": "HALLUCINATED"},  # Sai: Đổi thành Hallucinated
        {"gt_label": "VERIFIED", "pred_label": "VERIFIED"},
        {"gt_label": "SUSPICIOUS", "pred_label": "VERIFIED"},      # Sai: Bỏ sót defect
        {"gt_label": "SUSPICIOUS", "pred_label": "SUSPICIOUS"},
        {"gt_label": "HALLUCINATED", "pred_label": "HALLUCINATED"},
        {"gt_label": "HALLUCINATED", "pred_label": "HALLUCINATED"},
    ]
    corrupted_metrics = calculate_classification_metrics(corrupted_items, labels)

    # Assert metrics giảm rõ rệt, chứng minh không bị gán cứng
    assert corrupted_metrics["accuracy"] < 100.0
    assert corrupted_metrics["accuracy"] == pytest.approx(66.7, abs=0.2)
    assert corrupted_metrics["macro_f1"] < 100.0
    assert corrupted_metrics["binary_defect"]["f1_score"] < 100.0

    # 3. Đảo ngược hoàn toàn dự đoán: Accuracy phải về 0%
    inverted_items = [
        {"gt_label": "VERIFIED", "pred_label": "HALLUCINATED"},
        {"gt_label": "VERIFIED", "pred_label": "SUSPICIOUS"},
        {"gt_label": "SUSPICIOUS", "pred_label": "VERIFIED"},
        {"gt_label": "SUSPICIOUS", "pred_label": "HALLUCINATED"},
        {"gt_label": "HALLUCINATED", "pred_label": "VERIFIED"},
        {"gt_label": "HALLUCINATED", "pred_label": "SUSPICIOUS"},
    ]
    inverted_metrics = calculate_classification_metrics(inverted_items, labels)
    assert inverted_metrics["accuracy"] == 0.0
    assert inverted_metrics["macro_f1"] == 0.0


def test_missing_annotations_never_yield_default_100():
    """Chứng minh: Thiếu annotation không thể tạo ra kết quả 100% mặc định."""
    labels = ["VERIFIED", "SUSPICIOUS", "HALLUCINATED"]

    # 1. Khi danh sách đánh giá rỗng (không có annotation nào)
    empty_items = []
    empty_metrics = calculate_classification_metrics(empty_items, labels)
    assert empty_metrics["accuracy"] is None
    assert empty_metrics["macro_f1"] is None
    assert format_metric(empty_metrics["accuracy"]) == "N/A"
    assert format_metric(empty_metrics["macro_f1"]) == "N/A"

    # 2. Khi một class không có support nào trong ground truth
    partial_items = [
        {"gt_label": "VERIFIED", "pred_label": "VERIFIED"},
        {"gt_label": "VERIFIED", "pred_label": "VERIFIED"},
    ]
    partial_metrics = calculate_classification_metrics(partial_items, labels)
    # Class SUSPICIOUS và HALLUCINATED không có mẫu nào -> F1 score phải là None, không phải 100%
    assert partial_metrics["per_class"]["SUSPICIOUS"]["f1_score"] is None
    assert partial_metrics["per_class"]["HALLUCINATED"]["f1_score"] is None
    assert format_metric(partial_metrics["per_class"]["SUSPICIOUS"]["f1_score"]) == "N/A"


def test_decision_fixtures_provenance_and_no_label_leakage():
    """Chứng minh: Decision fixtures có provenance đầy đủ và engine không bị rò rỉ nhãn khi chạy."""
    fixtures_file = PROJECT_ROOT / "benchmarks" / "data" / "decision_fixtures.json"
    assert fixtures_file.exists(), f"Missing fixtures file: {fixtures_file}"

    with open(fixtures_file, "r", encoding="utf-8") as f:
        fixtures = json.load(f)

    assert len(fixtures) >= 50, f"Expected at least 50 fixtures, found {len(fixtures)}"

    engine = NeuroSymbolicRuleEngine()

    for fix in fixtures:
        # 1. Kiểm tra Provenance
        prov = fix.get("provenance")
        assert prov is not None, f"Fixture {fix['case_id']} lacks provenance"
        assert prov.get("provenance_type"), f"Fixture {fix['case_id']} lacks provenance_type"
        assert prov.get("source"), f"Fixture {fix['case_id']} lacks provenance source"
        assert prov.get("description"), f"Fixture {fix['case_id']} lacks description"

        # 2. Kiểm tra tính độc lập: input không chứa expected_label
        inp = fix["input"]
        assert "expected_verdict" not in inp
        assert "expected_error_type" not in inp

        # 3. Chạy engine chỉ với input
        ref = ReferenceEntry(**inp["reference"])
        intexts = [InTextCitation(**it) for it in inp.get("in_text_citations", [])]
        v_res = VerificationResult(**inp["verification_result"]) if inp.get("verification_result") else None
        s_res = SimilarityResult(**inp["similarity_result"]) if inp.get("similarity_result") else None
        n_res = NLIResult(**inp["nli_result"]) if inp.get("nli_result") else None

        d_in = DecisionInput(
            reference=ref,
            in_text_citations=intexts,
            verification_result=v_res,
            similarity_result=s_res,
            nli_result=n_res,
            is_orphan=inp.get("is_orphan", False),
            is_ghost=inp.get("is_ghost", False),
        )
        dec = engine.evaluate(d_in)
        assert dec.verdict is not None
        assert dec.rule_id is not None


def test_report_metadata_and_limitations_completeness(tmp_path):
    """Chứng minh: Report ghi rõ loại benchmark, số tài liệu/citation có nhãn, tầng đã chạy, nguồn dữ liệu và giới hạn."""
    fixtures_file = PROJECT_ROOT / "benchmarks" / "data" / "decision_fixtures.json"
    evaluator = DecisionBenchmark(fixtures_path=fixtures_file, output_dir=tmp_path)
    results = evaluator.run()

    # Kiểm tra metadata trong JSON
    meta = results["metadata"]
    assert results["benchmark_mode"] == "decision"
    assert meta["total_fixtures"] == 85
    assert meta["labeled_fixtures_count"] == 85
    assert "Tầng 4" in meta["executed_stages"][0]
    assert len(meta["data_provenance"]) > 10
    assert len(meta["limitations"]) > 10

    # Kiểm tra nội dung Markdown report
    md_file = tmp_path / "decision_benchmark_report.md"
    assert md_file.exists()
    content = md_file.read_text(encoding="utf-8")
    assert "Mode 2: Decision Rule Engine" in content
    assert "Nguồn gốc dữ liệu (Provenance):" in content
    assert "Giới hạn thực nghiệm:" in content
    assert "Ma trận Nhầm lẫn (Confusion Matrix)" in content


def test_unannotated_documents_do_not_produce_100_percent_extraction(tmp_path):
    """Chứng minh: Tài liệu không có nhãn ground truth (như arXiv) không bị gán cứng 100%."""
    pdf_dir = PROJECT_ROOT / "benchmarks" / "raw_pdfs"
    gt_file = PROJECT_ROOT / "benchmarks" / "ground_truth_dataset.json"

    if not pdf_dir.exists() or not any(pdf_dir.glob("*.pdf")):
        # On clean CI checkouts where raw_pdfs (*.pdf) are gitignored, synthesize
        # a lightweight unannotated arXiv-style PDF in tmp_path so the invariant
        # is still genuinely exercised instead of crashing or skipping.
        import pymupdf

        pdf_dir = tmp_path / "ci_raw_pdfs"
        pdf_dir.mkdir(parents=True, exist_ok=True)
        sample_pdf = pdf_dir / "arxiv_ci_unannotated_sample.pdf"
        doc = pymupdf.open()
        page = doc.new_page()
        page.insert_text(
            (72, 72),
            (
                "Sample Unannotated Paper\n\n"
                "Recent transformers improve language understanding [1].\n\n"
                "References\n"
                "[1] A. Vaswani et al., Attention Is All You Need, NeurIPS, 2017.\n"
            ),
            fontsize=11,
        )
        doc.save(str(sample_pdf))
        doc.close()

    evaluator = ExtractionBenchmark(
        pdf_dir=pdf_dir,
        ground_truth_path=gt_file,
        output_dir=tmp_path,
        quick_mode=True,
    )
    res = evaluator.run()

    # Kiểm tra cohort arXiv không có nhãn
    arxiv_rows = [r for r in res["file_results"] if r["cohort"] == "Unannotated arXiv"]
    assert len(arxiv_rows) > 0

    for r in arxiv_rows:
        # Ref-F1 và Intext-F1 cho arXiv phải là None (không thể giả định 100%)
        assert r["ref_f1"] is None
        assert r["intext_f1"] is None
        assert format_metric(r["ref_f1"]) == "N/A"

    assert res["unannotated_arxiv_status"]["status"] == "N/A"


def test_latency_breakdown_stages_separation():
    """Chứng minh: Phân tách rõ ràng độ trễ qua 4 tầng, không nhầm lẫn parser-only là end-to-end."""
    e2e_summary_path = PROJECT_ROOT / "benchmarks" / "reports" / "e2e_summary.json"
    if not e2e_summary_path.exists():
        pytest.skip("e2e_summary.json not generated yet")

    with open(e2e_summary_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lat = data["latency"]
    sb = lat["stage_breakdown_ms"]

    # Đảm bảo 4 tầng được tách riêng
    assert "stage1_parser_avg_ms" in sb
    assert "stage2_provider_avg_ms" in sb
    assert "stage3_similarity_avg_ms" in sb
    assert "stage4_decision_avg_ms" in sb

    # Tổng thời gian E2E phải lớn hơn thời gian chỉ chạy parser
    assert lat["avg_total_ms"] >= sb["stage1_parser_avg_ms"]


def test_split_aware_evaluation_filtering(tmp_path):
    """Chứng minh: Cờ --split {train, dev, test} lọc độc lập theo từng phân tập không chồng lấn."""
    train_info = load_split_info("train")
    dev_info = load_split_info("dev")
    test_info = load_split_info("test")
    valid_alias_info = load_split_info("valid")

    assert valid_alias_info["split"] == "dev"
    assert train_info["verified_samples_count"] == 210
    assert dev_info["verified_samples_count"] == 45
    assert test_info["verified_samples_count"] == 45
    assert (
        train_info["verified_samples_count"]
        + dev_info["verified_samples_count"]
        + test_info["verified_samples_count"]
        == 300
    )

    # Đảm bảo danh sách tài liệu của 3 split hoàn toàn rời nhau (disjoint)
    assert train_info["allowed_documents"].isdisjoint(dev_info["allowed_documents"])
    assert train_info["allowed_documents"].isdisjoint(test_info["allowed_documents"])
    assert dev_info["allowed_documents"].isdisjoint(test_info["allowed_documents"])

    # Chạy DecisionBenchmark trên từng split và kiểm tra tổng số fixtures khớp với 85 fixtures
    fixtures_file = PROJECT_ROOT / "benchmarks" / "data" / "decision_fixtures.json"
    res_train = DecisionBenchmark(fixtures_path=fixtures_file, output_dir=tmp_path / "train", split="train").run()
    res_dev = DecisionBenchmark(fixtures_path=fixtures_file, output_dir=tmp_path / "dev", split="dev").run()
    res_test = DecisionBenchmark(fixtures_path=fixtures_file, output_dir=tmp_path / "test", split="test").run()

    assert res_train["metadata"]["split"] == "train"
    assert res_dev["metadata"]["split"] == "dev"
    assert res_test["metadata"]["split"] == "test"
    total_split_fixtures = (
        res_train["metadata"]["total_fixtures"]
        + res_dev["metadata"]["total_fixtures"]
        + res_test["metadata"]["total_fixtures"]
    )
    assert total_split_fixtures == 85
