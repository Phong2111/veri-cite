"""
Module Score Calculator — Tính toán Academic Integrity Score.

Tính toán điểm số tổng hợp về độ trung thực học thuật (thang điểm 0 - 100)
dựa trên tỷ lệ và mức độ nghiêm trọng của các loại lỗi trích dẫn phát hiện được:
- Type 1 (Fabricated Source): Phạt rất nặng (-25 điểm / lỗi).
- Type 4 (Forward Ghost Citation): Phạt nặng (-20 điểm / lỗi).
- Type 3 (Context Mismatch): Phạt trung bình (-10 điểm / lỗi).
- Type 2 (Metadata Discrepancy): Phạt nhẹ (-5 điểm / lỗi).
- Type 4 (Backward Orphan Reference): Phạt nhẹ (-3 điểm / lỗi).
- Unverifiable: Phạt nhẹ (-2 điểm / lỗi).

Cung cấp bảng phân rã chi tiết (Breakdown) và xếp hạng (Grade Tier).
"""

from typing import Optional, Tuple
from pydantic import BaseModel

from backend.app.core.logging import get_logger
from backend.app.schemas.report import IntegrityScoreBreakdown

logger = get_logger(__name__)


class ScoreCalculator:
    """
    Tính toán Academic Integrity Score và phân tích các chỉ số rủi ro.
    """

    # Trọng số trừ điểm cho từng loại vi phạm
    PENALTY_HALLUCINATED: float = 25.0
    PENALTY_GHOST_FORWARD: float = 20.0
    PENALTY_CONTEXT_SUSPICIOUS: float = 10.0
    PENALTY_METADATA_MISMATCH: float = 5.0
    PENALTY_ORPHAN_BACKWARD: float = 3.0
    PENALTY_UNVERIFIABLE: float = 2.0

    # Giới hạn tối đa trừ điểm cho từng hạng mục để tránh điểm âm cục bộ
    MAX_CAP_HALLUCINATED: float = 70.0
    MAX_CAP_GHOST_FORWARD: float = 50.0
    MAX_CAP_CONTEXT_SUSPICIOUS: float = 35.0
    MAX_CAP_METADATA_MISMATCH: float = 25.0
    MAX_CAP_ORPHAN: float = 15.0
    MAX_CAP_UNVERIFIABLE: float = 10.0

    def calculate_score(
        self,
        total_references: int,
        verified_count: int,
        suspicious_count: int,
        hallucinated_count: int,
        metadata_mismatch_count: int,
        unverifiable_count: int = 0,
        ghost_forward_count: int = 0,
        orphan_backward_count: int = 0,
    ) -> Tuple[float, IntegrityScoreBreakdown, str]:
        """
        Tính điểm số liêm chính học thuật (0 - 100).

        Returns:
            Tuple[final_score, breakdown, verdict_status]
        """
        base_score = 100.0

        # Nếu không có tài liệu tham khảo nào nhưng có ghost citations
        if total_references == 0 and ghost_forward_count == 0:
            breakdown = IntegrityScoreBreakdown(
                base_score=base_score,
                verified_count=0,
                final_score=0.0,
                grade_tier="HIGH_RISK",
                summary="Bài viết không chứa bất kỳ tài liệu tham khảo nào.",
            )
            return 0.0, breakdown, "REJECT"

        # Tính toán các khoản trừ
        ded_hallucinated = min(
            self.MAX_CAP_HALLUCINATED,
            hallucinated_count * self.PENALTY_HALLUCINATED,
        )
        ded_ghost = min(
            self.MAX_CAP_GHOST_FORWARD,
            ghost_forward_count * self.PENALTY_GHOST_FORWARD,
        )
        ded_suspicious = min(
            self.MAX_CAP_CONTEXT_SUSPICIOUS,
            suspicious_count * self.PENALTY_CONTEXT_SUSPICIOUS,
        )
        ded_mismatch = min(
            self.MAX_CAP_METADATA_MISMATCH,
            metadata_mismatch_count * self.PENALTY_METADATA_MISMATCH,
        )
        ded_orphan = min(
            self.MAX_CAP_ORPHAN,
            orphan_backward_count * self.PENALTY_ORPHAN_BACKWARD,
        )
        ded_unverifiable = min(
            self.MAX_CAP_UNVERIFIABLE,
            unverifiable_count * self.PENALTY_UNVERIFIABLE,
        )

        total_deduction = (
            ded_hallucinated
            + ded_ghost
            + ded_suspicious
            + ded_mismatch
            + ded_orphan
            + ded_unverifiable
        )

        final_score = max(0.0, min(100.0, base_score - total_deduction))
        final_score = round(final_score, 1)

        # Xếp hạng Grade Tier
        if final_score >= 90.0:
            grade_tier = "EXCELLENT"
            summary_msg = "Mức độ liêm chính học thuật xuất sắc. Các nguồn trích dẫn đáng tin cậy."
        elif final_score >= 75.0:
            grade_tier = "GOOD"
            summary_msg = "Mức độ liêm chính học thuật tốt, có một số sai sót nhỏ không mang tính cố ý."
        elif final_score >= 50.0:
            grade_tier = "NEEDS_REVIEW"
            summary_msg = "Cần rà soát lại: Phát hiện dấu hiệu sai ngữ cảnh hoặc nguồn trích dẫn không khớp."
        else:
            grade_tier = "HIGH_RISK"
            summary_msg = "Nguy cơ cao vi phạm liêm chính học thuật: Tồn tại nguồn bịa đặt hoặc trích dẫn ma."

        # Đánh giá nhanh verdict_status (PASS / CONDITIONAL_PASS / REVIEW_REQUIRED / REJECT)
        if final_score >= 85.0 and hallucinated_count == 0 and ghost_forward_count == 0:
            verdict_status = "PASS"
        elif final_score >= 70.0 and hallucinated_count == 0 and ghost_forward_count == 0:
            verdict_status = "CONDITIONAL_PASS"
        elif final_score >= 50.0:
            verdict_status = "REVIEW_REQUIRED"
        else:
            verdict_status = "REJECT"

        breakdown = IntegrityScoreBreakdown(
            base_score=base_score,
            verified_count=verified_count,
            hallucinated_deduction=round(ded_hallucinated, 1),
            ghost_citation_deduction=round(ded_ghost, 1),
            suspicious_deduction=round(ded_suspicious, 1),
            metadata_mismatch_deduction=round(ded_mismatch, 1),
            orphan_reference_deduction=round(ded_orphan, 1),
            unverifiable_deduction=round(ded_unverifiable, 1),
            final_score=final_score,
            grade_tier=grade_tier,
            summary=summary_msg,
        )

        logger.info(
            "Integrity Score computed: %.1f | Tier: %s | Verdict: %s",
            final_score,
            grade_tier,
            verdict_status,
        )

        return final_score, breakdown, verdict_status
