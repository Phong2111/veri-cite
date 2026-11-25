"""
Schemas cho báo cáo xác minh citation.

Kết hợp kết quả từ Tầng 1 (Parser & Mapper), Tầng 2 (Existence Validator),
và Tầng 3 (Neuro Similarity & NLI Checker) thành report hoàn chỉnh
với Explainable AI (XAI) và Academic Integrity Score.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.app.core.constants import ErrorType, VerificationStatus
from backend.app.schemas.citation import ReferenceEntry


class IntegrityScoreBreakdown(BaseModel):
    """Chi tiết phân rã điểm số liêm chính học thuật (Academic Integrity Score)."""

    base_score: float = Field(default=100.0, description="Điểm khởi đầu cơ sở (100.0)")
    verified_count: int = Field(default=0, description="Số lượng trích dẫn hợp lệ (xanh)")
    hallucinated_deduction: float = Field(default=0.0, description="Điểm trừ do nguồn bịa đặt (đỏ)")
    ghost_citation_deduction: float = Field(default=0.0, description="Điểm trừ do trích dẫn ma (đỏ)")
    suspicious_deduction: float = Field(default=0.0, description="Điểm trừ do sai ngữ cảnh (vàng)")
    metadata_mismatch_deduction: float = Field(default=0.0, description="Điểm trừ do lệch siêu dữ liệu (cam)")
    orphan_reference_deduction: float = Field(default=0.0, description="Điểm trừ do tài liệu mồ côi (vàng/cam)")
    unverifiable_deduction: float = Field(default=0.0, description="Điểm trừ do không kiểm chứng được (xám)")
    final_score: float = Field(default=100.0, description="Điểm số cuối cùng (0 - 100)")
    grade_tier: str = Field(default="EXCELLENT", description="Xếp hạng: EXCELLENT | GOOD | NEEDS_REVIEW | HIGH_RISK")
    summary: str = Field(default="", description="Nhận định tổng quan về điểm số")


class CitationVerificationReport(BaseModel):
    """
    Báo cáo xác minh chi tiết cho một citation.

    Tổng hợp kết quả từ Tầng 1, Tầng 2 và Tầng 3 qua Decision Engine & XAI.
    """

    ref_id: str = Field(..., description="ID của reference")
    reference: ReferenceEntry = Field(
        ..., description="Thông tin reference gốc từ Tầng 1"
    )
    final_status: VerificationStatus = Field(
        ..., description="Trạng thái cuối cùng sau tất cả các tầng"
    )
    final_error_type: Optional[ErrorType] = Field(
        default=None, description="Loại lỗi cuối cùng"
    )

    # Presentation author details
    primary_author: Optional[str] = Field(
        default=None, description="Tác giả đầu tiên từ reference trích xuất"
    )
    display_author: Optional[str] = Field(
        default="Unknown Author", description="Tên tác giả hiển thị rút gọn (kèm fallback)"
    )

    # Tầng 2 details
    existence_verified: bool = Field(
        default=False, description="Nguồn có tồn tại trong CSDL hay không"
    )
    api_source: Optional[str] = Field(
        default=None, description="API nguồn tìm thấy paper"
    )
    metadata_match_score: Optional[float] = Field(
        default=None, description="Điểm khớp metadata (0–1)"
    )

    # Tầng 3 details
    similarity_score: Optional[float] = Field(
        default=None, description="Cosine similarity score (0–1)"
    )
    similarity_threshold: Optional[float] = Field(
        default=None, description="Ngưỡng semantic similarity tối thiểu (từ cấu hình)"
    )
    similarity_high_threshold: Optional[float] = Field(
        default=None, description="Ngưỡng semantic similarity cao (từ cấu hình)"
    )
    nli_label: Optional[str] = Field(
        default=None, description="NLI label: entailment / neutral / contradiction"
    )
    nli_entailment_prob: Optional[float] = Field(
        default=None, description="Xác suất entailment từ mô hình NLI"
    )
    nli_contradiction_prob: Optional[float] = Field(
        default=None, description="Xác suất contradiction từ mô hình NLI"
    )
    context_status: Optional[str] = Field(
        default=None, description="Trạng thái kiểm tra ngữ cảnh (VERIFIED / CONTRADICTION / LOW_SIMILARITY / UNVERIFIABLE_NO_ABSTRACT / UNVERIFIABLE_NO_CLAIM)"
    )
    language_warning: Optional[str] = Field(
        default=None, description="Cảnh báo ngôn ngữ vượt ngoài phạm vi tối ưu của mô hình embedding"
    )

    # Rich XAI details
    explanation: str = Field(
        default="", description="Giải thích Human-readable tiếng Việt"
    )
    confidence: float = Field(
        default=0.0, description="Độ tin cậy tổng thể (0–1)"
    )
    rule_id: Optional[str] = Field(
        default=None, description="Mã luật quyết định đã kích hoạt"
    )
    recommendation: Optional[str] = Field(
        default=None, description="Khuyến nghị xử lý cho giảng viên / người chấm"
    )
    in_text_claims: List[str] = Field(
        default_factory=list, description="Danh sách các câu khẳng định trong bài gắn với reference này"
    )
    matched_paper_title: Optional[str] = Field(
        default=None, description="Tiêu đề thực tế của bài báo tìm được từ CSDL"
    )
    matched_paper_url: Optional[str] = Field(
        default=None, description="URL dẫn tới bài báo gốc"
    )
    matched_paper_doi: Optional[str] = Field(
        default=None, description="DOI của bài báo gốc"
    )
    matched_paper_year: Optional[int] = Field(
        default=None, description="Năm xuất bản của bài báo gốc"
    )
    matched_paper_authors: List[str] = Field(
        default_factory=list, description="Danh sách tác giả của bài báo gốc"
    )
    author_matched: Optional[bool] = Field(
        default=None, description="Kết quả so khớp tác giả từ FuzzyMatcher (True/False, None nếu chưa đối soát)"
    )
    best_matching_chunk: Optional[str] = Field(
        default=None, description="Đoạn văn trong abstract tương đồng nhất với câu trích dẫn"
    )
    is_orphan: bool = Field(
        default=False, description="True nếu reference này không bao giờ được trích dẫn trong bài"
    )
    is_ghost: bool = Field(
        default=False, description="True nếu citation xuất hiện trong bài nhưng không có trong danh mục"
    )
    attribution: Optional[str] = Field(
        default=None,
        description="Thông tin attribution dữ liệu học thuật (Crossref CC0 / Semantic Scholar AI2 / OpenAlex CC0)",
    )


class DocumentVerificationReport(BaseModel):
    """Báo cáo xác minh tổng thể cho toàn bộ tài liệu."""

    filename: Optional[str] = Field(
        default=None, description="Tên file PDF"
    )
    total_references: int = Field(
        ..., description="Tổng số references"
    )
    citations: List[CitationVerificationReport] = Field(
        default_factory=list, description="Chi tiết từng citation"
    )

    # Summary statistics
    verified_count: int = Field(
        default=0, description="Số citation xanh (VERIFIED)"
    )
    suspicious_count: int = Field(
        default=0, description="Số citation vàng (SUSPICIOUS)"
    )
    hallucinated_count: int = Field(
        default=0, description="Số citation đỏ (HALLUCINATED)"
    )
    metadata_mismatch_count: int = Field(
        default=0, description="Số citation cam (METADATA_MISMATCH)"
    )
    unverifiable_count: int = Field(
        default=0, description="Số citation xám (UNVERIFIABLE)"
    )
    unverified_count: int = Field(
        default=0, description="Số citation xám nhạt (UNVERIFIED — không xác minh được do API error/coverage)"
    )

    integrity_score: float = Field(
        default=0.0,
        description="Điểm Academic Integrity tổng thể (0–100)",
    )

    # Mở rộng cho Báo cáo toàn diện & Ghost/Orphan Citations
    ghost_citations_count: int = Field(
        default=0, description="Số trích dẫn ma trong thân bài (không có trong references)"
    )
    orphan_references_count: int = Field(
        default=0, description="Số tài liệu tham khảo mồ côi (không được trích dẫn trong bài)"
    )
    ghost_warnings: List[Dict[str, Any]] = Field(
        default_factory=list, description="Danh sách các cảnh báo Ghost / Orphan citation chi tiết"
    )
    score_breakdown: Optional[IntegrityScoreBreakdown] = Field(
        default=None, description="Bảng phân rã chi tiết điểm số"
    )
    executive_summary: str = Field(
        default="", description="Nhận định tổng quan tự động bằng ngôn ngữ tự nhiên"
    )
    verdict_status: str = Field(
        default="PASS", description="Đánh giá nhanh: PASS | CONDITIONAL_PASS | REVIEW_REQUIRED | REJECT"
    )
    data_attributions: List[str] = Field(
        default_factory=list,
        description="Nguồn dữ liệu và điều khoản ghi nhận công lao (attribution) của các provider tham gia tra cứu",
    )
