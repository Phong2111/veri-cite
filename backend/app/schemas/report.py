"""
Schemas cho báo cáo xác minh citation.

Kết hợp kết quả từ Tầng 2 (Existence) và Tầng 3 (Similarity)
thành report cuối cùng cho mỗi citation.
"""

from typing import List, Optional

from pydantic import BaseModel, Field

from backend.app.core.constants import ErrorType, VerificationStatus
from backend.app.schemas.citation import ReferenceEntry


class CitationVerificationReport(BaseModel):
    """
    Báo cáo xác minh cho một citation.

    Tổng hợp kết quả từ cả Tầng 2 (Existence Validator)
    và Tầng 3 (Neuro Similarity Checker).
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
    nli_label: Optional[str] = Field(
        default=None, description="NLI label: entailment / neutral / contradiction"
    )

    # Explanation
    explanation: str = Field(
        default="", description="Giải thích Human-readable"
    )
    confidence: float = Field(
        default=0.0, description="Độ tin cậy tổng thể (0–1)"
    )


class DocumentVerificationReport(BaseModel):
    """Báo cáo xác minh cho toàn bộ tài liệu."""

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

    integrity_score: float = Field(
        default=0.0,
        description="Điểm Academic Integrity tổng thể (0–100)",
    )
