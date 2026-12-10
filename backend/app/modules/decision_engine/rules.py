"""
Module Rules — Bộ luật quyết định Neuro-Symbolic (Rule Engine).

Ghép nối kết quả từ cả 3 tầng:
- Tầng 1 (Symbolic Parser & Citation Mapper): Thông tin reference, in-text citations, orphan/ghost flags.
- Tầng 2 (Link & Existence Validator): Trạng thái tồn tại, API sources, metadata match score.
- Tầng 3 (Neuro Similarity & NLI Checker): Cosine similarity score, NLI entailment/contradiction.

Đưa ra phán định cuối cùng (Final Verdict) và phân loại lỗi theo 4 nhóm Hallucination:
- Type 1: Nguồn bịa đặt 100% (HALLUCINATED - Đỏ)
- Type 2: Sai lệch siêu dữ liệu (METADATA_MISMATCH - Cam)
- Type 3: Trích dẫn sai ngữ cảnh (SUSPICIOUS - Vàng)
- Type 4: Trích dẫn ma / Mồ côi (HALLUCINATED / SUSPICIOUS)
- Hợp lệ: Nguồn thật + đúng ngữ cảnh (VERIFIED - Xanh)
- Không thể kiểm chứng: Thiếu dữ liệu tra cứu (UNVERIFIABLE - Xám)
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import ErrorType, MatchLevel, VerificationStatus
from backend.app.core.logging import get_logger
from backend.app.modules.neuro_checker.nli_checker import NLIResult
from backend.app.modules.neuro_checker.similarity import SimilarityResult
from backend.app.modules.validator.verification_service import VerificationResult
from backend.app.schemas.citation import InTextCitation, ReferenceEntry

logger = get_logger(__name__)


# ─── Data Models ─────────────────────────────────────────────────────────────


class DecisionInput(BaseModel):
    """Đầu vào tổng hợp từ 3 tầng cho Decision Engine."""

    reference: ReferenceEntry = Field(..., description="Thông tin ReferenceEntry từ Tầng 1")
    in_text_citations: List[InTextCitation] = Field(
        default_factory=list, description="Các in-text citations trỏ tới reference này"
    )
    verification_result: Optional[VerificationResult] = Field(
        default=None, description="Kết quả xác minh Tầng 2 (Existence & Metadata)"
    )
    similarity_result: Optional[SimilarityResult] = Field(
        default=None, description="Kết quả Cosine Similarity Tầng 3"
    )
    nli_result: Optional[NLIResult] = Field(
        default=None, description="Kết quả NLI Tầng 3"
    )
    is_orphan: bool = Field(
        default=False, description="True nếu reference không có trích dẫn trong thân bài"
    )
    is_ghost: bool = Field(
        default=False, description="True nếu citation xuất hiện trong bài nhưng thiếu reference"
    )


class RuleDecision(BaseModel):
    """Kết quả phán quyết từ Rule Engine."""

    verdict: VerificationStatus = Field(..., description="Trạng thái xác minh cuối cùng")
    error_type: Optional[ErrorType] = Field(default=None, description="Loại lỗi (nếu có)")
    rule_id: str = Field(..., description="Mã quy tắc đã kích hoạt quyết định")
    rule_name: str = Field(..., description="Tên định danh quy tắc")
    confidence: float = Field(default=1.0, description="Độ tin cậy của quyết định (0.0 - 1.0)")
    primary_reason: str = Field(..., description="Lý do tóm tắt của quyết định")
    matched_conditions: List[str] = Field(default_factory=list, description="Các điều kiện logic đã thoả")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata mở rộng phục vụ XAI")


# ─── Neuro-Symbolic Rule Engine ───────────────────────────────────────────────


class NeuroSymbolicRuleEngine:
    """
    Bộ luật quyết định Neuro-Symbolic kết hợp tri thức biểu tượng (Symbolic Rules)
    với suy luận nơ-ron (Neural Similarity & NLI).

    Thứ tự ưu tiên áp dụng quy tắc (Rule Priority):
    1. RULE_01_FABRICATED (Đỏ - Type 1): Nguồn không tồn tại trên bất kỳ CSDL nào.
    2. RULE_02_GHOST_FORWARD (Đỏ - Type 4): Citation trong bài không có trong References.
    3. RULE_03_UNVERIFIABLE (Xám): Không đủ siêu dữ liệu để tra cứu.
    4. RULE_04_METADATA_MISMATCH (Cam - Type 2): Nguồn có thật nhưng sai lệch siêu dữ liệu.
    5. RULE_05_CONTEXT_MISMATCH (Vàng - Type 3): Nguồn thật nhưng trích dẫn sai nội dung.
    6. RULE_06_ORPHAN_REFERENCE (Vàng - Type 4): Nguồn thật nhưng không bao giờ trích dẫn trong bài.
    7. RULE_07_VERIFIED (Xanh): Nguồn thật, thông tin chính xác, nội dung phù hợp.
    """

    # Rule IDs
    RULE_FABRICATED = "RULE_01_FABRICATED"
    RULE_GHOST_FORWARD = "RULE_02_GHOST_FORWARD"
    RULE_UNVERIFIABLE = "RULE_03_UNVERIFIABLE"
    RULE_METADATA_MISMATCH = "RULE_04_METADATA_MISMATCH"
    RULE_CONTEXT_MISMATCH = "RULE_05_CONTEXT_MISMATCH"
    RULE_ORPHAN = "RULE_06_ORPHAN"
    RULE_VERIFIED = "RULE_07_VERIFIED"

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        self.sim_low_threshold = self._settings.SIMILARITY_THRESHOLD
        self.multilingual_sim_low_threshold = getattr(
            self._settings, "MULTILINGUAL_SIMILARITY_THRESHOLD", 0.42
        )
        self.sim_high_threshold = self._settings.SIMILARITY_HIGH_THRESHOLD

    def _low_threshold_for_result(
        self,
        s_res: Optional[SimilarityResult],
        threshold_low_override: Optional[float] = None,
    ) -> float:
        if threshold_low_override is not None:
            return threshold_low_override
        lang = (getattr(s_res, "language_detected", None) or "en").lower() if s_res else "en"
        if lang != "en":
            return self.multilingual_sim_low_threshold
        return self.sim_low_threshold

    def effective_high_threshold(
        self,
        low_thr: float,
        threshold_high_override: Optional[float] = None,
    ) -> float:
        base_high = self.sim_high_threshold if threshold_high_override is None else threshold_high_override
        return max(base_high, min(0.98, round(low_thr + 0.10, 2)))

    def evaluate(
        self,
        decision_input: DecisionInput,
        threshold_low_override: Optional[float] = None,
        threshold_high_override: Optional[float] = None,
    ) -> RuleDecision:
        """
        Đánh giá và đưa ra quyết định cho một citation theo bộ luật Neuro-Symbolic.
        """
        ref = decision_input.reference
        v_res = decision_input.verification_result
        s_res = decision_input.similarity_result
        nli_res = decision_input.nli_result
        is_orphan = decision_input.is_orphan
        is_ghost = decision_input.is_ghost

        # ---------------------------------------------------------------------
        # 1. RULE_02_GHOST_FORWARD (Ưu tiên: Trích dẫn ma trong bài)
        # ---------------------------------------------------------------------
        if is_ghost:
            return RuleDecision(
                verdict=VerificationStatus.HALLUCINATED,
                error_type=ErrorType.TYPE_4_GHOST,
                rule_id=self.RULE_GHOST_FORWARD,
                rule_name="Ghost Citation (Forward)",
                confidence=0.98,
                primary_reason="Trích dẫn xuất hiện trong thân bài nhưng không có mục tương ứng trong danh mục tài liệu tham khảo.",
                matched_conditions=[
                    "is_ghost == True",
                    "in_text_marker_unmatched",
                ],
                metadata={"ref_id": ref.ref_id},
            )

        # ---------------------------------------------------------------------
        # 2. RULE_03_UNVERIFIABLE (Thiếu thông tin tra cứu)
        # ---------------------------------------------------------------------
        # Kiểm tra nếu reference entry quá nghèo nàn thông tin
        has_minimal_info = bool(
            (ref.title and len(ref.title.strip()) >= 5)
            or ref.doi
            or (ref.authors and len(ref.authors) > 0 and ref.year)
        )
        if not has_minimal_info or (v_res and v_res.status == VerificationStatus.UNVERIFIABLE):
            return RuleDecision(
                verdict=VerificationStatus.UNVERIFIABLE,
                error_type=None,
                rule_id=self.RULE_UNVERIFIABLE,
                rule_name="Insufficient Metadata for Verification",
                confidence=0.90,
                primary_reason="Thông tin tài liệu tham khảo quá sơ sài hoặc thiếu tiêu đề/DOI để tra cứu trên cơ sở dữ liệu học thuật.",
                matched_conditions=[
                    "has_minimal_info == False or v_res.status == UNVERIFIABLE"
                ],
                metadata={"ref_id": ref.ref_id, "raw_text": ref.raw_text},
            )

        # ---------------------------------------------------------------------
        # 3. RULE_01_FABRICATED (Ưu tiên: Nguồn bịa đặt hoàn toàn - Type 1)
        #    CHỈ khi verification_service trả về HALLUCINATED (deprecated path)
        #    hoặc khi có đủ bằng chứng tích cực rằng source bịa đặt.
        # ---------------------------------------------------------------------
        if v_res and v_res.status == VerificationStatus.HALLUCINATED:
            # Đây là legacy path — verification_service hiện chỉ trả
            # HALLUCINATED khi có positive evidence rất mạnh (DOI tồn tại
            # nhưng resolve ra kết quả khác hoàn toàn).
            return RuleDecision(
                verdict=VerificationStatus.HALLUCINATED,
                error_type=ErrorType.TYPE_1_FABRICATED,
                rule_id=self.RULE_FABRICATED,
                rule_name="Completely Fabricated Source (Hallucination Type 1)",
                confidence=v_res.confidence if v_res.confidence > 0 else 0.95,
                primary_reason="Nguồn tài liệu không tồn tại trên các cơ sở dữ liệu học thuật mở (CrossRef, Semantic Scholar, OpenAlex).",
                matched_conditions=[
                    "v_res.status == HALLUCINATED",
                    "positive_evidence_of_fabrication",
                ],
                metadata={
                    "ref_id": ref.ref_id,
                    "sources_checked": [s.value if hasattr(s, "value") else str(s) for s in v_res.sources_checked],
                },
            )

        # ---------------------------------------------------------------------
        # 3b. RULE_UNVERIFIED (Tra cứu thất bại / không tìm thấy)
        #     KHÔNG tự động coi là HALLUCINATED.
        # ---------------------------------------------------------------------
        if v_res and v_res.status == VerificationStatus.UNVERIFIED:
            return RuleDecision(
                verdict=VerificationStatus.UNVERIFIED,
                error_type=None,
                rule_id="RULE_03B_UNVERIFIED",
                rule_name="Verification Incomplete — Source Not Confirmed",
                confidence=max(0.5, v_res.confidence),
                primary_reason=(
                    "Không thể xác minh sự tồn tại của nguồn tài liệu qua các cơ sở dữ liệu "
                    "học thuật mở. Nguyên nhân có thể do: lỗi API, giới hạn tốc độ, nguồn "
                    "không được index (sách, dataset, government report), hoặc thông tin tra "
                    "cứu không đủ chính xác. Không có bằng chứng cho thấy nguồn bị bịa đặt."
                ),
                matched_conditions=[
                    "v_res.status == UNVERIFIED",
                    f"sources_checked={[s.value if hasattr(s, 'value') else str(s) for s in v_res.sources_checked]}",
                    f"api_errors={any(a.error_message for a in v_res.lookup_details if not a.cached)}",
                ],
                metadata={
                    "ref_id": ref.ref_id,
                    "sources_checked": [s.value if hasattr(s, "value") else str(s) for s in v_res.sources_checked],
                    "lookup_attempts": len(v_res.lookup_details),
                },
            )

        # ---------------------------------------------------------------------
        # 4. RULE_04_METADATA_MISMATCH (Nguồn có thật nhưng sai lệch siêu dữ liệu - Type 2)
        # ---------------------------------------------------------------------
        meta_score = v_res.metadata_comparison.overall_score if (v_res and v_res.metadata_comparison) else 1.0
        is_type_2 = bool(
            v_res
            and (
                v_res.status == VerificationStatus.METADATA_MISMATCH
                or v_res.error_type == ErrorType.TYPE_2_METADATA
                or (v_res.metadata_comparison and v_res.metadata_comparison.match_level in (MatchLevel.PARTIAL_MATCH, MatchLevel.WEAK_MATCH))
            )
        )

        if is_type_2:
            return RuleDecision(
                verdict=VerificationStatus.METADATA_MISMATCH,
                error_type=ErrorType.TYPE_2_METADATA,
                rule_id=self.RULE_METADATA_MISMATCH,
                rule_name="Metadata Discrepancy (Hallucination Type 2)",
                confidence=0.88,
                primary_reason="Tìm thấy bài báo tương đồng nhưng thông tin tác giả, năm hoặc tiêu đề có sự sai lệch đáng kể.",
                matched_conditions=[
                    f"metadata_match_score={meta_score:.2f}",
                    "match_level in (PARTIAL_MATCH, WEAK_MATCH)",
                ],
                metadata={
                    "ref_id": ref.ref_id,
                    "metadata_score": meta_score,
                    "matched_record": v_res.matched_record.model_dump() if (v_res and v_res.matched_record) else None,
                },
            )

        # ---------------------------------------------------------------------
        # 5. RULE_05_CONTEXT_MISMATCH (Trích dẫn sai ngữ cảnh - Type 3)
        # ---------------------------------------------------------------------
        # Áp dụng khi nguồn có thật, nhưng kiểm tra ngữ nghĩa giữa câu khẳng định (claim) và abstract bị lệch.
        # CHỈ áp dụng khi s_res có thể áp dụng (is_applicable=True, có abstract và có claim).
        # Tuyệt đối không quy kết Type 3 khi thiếu abstract hoặc thiếu claim (khi đó là thiếu bằng chứng/unverifiable).
        low_thr = self._low_threshold_for_result(s_res, threshold_low_override=threshold_low_override)
        high_thr = self.effective_high_threshold(low_thr, threshold_high_override=threshold_high_override)
        if s_res is not None and getattr(s_res, "is_applicable", True):
            sim_score = s_res.similarity_score
            has_contradiction = bool(nli_res and nli_res.label == "contradiction" and nli_res.contradiction_prob >= 0.6)
            is_low_sim = sim_score < low_thr

            if has_contradiction or is_low_sim:
                reason = (
                    f"Nội dung trích dẫn mâu thuẫn trực tiếp với tóm tắt của bài báo gốc (NLI Contradiction: {nli_res.contradiction_prob:.2f})."
                    if has_contradiction
                    else f"Độ tương đồng ngữ nghĩa (cosine similarity) giữa câu trích dẫn và abstract quá thấp ({sim_score:.2f} < {low_thr})."
                )
                return RuleDecision(
                    verdict=VerificationStatus.SUSPICIOUS,
                    error_type=ErrorType.TYPE_3_CONTEXT,
                    rule_id=self.RULE_CONTEXT_MISMATCH,
                    rule_name="Contextual Distortion / Citation Out of Context (Type 3)",
                    confidence=0.88 if has_contradiction else 0.80,
                    primary_reason=reason,
                    matched_conditions=[
                        f"similarity_score={sim_score:.3f}",
                        f"threshold_low={low_thr}",
                        f"nli_label={nli_res.label if nli_res else 'N/A'}",
                    ],
                    metadata={
                        "ref_id": ref.ref_id,
                        "similarity_score": sim_score,
                        "nli_label": nli_res.label if nli_res else None,
                        "nli_contradiction_prob": nli_res.contradiction_prob if nli_res else None,
                        "best_matching_chunk": s_res.best_matching_chunk,
                        "language_detected": getattr(s_res, "language_detected", None),
                    },
                )
            elif sim_score < high_thr:
                # Nằm trong vùng xám (low_thr <= sim < threshold_high)
                # Nếu NLI được chạy và kết luận neutral/không supported -> SUSPICIOUS
                # Nếu NLI bị bỏ qua cho tiếng Việt (nli_res is None) -> không quy kết sai ngữ cảnh, chuyển VERIFIED kèm lưu ý trung bình
                if nli_res and nli_res.label == "neutral" and not nli_res.is_supported:
                    return RuleDecision(
                        verdict=VerificationStatus.SUSPICIOUS,
                        error_type=ErrorType.TYPE_3_CONTEXT,
                        rule_id=self.RULE_CONTEXT_MISMATCH,
                        rule_name="Weak Contextual Support (Type 3)",
                        confidence=0.75,
                        primary_reason=(
                            f"Độ tương đồng ngữ nghĩa ở mức trung bình ({sim_score:.2f}) "
                            f"và mô hình NLI không tìm thấy đủ bằng chứng suy diễn từ abstract (NLI Neutral, entailment prob: {nli_res.entailment_prob:.2f})."
                        ),
                        matched_conditions=[
                            f"threshold_low <= {sim_score:.3f} < threshold_high",
                            "nli_label == neutral",
                        ],
                        metadata={
                            "ref_id": ref.ref_id,
                            "similarity_score": sim_score,
                            "nli_label": nli_res.label,
                            "nli_entailment_prob": nli_res.entailment_prob,
                            "best_matching_chunk": s_res.best_matching_chunk,
                        },
                    )

        # ---------------------------------------------------------------------
        # 6. RULE_06_ORPHAN_REFERENCE (Tài liệu tham khảo mồ côi - Type 4 Backward)
        # ---------------------------------------------------------------------
        if is_orphan:
            return RuleDecision(
                verdict=VerificationStatus.SUSPICIOUS,
                error_type=ErrorType.TYPE_4_GHOST,
                rule_id=self.RULE_ORPHAN,
                rule_name="Orphan Reference (Type 4 Backward)",
                confidence=0.90,
                primary_reason="Tài liệu có trong danh mục tham khảo nhưng hoàn toàn không được trích dẫn ở bất kỳ đâu trong thân bài.",
                matched_conditions=["is_orphan == True", "len(in_text_citations) == 0"],
                metadata={"ref_id": ref.ref_id},
            )

        # ---------------------------------------------------------------------
        # 7. RULE_07_VERIFIED (Hợp lệ hoàn toàn)
        # ---------------------------------------------------------------------
        confidence = 0.95
        is_context_checked = s_res is not None and getattr(s_res, "is_applicable", True)
        nli_skipped_vi_gray = bool(
            is_context_checked
            and nli_res is None
            and s_res is not None
            and s_res.similarity_score < high_thr
            and (getattr(s_res, "language_detected", None) or "en").lower() != "en"
        )
        if is_context_checked and s_res.similarity_score >= high_thr:
            confidence = min(0.99, 0.90 + s_res.similarity_score * 0.1)
        elif nli_skipped_vi_gray and s_res is not None:
            confidence = round(max(0.72, min(0.84, 0.50 + s_res.similarity_score * 0.50)), 2)
        elif v_res and v_res.confidence:
            confidence = v_res.confidence

        primary_reason = "Nguồn tài liệu tồn tại thật trên cơ sở dữ liệu học thuật và nội dung trích dẫn hoàn toàn phù hợp."
        if nli_skipped_vi_gray and s_res is not None:
            primary_reason = (
                f"Nguồn tài liệu tồn tại thật trên cơ sở dữ liệu học thuật; độ tương đồng ngữ nghĩa đa ngôn ngữ "
                f"đạt mức trung bình ({s_res.similarity_score:.2f}). Lưu ý: NLI tiếng Việt chưa bật nên chỉ đối sánh bằng tương đồng ngữ nghĩa."
            )
        elif s_res and not getattr(s_res, "is_applicable", True):
            if getattr(s_res, "context_status", None) == "UNVERIFIABLE_NO_ABSTRACT":
                primary_reason = (
                    "Nguồn tài liệu tồn tại thật trên cơ sở dữ liệu học thuật và siêu dữ liệu chính xác. "
                    "Lưu ý: Không thể đối soát ngữ cảnh nội dung do cơ sở dữ liệu không cung cấp bản tóm tắt (abstract)."
                )
            elif getattr(s_res, "context_status", None) == "UNVERIFIABLE_NO_CLAIM":
                primary_reason = (
                    "Nguồn tài liệu tồn tại thật trên cơ sở dữ liệu học thuật và siêu dữ liệu chính xác. "
                    "Lưu ý: Không tìm thấy câu khẳng định trong thân bài để đối soát ngữ cảnh."
                )

        metadata = {
            "ref_id": ref.ref_id,
            "api_source": v_res.matched_record.source.value if (v_res and v_res.matched_record) else None,
            "similarity_score": s_res.similarity_score if (s_res and is_context_checked) else None,
            "context_status": getattr(s_res, "context_status", None) if s_res else None,
        }
        if nli_skipped_vi_gray:
            metadata["nli_skipped_reason"] = "multilingual_sbert_only"

        return RuleDecision(
            verdict=VerificationStatus.VERIFIED,
            error_type=None,
            rule_id=self.RULE_VERIFIED,
            rule_name="Verified Authentic Citation",
            confidence=confidence,
            primary_reason=primary_reason,
            matched_conditions=[
                "source_exists == True",
                "metadata_match == High",
                "similarity_score_pass" if is_context_checked else "context_check_skipped_or_insufficient_data",
            ],
            metadata=metadata,
        )
