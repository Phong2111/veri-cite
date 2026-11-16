"""
Integration tests cho Pipeline xử lý khép kín (DocumentPipelineService).
"""

from unittest.mock import MagicMock
import pytest

from backend.app.core.constants import APISource, ErrorType, VerificationStatus
from backend.app.schemas.citation import CitationStyle, ReferenceEntry
from backend.app.modules.decision_engine import DecisionEngine
from backend.app.modules.neuro_checker.similarity import SimilarityChecker, SimilarityResult
from backend.app.modules.parser import CitationMapper, InTextParser, PDFExtractor, ReferenceListParser
from backend.app.modules.validator.base import ExternalPaperRecord
from backend.app.modules.validator.verification_service import VerificationResult, VerificationService
from backend.app.schemas.document import ExtractedDocument
from backend.app.services.pipeline_service import DocumentPipelineService


@pytest.fixture
def mock_verification_service():
    service = MagicMock(spec=VerificationService)

    def mock_verify(ref: ReferenceEntry):
        if ref.ref_id == "1":
            # Nguồn 1: Hợp lệ thật, có abstract
            return VerificationResult(
                ref_id="1",
                status=VerificationStatus.VERIFIED,
                matched_record=ExternalPaperRecord(
                    source=APISource.CROSSREF,
                    title="Attention Is All You Need",
                    authors=["Vaswani, A."],
                    year=2017,
                ),
                abstract_text="The dominant sequence transduction models are based on complex recurrent or convolutional neural networks. We propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism.",
                confidence=0.98,
            )
        elif ref.ref_id == "2":
            # Nguồn 2: Thật, nhưng nội dung abstract khác hoàn toàn ngữ cảnh trích dẫn
            return VerificationResult(
                ref_id="2",
                status=VerificationStatus.VERIFIED,
                matched_record=ExternalPaperRecord(
                    source=APISource.SEMANTIC_SCHOLAR,
                    title="Deep Residual Learning for Image Recognition",
                    authors=["He, K."],
                    year=2016,
                ),
                abstract_text="Deeper neural networks are more difficult to train. We present a residual learning framework to ease the training of networks that are substantially deeper than those previously used.",
                confidence=0.95,
            )
        elif ref.ref_id == "3":
            # Nguồn 3: Bịa đặt hoàn toàn (Hallucination Type 1)
            return VerificationResult(
                ref_id="3",
                status=VerificationStatus.HALLUCINATED,
                error_type=ErrorType.TYPE_1_FABRICATED,
                sources_checked=[APISource.CROSSREF, APISource.SEMANTIC_SCHOLAR, APISource.OPENALEX],
                confidence=0.99,
            )
        elif ref.ref_id == "4":
            # Nguồn 4: Hợp lệ nhưng là orphan (không được trích dẫn trong bài)
            return VerificationResult(
                ref_id="4",
                status=VerificationStatus.VERIFIED,
                matched_record=ExternalPaperRecord(
                    source=APISource.OPENALEX,
                    title="BERT: Pre-training of Deep Bidirectional Transformers",
                    authors=["Devlin, J."],
                    year=2019,
                ),
                abstract_text="We introduce a new language representation model called BERT.",
                confidence=0.95,
            )
        else:
            return VerificationResult(
                ref_id=ref.ref_id,
                status=VerificationStatus.UNVERIFIABLE,
            )

    service.verify_reference.side_effect = mock_verify
    return service


@pytest.fixture
def mock_similarity_checker():
    checker = MagicMock(spec=SimilarityChecker)
    checker._threshold_low = 0.45
    checker._threshold_high = 0.65
    checker.get_threshold_low_for_language.return_value = 0.45

    def mock_compute(claim: str, abstract: str):
        # Nếu claim nói về Transformer và abstract cũng nói về Transformer
        if "attention" in claim.lower() or "transformer" in claim.lower():
            return SimilarityResult(
                claim_text=claim,
                abstract_text=abstract,
                similarity_score=0.85,
                verdict=VerificationStatus.VERIFIED,
                best_matching_chunk=abstract,
            )
        else:
            # Ngược lại claim lệch so với abstract
            return SimilarityResult(
                claim_text=claim,
                abstract_text=abstract,
                similarity_score=0.20,
                verdict=VerificationStatus.SUSPICIOUS,
                error_type=ErrorType.TYPE_3_CONTEXT,
                best_matching_chunk=abstract,
            )

    checker.compute_similarity.side_effect = mock_compute
    checker.compute_similarity_chunked.side_effect = mock_compute
    return checker


class TestClosedLoopPipeline:

    def test_end_to_end_document_pipeline(
        self, mock_verification_service, mock_similarity_checker
    ):
        """
        Kiểm thử quy trình khép kín:
        - Ref [1]: Hợp lệ, semantic khớp -> VERIFIED (Xanh)
        - Ref [2]: Nguồn thật, nhưng claim trong bài nói về quantum biology -> SUSPICIOUS (Vàng)
        - Ref [3]: Nguồn bịa đặt -> HALLUCINATED (Đỏ)
        - Ref [4]: Reference mồ côi (không được trích dẫn) -> ORPHAN (Vàng)
        - Marker [99]: Trích dẫn ma trong bài (không có trong references) -> GHOST (Đỏ)
        """
        pipeline = DocumentPipelineService(
            verification_service=mock_verification_service,
            similarity_checker=mock_similarity_checker,
            decision_engine=DecisionEngine(),
        )

        body_text = (
            "The Transformer architecture relies solely on attention mechanisms [1]. "
            "Quantum biology explains deep neural network convergence speeds [2]. "
            "Recent synthetic paper claims teleportation is possible [3]. "
            "An imaginary ghost architecture provides infinite memory [99]."
        )

        references_text = (
            "[1] A. Vaswani et al., \"Attention is all you need,\" NeurIPS, 2017.\n"
            "[2] K. He et al., \"Deep Residual Learning for Image Recognition,\" CVPR, 2016.\n"
            "[3] X. Fake et al., \"Imaginary Quantum Teleportation in AI,\" Journal of Hallucination, 2025.\n"
            "[4] J. Devlin et al., \"BERT: Pre-training of Deep Bidirectional Transformers,\" NAACL, 2019.\n"
        )

        extracted_doc = ExtractedDocument(
            filename="essay_sample.pdf",
            total_pages=2,
            body_text=body_text,
            references_raw_text=references_text,
            has_references=True,
            detected_style=CitationStyle.IEEE,
        )

        # Chạy pipeline xử lý
        report = pipeline.process_extracted_document(extracted_doc)

        # 1. Kiểm tra thống kê tổng quan
        assert report.filename == "essay_sample.pdf"
        assert report.total_references == 5  # 4 references + 1 ghost citation item
        assert report.ghost_citations_count == 1
        assert report.orphan_references_count == 1

        # 2. Kiểm tra phân loại nhãn cờ Đỏ / Vàng / Xanh
        status_map = {c.ref_id: c.final_status for c in report.citations}
        assert status_map["1"] == VerificationStatus.VERIFIED        # Xanh
        assert status_map["2"] == VerificationStatus.SUSPICIOUS      # Vàng (Type 3)
        assert status_map["3"] == VerificationStatus.HALLUCINATED    # Đỏ (Type 1)
        assert status_map["4"] == VerificationStatus.SUSPICIOUS      # Vàng (Type 4 Orphan)

        # Ghost citation [99]
        ghost_item = [c for c in report.citations if c.is_ghost]
        assert len(ghost_item) == 1
        assert ghost_item[0].final_status == VerificationStatus.HALLUCINATED  # Đỏ (Type 4 Ghost)

        # 3. Kiểm tra Academic Integrity Score & Breakdown
        assert report.integrity_score == 57.0  # 100 - (15 fabricated + 20 ghost + 5 Type 3 + 3 orphan)
        assert report.score_breakdown is not None
        assert report.score_breakdown.hallucinated_deduction == 15.0
        assert report.score_breakdown.ghost_citation_deduction == 20.0
        assert report.verdict_status == "REVIEW_REQUIRED"

        # 4. Kiểm tra XAI Explanations & Executive Summary
        assert len(report.executive_summary) > 20
        assert "tiểu luận" in report.executive_summary.lower() or "tài liệu" in report.executive_summary.lower()
        for cit in report.citations:
            assert len(cit.explanation) > 10
            assert cit.recommendation is not None
            assert len(cit.recommendation) > 5

    def test_pipeline_with_empty_references(self):
        """Kiểm tra khả năng chịu lỗi khi PDF không có references."""
        pipeline = DocumentPipelineService()
        doc = ExtractedDocument(
            filename="no_refs.pdf",
            total_pages=1,
            body_text="A plain essay without any citation at all.",
            references_raw_text="",
            has_references=False,
        )

        report = pipeline.process_extracted_document(doc)
        assert report.total_references == 0
        assert report.citations == []
        assert report.integrity_score == 0.0
        assert report.verdict_status == "REJECT"

    def test_pipeline_progress_callback_all_stages(
        self,
        mock_verification_service,
        mock_similarity_checker,
    ):
        """Kiểm tra callback tiến độ được kích hoạt tuần tự qua 4 tầng: extract -> verify -> compare -> report."""
        pipeline = DocumentPipelineService(
            verification_service=mock_verification_service,
            similarity_checker=mock_similarity_checker,
            decision_engine=DecisionEngine(),
        )

        doc = ExtractedDocument(
            filename="sample_doc.pdf",
            total_pages=2,
            body_text=(
                "Attention mechanisms are effective for deep learning [1]. "
                "Residual networks are widely used in computer vision [2]."
            ),
            references_raw_text=(
                "[1] A. Vaswani et al., \"Attention is all you need,\" NeurIPS, 2017.\n"
                "[2] K. He et al., \"Deep Residual Learning for Image Recognition,\" CVPR, 2016.\n"
            ),
            has_references=True,
            detected_style=CitationStyle.IEEE,
        )

        progress_events = []

        def _cb(step: str, percent: int, msg: str = None):
            progress_events.append((step, percent, msg))

        report = pipeline.process_extracted_document(
            extracted_doc=doc,
            filename="sample_doc.pdf",
            run_neuro_checker=True,
            progress_callback=_cb,
        )

        assert report is not None
        assert len(progress_events) >= 4

        steps_emitted = [e[0] for e in progress_events]
        assert "extract" in steps_emitted
        assert "verify" in steps_emitted
        assert "compare" in steps_emitted
        assert "report" in steps_emitted

        # Tiến độ tăng dần và đạt 100%
        percentages = [e[1] for e in progress_events]
        assert percentages[0] <= 20
        assert percentages[-1] == 100
        assert all(0 <= p <= 100 for p in percentages)

    def test_pipeline_concurrent_verification_concurrency_and_speed(self):
        """Kiểm tra pipeline xử lý xác minh references song song theo MAX_CONCURRENT_API_CALLS."""
        import time
        from unittest.mock import MagicMock
        from backend.app.core.config import Settings
        from backend.app.modules.validator.verification_service import VerificationResult, VerificationService
        from backend.app.core.constants import VerificationStatus

        mock_v_service = MagicMock(spec=VerificationService)

        def _slow_verify(ref):
            time.sleep(0.04)
            return VerificationResult(ref_id=ref.ref_id, status=VerificationStatus.VERIFIED)

        mock_v_service.verify_reference.side_effect = _slow_verify

        settings = Settings(MAX_CONCURRENT_API_CALLS=4)
        pipeline = DocumentPipelineService(
            settings=settings,
            verification_service=mock_v_service,
            decision_engine=DecisionEngine(settings=settings),
        )

        refs_text = "\n".join([f"[{i}] Author {i}, \"Paper Title {i},\" Journal, 202{i}." for i in range(1, 9)])
        body_text = " ".join([f"Claim {i} [{i}]." for i in range(1, 9)])

        doc = ExtractedDocument(
            filename="concurrent_test.pdf",
            total_pages=2,
            body_text=body_text,
            references_raw_text=refs_text,
            has_references=True,
            detected_style=CitationStyle.IEEE,
        )

        start_time = time.monotonic()
        report = pipeline.process_extracted_document(doc, run_neuro_checker=False)
        duration = time.monotonic() - start_time

        assert report is not None
        assert report.total_references == 8
        assert duration < 0.28, f"Expected concurrent speedup, took {duration:.2f}s"

