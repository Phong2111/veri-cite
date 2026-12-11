"""
Decision Engine Package — Bộ tổng hợp quyết định Neuro-Symbolic và XAI.

Kết nối:
- rules: NeuroSymbolicRuleEngine, DecisionInput, RuleDecision
- explainability: ExplanationGenerator
- score_calculator: ScoreCalculator
- DecisionEngine: Lớp tích hợp tiện ích cấp cao
"""

from typing import Any, Dict, List, Optional

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import VerificationStatus
from backend.app.modules.decision_engine.explainability import ExplanationGenerator
from backend.app.modules.decision_engine.rules import (
    DecisionInput,
    NeuroSymbolicRuleEngine,
    RuleDecision,
)
from backend.app.modules.decision_engine.score_calculator import ScoreCalculator
from backend.app.schemas.report import (
    CitationVerificationReport,
    DocumentVerificationReport,
    IntegrityScoreBreakdown,
)


class DecisionEngine:
    """
    Facade chính cho toàn bộ Decision Engine & XAI Module.
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        self.rule_engine = NeuroSymbolicRuleEngine(settings=self.settings)
        self.xai_generator = ExplanationGenerator()
        self.score_calculator = ScoreCalculator()

    def process_citation(
        self,
        input_data: DecisionInput,
        threshold_low_override: Optional[float] = None,
        threshold_high_override: Optional[float] = None,
    ) -> CitationVerificationReport:
        """
        Xử lý đánh giá toàn diện cho một citation từ DecisionInput.
        """
        decision: RuleDecision = self.rule_engine.evaluate(
            input_data,
            threshold_low_override=threshold_low_override,
            threshold_high_override=threshold_high_override,
        )
        explanation = self.xai_generator.generate_citation_explanation(decision, input_data)
        recommendation = self.xai_generator.generate_recommendation(decision)

        ref = input_data.reference
        v_res = input_data.verification_result
        s_res = input_data.similarity_result
        nli_res = input_data.nli_result

        # Trích xuất thông tin đối sánh từ Tầng 2
        matched_title = None
        matched_url = None
        matched_doi = None
        matched_year = None
        matched_authors = []
        api_source = None
        meta_score = None
        existence_verified = False

        if v_res and v_res.matched_record:
            rec = v_res.matched_record
            matched_title = rec.title
            matched_url = rec.url
            matched_doi = rec.doi
            matched_year = rec.year
            matched_authors = rec.authors
            api_source = rec.source.value if hasattr(rec.source, "value") else str(rec.source)
            existence_verified = True

        if v_res and v_res.metadata_comparison:
            meta_score = v_res.metadata_comparison.overall_score

        # Trích xuất thông tin Tầng 3
        sim_score = s_res.similarity_score if (s_res and getattr(s_res, "is_applicable", True)) else None
        sim_threshold = self.rule_engine._low_threshold_for_result(
            s_res, threshold_low_override=threshold_low_override
        )
        sim_high_threshold = self.rule_engine.effective_high_threshold(
            sim_threshold, threshold_high_override=threshold_high_override
        )
        nli_label = nli_res.label if nli_res else None
        nli_entailment_prob = nli_res.entailment_prob if nli_res else None
        nli_contradiction_prob = nli_res.contradiction_prob if nli_res else None
        context_status = getattr(s_res, "context_status", None) if s_res else None
        language_warning = getattr(s_res, "language_warning", None) if s_res else None
        best_chunk = s_res.best_matching_chunk if s_res else None

        in_text_claims = [
            c.claim_sentence for c in input_data.in_text_citations if c.claim_sentence
        ]

        attribution = None
        if v_res and v_res.matched_record and getattr(v_res.matched_record, "attribution", None):
            attribution = v_res.matched_record.attribution
        elif api_source == "crossref":
            attribution = "Crossref (Metadata CC0)"
        elif api_source == "semantic_scholar":
            attribution = "Powered by Semantic Scholar (AI2)"
        elif api_source == "openalex":
            attribution = "OpenAlex (Catalog Data CC0)"

        raw_authors = ref.authors or []
        primary_author = raw_authors[0].strip() if (raw_authors and raw_authors[0] and raw_authors[0].strip()) else None
        display_author = primary_author or "Unknown Author"
        author_matched = (
            v_res.metadata_comparison.author_match.is_match
            if (v_res and v_res.metadata_comparison and v_res.metadata_comparison.author_match is not None)
            else None
        )

        return CitationVerificationReport(
            ref_id=ref.ref_id,
            reference=ref,
            final_status=decision.verdict,
            final_error_type=decision.error_type,
            primary_author=primary_author,
            display_author=display_author,
            existence_verified=existence_verified,
            api_source=api_source,
            metadata_match_score=meta_score,
            similarity_score=sim_score,
            similarity_threshold=sim_threshold,
            similarity_high_threshold=sim_high_threshold,
            nli_label=nli_label,
            nli_entailment_prob=nli_entailment_prob,
            nli_contradiction_prob=nli_contradiction_prob,
            context_status=context_status,
            language_warning=language_warning,
            explanation=explanation,
            confidence=decision.confidence,
            rule_id=decision.rule_id,
            recommendation=recommendation,
            in_text_claims=in_text_claims,
            matched_paper_title=matched_title,
            matched_paper_url=matched_url,
            matched_paper_doi=matched_doi,
            matched_paper_year=matched_year,
            matched_paper_authors=matched_authors,
            author_matched=author_matched,
            best_matching_chunk=best_chunk,
            is_orphan=input_data.is_orphan,
            is_ghost=input_data.is_ghost,
            attribution=attribution,
        )

    def aggregate_document_report(
        self,
        citations: List[CitationVerificationReport],
        filename: Optional[str] = None,
        ghost_warnings: Optional[List[Dict[str, Any]]] = None,
        ghost_forward_count: int = 0,
        orphan_backward_count: int = 0,
    ) -> DocumentVerificationReport:
        """
        Tổng hợp toàn bộ citations thành DocumentVerificationReport hoàn chỉnh.
        """
        ghost_warnings = ghost_warnings or []
        total_references = len(citations)

        verified_count = sum(1 for c in citations if c.final_status == VerificationStatus.VERIFIED)
        suspicious_count = sum(1 for c in citations if c.final_status == VerificationStatus.SUSPICIOUS)
        context_suspicious_count = sum(
            1 for c in citations if c.final_status == VerificationStatus.SUSPICIOUS and not c.is_orphan
        )
        hallucinated_count = sum(1 for c in citations if c.final_status == VerificationStatus.HALLUCINATED)
        fabricated_count = sum(
            1 for c in citations if c.final_status == VerificationStatus.HALLUCINATED and not c.is_ghost
        )
        mismatch_count = sum(1 for c in citations if c.final_status == VerificationStatus.METADATA_MISMATCH)
        unverifiable_count = sum(1 for c in citations if c.final_status == VerificationStatus.UNVERIFIABLE)
        unverified_count = sum(1 for c in citations if c.final_status == VerificationStatus.UNVERIFIED)

        score, breakdown, verdict_status = self.score_calculator.calculate_score(
            total_references=total_references,
            verified_count=verified_count,
            suspicious_count=context_suspicious_count,
            hallucinated_count=fabricated_count,
            metadata_mismatch_count=mismatch_count,
            unverifiable_count=unverifiable_count + unverified_count,
            ghost_forward_count=ghost_forward_count,
            orphan_backward_count=orphan_backward_count,
        )

        exec_summary = self.xai_generator.generate_executive_summary(
            total=total_references,
            verified=verified_count,
            suspicious=suspicious_count,
            hallucinated=fabricated_count,
            mismatch=mismatch_count,
            unverifiable=unverifiable_count + unverified_count,
            ghost_forward=ghost_forward_count,
            orphan_backward=orphan_backward_count,
            integrity_score=score,
        )

        return DocumentVerificationReport(
            filename=filename,
            total_references=total_references,
            citations=citations,
            verified_count=verified_count,
            suspicious_count=suspicious_count,
            hallucinated_count=hallucinated_count,
            metadata_mismatch_count=mismatch_count,
            unverifiable_count=unverifiable_count,
            unverified_count=unverified_count,
            integrity_score=score,
            ghost_citations_count=ghost_forward_count,
            orphan_references_count=orphan_backward_count,
            ghost_warnings=ghost_warnings,
            score_breakdown=breakdown,
            executive_summary=exec_summary,
            verdict_status=verdict_status,
            data_attributions=list(dict.fromkeys(
                [c.attribution for c in citations if c.attribution]
            )) or [
                "Crossref REST API (Metadata CC0)",
                "Semantic Scholar Academic Graph API (Non-commercial research/educational)",
                "OpenAlex API (Catalog Data CC0)",
            ],
        )


__all__ = [
    "NeuroSymbolicRuleEngine",
    "DecisionInput",
    "RuleDecision",
    "ExplanationGenerator",
    "ScoreCalculator",
    "DecisionEngine",
]
