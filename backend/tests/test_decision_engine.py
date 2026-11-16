"""
Unit tests cho Decision Engine (Rules, Explainability, Score Calculator).
"""

import pytest
from unittest.mock import MagicMock

from backend.app.core.constants import APISource, ErrorType, MatchLevel, VerificationStatus
from backend.app.modules.decision_engine import (
    DecisionEngine,
    DecisionInput,
    ExplanationGenerator,
    NeuroSymbolicRuleEngine,
    RuleDecision,
    ScoreCalculator,
)
from backend.app.modules.neuro_checker.nli_checker import NLIResult
from backend.app.modules.neuro_checker.similarity import SimilarityResult
from backend.app.modules.validator.base import ExternalPaperRecord
from backend.app.modules.validator.fuzzy_matcher import MetadataComparisonResult
from backend.app.modules.validator.verification_service import VerificationResult
from backend.app.schemas.citation import CitationStyle, InTextCitation, ReferenceEntry


# ─── Fixtures ─────────────────────────────────────────────────────────────────


@pytest.fixture
def sample_reference():
    return ReferenceEntry(
        ref_id="1",
        raw_text='[1] A. Vaswani et al., "Attention is all you need," NeurIPS, 2017.',
        style=CitationStyle.IEEE,
        authors=["Vaswani, A.", "Shazeer, N."],
        year=2017,
        title="Attention is all you need",
        doi="10.5555/3295222.3295349",
    )


@pytest.fixture
def sample_intext_citation():
    return InTextCitation(
        citation_id="cit_1",
        marker="[1]",
        claim_sentence="The Transformer model is entirely based on multi-head attention mechanisms [1].",
        page_number=1,
        matched_ref_id="1",
        confidence=1.0,
    )


# ─── 1. Test Neuro-Symbolic Rules ──────────────────────────────────────────────


class TestNeuroSymbolicRules:

    def test_rule_fabricated_type1(self, sample_reference, sample_intext_citation):
        """Rule 1: Nguồn không tồn tại trên bất kỳ CSDL nào -> HALLUCINATED, TYPE_1."""
        engine = NeuroSymbolicRuleEngine()
        v_res = VerificationResult(
            ref_id="1",
            status=VerificationStatus.HALLUCINATED,
            error_type=ErrorType.TYPE_1_FABRICATED,
            sources_checked=[APISource.CROSSREF, APISource.SEMANTIC_SCHOLAR, APISource.OPENALEX],
            confidence=0.96,
        )

        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                verification_result=v_res,
            )
        )

        assert decision.verdict == VerificationStatus.HALLUCINATED
        assert decision.error_type == ErrorType.TYPE_1_FABRICATED
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_FABRICATED

    def test_rule_ghost_forward_type4(self, sample_reference, sample_intext_citation):
        """Rule 2: Citation xuất hiện trong bài nhưng thiếu reference -> HALLUCINATED, TYPE_4."""
        engine = NeuroSymbolicRuleEngine()
        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                is_ghost=True,
            )
        )

        assert decision.verdict == VerificationStatus.HALLUCINATED
        assert decision.error_type == ErrorType.TYPE_4_GHOST
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_GHOST_FORWARD

    def test_rule_unverifiable(self):
        """Rule 3: Reference quá sơ sài hoặc không có tiêu đề/DOI -> UNVERIFIABLE."""
        engine = NeuroSymbolicRuleEngine()
        bad_ref = ReferenceEntry(
            ref_id="bad",
            raw_text="Random text without citation information",
            style=CitationStyle.UNKNOWN,
        )

        decision = engine.evaluate(DecisionInput(reference=bad_ref))
        assert decision.verdict == VerificationStatus.UNVERIFIABLE
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_UNVERIFIABLE

    def test_rule_metadata_mismatch_type2(self, sample_reference, sample_intext_citation):
        """Rule 4: Nguồn có thật nhưng sai lệch tiêu đề/tác giả -> METADATA_MISMATCH, TYPE_2."""
        engine = NeuroSymbolicRuleEngine()
        from backend.app.modules.validator.fuzzy_matcher import MatchResult
        meta_comp = MetadataComparisonResult(
            match_level=MatchLevel.PARTIAL_MATCH,
            title_match=MatchResult(field_name="title", score=0.65, is_match=False),
            author_match=MatchResult(field_name="authors", score=0.50, is_match=False),
            year_match=MatchResult(field_name="year", score=0.0, is_match=False),
            overall_score=0.60,
        )
        matched_paper = ExternalPaperRecord(
            source=APISource.CROSSREF,
            title="Attention mechanisms in deep learning",
            authors=["Smith, J."],
            year=2020,
        )
        v_res = VerificationResult(
            ref_id="1",
            status=VerificationStatus.METADATA_MISMATCH,
            error_type=ErrorType.TYPE_2_METADATA,
            matched_record=matched_paper,
            metadata_comparison=meta_comp,
        )

        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                verification_result=v_res,
            )
        )

        assert decision.verdict == VerificationStatus.METADATA_MISMATCH
        assert decision.error_type == ErrorType.TYPE_2_METADATA
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_METADATA_MISMATCH

    def test_rule_context_mismatch_type3_low_similarity(self, sample_reference, sample_intext_citation):
        """Rule 5: Nguồn thật nhưng Cosine Similarity thấp -> SUSPICIOUS, TYPE_3."""
        engine = NeuroSymbolicRuleEngine()
        v_res = VerificationResult(
            ref_id="1",
            status=VerificationStatus.VERIFIED,
            abstract_text="We introduce Transformer architecture...",
        )
        s_res = SimilarityResult(
            claim_text=sample_intext_citation.claim_sentence,
            abstract_text="Biology and DNA sequencing...",
            similarity_score=0.15,
            verdict=VerificationStatus.SUSPICIOUS,
            error_type=ErrorType.TYPE_3_CONTEXT,
        )

        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                verification_result=v_res,
                similarity_result=s_res,
            )
        )

        assert decision.verdict == VerificationStatus.SUSPICIOUS
        assert decision.error_type == ErrorType.TYPE_3_CONTEXT
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_CONTEXT_MISMATCH

    def test_rule_context_mismatch_type3_nli_contradiction(self, sample_reference, sample_intext_citation):
        """Rule 5: Nguồn thật nhưng NLI mâu thuẫn -> SUSPICIOUS, TYPE_3."""
        engine = NeuroSymbolicRuleEngine()
        v_res = VerificationResult(ref_id="1", status=VerificationStatus.VERIFIED)
        s_res = SimilarityResult(
            claim_text="Transformers do not use attention at all.",
            abstract_text="We propose Transformer, based solely on attention.",
            similarity_score=0.55,
            verdict=VerificationStatus.SUSPICIOUS,
        )
        nli_res = NLIResult(
            label="contradiction",
            entailment_prob=0.05,
            contradiction_prob=0.88,
            neutral_prob=0.07,
            is_supported=False,
        )

        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                verification_result=v_res,
                similarity_result=s_res,
                nli_result=nli_res,
            )
        )

        assert decision.verdict == VerificationStatus.SUSPICIOUS
        assert decision.error_type == ErrorType.TYPE_3_CONTEXT
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_CONTEXT_MISMATCH

    def test_rule_orphan_reference_type4(self, sample_reference):
        """Rule 6: Reference có tên trong danh mục nhưng không được trích dẫn -> SUSPICIOUS, TYPE_4."""
        engine = NeuroSymbolicRuleEngine()
        v_res = VerificationResult(ref_id="1", status=VerificationStatus.VERIFIED)

        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[],
                verification_result=v_res,
                is_orphan=True,
            )
        )

        assert decision.verdict == VerificationStatus.SUSPICIOUS
        assert decision.error_type == ErrorType.TYPE_4_GHOST
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_ORPHAN

    def test_rule_verified_citation(self, sample_reference, sample_intext_citation):
        """Rule 7: Nguồn thật + Similarity cao -> VERIFIED."""
        engine = NeuroSymbolicRuleEngine()
        matched_paper = ExternalPaperRecord(
            source=APISource.SEMANTIC_SCHOLAR,
            title="Attention is all you need",
            authors=["Vaswani, A."],
            year=2017,
        )
        v_res = VerificationResult(
            ref_id="1",
            status=VerificationStatus.VERIFIED,
            matched_record=matched_paper,
            confidence=0.98,
        )
        s_res = SimilarityResult(
            claim_text=sample_intext_citation.claim_sentence,
            abstract_text="We propose the Transformer architecture...",
            similarity_score=0.82,
            verdict=VerificationStatus.VERIFIED,
        )

        decision = engine.evaluate(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                verification_result=v_res,
                similarity_result=s_res,
            )
        )

        assert decision.verdict == VerificationStatus.VERIFIED
        assert decision.error_type is None
        assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_VERIFIED


# ─── 2. Test Explainability (XAI) ──────────────────────────────────────────────


class TestExplainability:

    def test_explanation_vietnamese_content(self, sample_reference, sample_intext_citation):
        """Kiểm tra lời giải thích XAI bằng tiếng Việt có cấu trúc đầy đủ."""
        gen = ExplanationGenerator()
        decision = RuleDecision(
            verdict=VerificationStatus.HALLUCINATED,
            error_type=ErrorType.TYPE_1_FABRICATED,
            rule_id=NeuroSymbolicRuleEngine.RULE_FABRICATED,
            rule_name="Completely Fabricated Source",
            primary_reason="Nguồn không tồn tại trên bất kỳ CSDL học thuật nào.",
        )
        input_data = DecisionInput(
            reference=sample_reference,
            in_text_citations=[sample_intext_citation],
        )

        explanation = gen.generate_citation_explanation(decision, input_data)
        assert "không tồn tại" in explanation.lower()
        assert "ảo giác" in explanation.lower() or "hallucination" in explanation.lower()

    def test_recommendation_generation(self):
        """Kiểm tra khuyến nghị hành động tương ứng với cờ nhãn."""
        gen = ExplanationGenerator()

        red_dec = RuleDecision(
            verdict=VerificationStatus.HALLUCINATED,
            error_type=ErrorType.TYPE_1_FABRICATED,
            rule_id="RULE_01_FABRICATED",
            rule_name="Fabricated",
            primary_reason="",
        )
        rec_red = gen.generate_recommendation(red_dec)
        assert "sinh viên" in rec_red.lower()

        green_dec = RuleDecision(
            verdict=VerificationStatus.VERIFIED,
            rule_id="RULE_07_VERIFIED",
            rule_name="Verified",
            primary_reason="",
        )
        rec_green = gen.generate_recommendation(green_dec)
        assert "tiêu chuẩn" in rec_green.lower() or "hợp lệ" in rec_green.lower()

    def test_executive_summary_generation(self):
        """Kiểm tra sinh bản tóm tắt điều hành văn bản."""
        gen = ExplanationGenerator()
        summary = gen.generate_executive_summary(
            total=10,
            verified=8,
            suspicious=1,
            hallucinated=1,
            mismatch=0,
            unverifiable=0,
            ghost_forward=1,
            orphan_backward=0,
            integrity_score=72.0,
        )

        assert "10" in summary
        assert "8 nguồn hợp lệ" in summary
        assert "1 nguồn bịa đặt" in summary
        assert "trích dẫn ma" in summary


# ─── 3. Test Score Calculator ─────────────────────────────────────────────────


class TestScoreCalculator:

    def test_score_perfect_100(self):
        """Tất cả đều VERIFIED -> 100 điểm, tier EXCELLENT, status PASS."""
        calc = ScoreCalculator()
        score, breakdown, status = calc.calculate_score(
            total_references=5,
            verified_count=5,
            suspicious_count=0,
            hallucinated_count=0,
            metadata_mismatch_count=0,
        )

        assert score == 100.0
        assert breakdown.grade_tier == "EXCELLENT"
        assert status == "PASS"
        assert breakdown.hallucinated_deduction == 0.0

    def test_score_with_hallucinated_and_ghost(self):
        """Nhiều nguồn giả -> Bị trừ điểm nặng và chuyển sang HIGH_RISK, REJECT."""
        calc = ScoreCalculator()
        score, breakdown, status = calc.calculate_score(
            total_references=4,
            verified_count=1,
            suspicious_count=1,
            hallucinated_count=2,
            metadata_mismatch_count=0,
            ghost_forward_count=1,
        )

        # Với trọng số hiện tại, deduction = 55 (hoặc 80 với bản cũ) -> score <= 50
        assert score <= 50.0
        assert breakdown.grade_tier == "HIGH_RISK"
        assert status == "REJECT"

    def test_score_boundary_zero_and_hundred(self):
        """Điểm số không được nhỏ hơn 0 hoặc vượt quá 100."""
        calc = ScoreCalculator()
        # Trừ rất nhiều lỗi
        score, breakdown, _ = calc.calculate_score(
            total_references=10,
            verified_count=0,
            suspicious_count=10,
            hallucinated_count=10,
            metadata_mismatch_count=10,
            ghost_forward_count=10,
        )
        assert score >= 0.0

        # Hoàn hảo
        score_100, _, _ = calc.calculate_score(
            total_references=10,
            verified_count=10,
            suspicious_count=0,
            hallucinated_count=0,
            metadata_mismatch_count=0,
        )
        assert score_100 <= 100.0


# ─── 4. Test Decision Engine Integration ──────────────────────────────────────


class TestDecisionEngine:

    def test_process_citation_and_aggregate_report(self, sample_reference, sample_intext_citation):
        """Test quy trình xử lý citation và tổng hợp báo cáo bằng DecisionEngine."""
        de = DecisionEngine()
        input_data = DecisionInput(
            reference=sample_reference,
            in_text_citations=[sample_intext_citation],
            verification_result=VerificationResult(
                ref_id="1",
                status=VerificationStatus.VERIFIED,
                matched_record=ExternalPaperRecord(
                    source=APISource.CROSSREF,
                    title=sample_reference.title,
                    authors=sample_reference.authors,
                    year=sample_reference.year,
                ),
            ),
        )

        cit_report = de.process_citation(input_data)
        assert cit_report.final_status == VerificationStatus.VERIFIED
        assert cit_report.rule_id == NeuroSymbolicRuleEngine.RULE_VERIFIED
        assert cit_report.existence_verified is True
        assert cit_report.matched_paper_title == sample_reference.title

        # Tổng hợp document report
        doc_report = de.aggregate_document_report(
            citations=[cit_report],
            filename="sample_test.pdf",
        )

        assert doc_report.total_references == 1
        assert doc_report.verified_count == 1
        assert doc_report.integrity_score == 100.0
        assert doc_report.verdict_status == "PASS"

    def test_aggregate_document_report_does_not_double_penalize_ghost_citations(
        self, sample_reference, sample_intext_citation
    ):
        """Ghost citation must deduct only PENALTY_GHOST_FORWARD (20.0), not + PENALTY_HALLUCINATED (15.0)."""
        de = DecisionEngine()
        verified_cit = de.process_citation(
            DecisionInput(
                reference=sample_reference,
                in_text_citations=[sample_intext_citation],
                verification_result=VerificationResult(
                    ref_id="1",
                    status=VerificationStatus.VERIFIED,
                    matched_record=ExternalPaperRecord(
                        source=APISource.CROSSREF,
                        title=sample_reference.title,
                        authors=sample_reference.authors,
                        year=sample_reference.year,
                    ),
                ),
            )
        )
        ghost_ref = ReferenceEntry(
            ref_id="ghost-99",
            raw_text="Trích dẫn ma trong bài: [99]",
            style=CitationStyle.IEEE,
            title="Ghost Citation: [99]",
        )
        ghost_cit = de.process_citation(
            DecisionInput(
                reference=ghost_ref,
                in_text_citations=[
                    InTextCitation(
                        citation_id="cit_99",
                        marker="[99]",
                        claim_sentence="Ghost claim [99].",
                        page_number=1,
                    )
                ],
                is_ghost=True,
            )
        )
        doc_report = de.aggregate_document_report(
            citations=[verified_cit, ghost_cit],
            filename="ghost_only_penalty.pdf",
            ghost_forward_count=1,
            orphan_backward_count=0,
        )
        assert doc_report.score_breakdown is not None
        assert doc_report.score_breakdown.hallucinated_deduction == 0.0
        assert doc_report.score_breakdown.ghost_citation_deduction == 20.0
        assert doc_report.integrity_score == 80.0
