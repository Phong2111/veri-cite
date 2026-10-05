"""
Schema chuẩn hóa cho Ground Truth Benchmark Dataset của VeriCite.

Mỗi mẫu citation trong benchmark bắt buộc phải có đầy đủ siêu dữ liệu nguồn gốc (provenance),
phân loại thực nghiệm (real vs synthetic), phân định rạch ròi giữa ghost citation (in-text không có reference)
và orphan reference (reference không được trích dẫn trong thân bài), cùng bằng chứng đối soát công khai.
"""

from enum import Enum
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator


class PrimaryLabel(str, Enum):
    """Nhãn quyết định cấp 1 của VeriCite."""
    VERIFIED = "VERIFIED"
    SUSPICIOUS = "SUSPICIOUS"
    HALLUCINATED = "HALLUCINATED"
    METADATA_MISMATCH = "METADATA_MISMATCH"
    UNVERIFIABLE = "UNVERIFIABLE"


class CitationSubtype(str, Enum):
    """
    Subtype chi tiết nhằm phân biệt rạch ròi các hiện tượng học thuật.
    Đặc biệt tách biệt hoàn toàn giữa:
    - ghost_in_text: Có marker trích dẫn trong bài nhưng thiếu reference entry trong danh mục.
    - orphan_reference: Có reference entry trong danh mục nhưng không bao giờ được dẫn trong bài.
    """
    VALID_CITATION = "valid_citation"
    FABRICATED_SOURCE = "fabricated_source"          # Type 1: Hoàn toàn không tồn tại
    METADATA_MISMATCH = "metadata_mismatch"          # Type 2: Bài báo có thật nhưng sai tác giả/năm/tiêu đề
    CONTEXT_MISMATCH = "context_mismatch"            # Type 3: Bài báo có thật nhưng claim sai/không khớp abstract
    GHOST_IN_TEXT = "ghost_in_text"                  # In-text citation ma (không có reference tương ứng)
    ORPHAN_REFERENCE = "orphan_reference"            # Reference mồ côi (không được trích dẫn trong thân bài)
    UNVERIFIABLE_SOURCE = "unverifiable_source"      # Không thể kiểm chứng do thiếu dữ liệu CSDL / paywall


class SampleType(str, Enum):
    """Phân định bản chất dữ liệu để ngăn chặn việc ngụy tạo dữ liệu giả thành thật."""
    REAL = "real"                # Trích dẫn thực tế từ bài báo khoa học xuất bản thật
    SYNTHETIC = "synthetic"      # Trích dẫn được tạo lập có kiểm soát (adversarial / benchmark cohort)


class ReviewStatus(str, Enum):
    """Trạng thái kiểm duyệt khoa học của mẫu trích dẫn."""
    VERIFIED = "verified"                    # Đã được kiểm tra và xác thực căn cứ
    NEEDS_ADJUDICATION = "needs_adjudication"# Có sự khác biệt giữa các annotator, cần trọng tài khoa học
    QUEUED_FOR_REVIEW = "queued_for_review"  # Đang trong hàng đợi kiểm duyệt, chưa được gán nhãn ép buộc


class BenchmarkCitationSample(BaseModel):
    """
    Đặc tả một mẫu trích dẫn ground truth đầy đủ provenance trong VeriCite Benchmark.
    """
    document_id: str = Field(
        ..., description="Định danh tài liệu (tên file PDF hoặc mã bài báo, ví dụ synthetic_essay_01.pdf hoặc arxiv_2302.01107)"
    )
    citation_id: str = Field(
        ..., description="Định danh duy nhất của citation trong benchmark (ví dụ CIT_01_01 hoặc REAL_2302_01)"
    )
    raw_reference: Optional[str] = Field(
        default=None,
        description="Chuỗi trích dẫn gốc trong danh mục tài liệu tham khảo (None nếu là ghost_in_text)"
    )
    doi: Optional[str] = Field(
        default=None,
        description="Mã DOI chuẩn của bài báo nếu có (không chứa https://doi.org/)"
    )
    doi_absence_reason: Optional[str] = Field(
        default=None,
        description="Lý do không có DOI (bắt buộc nếu doi là None; ví dụ: fabricated_source, ghost_in_text, book_no_doi, pre_doi_era)"
    )
    in_text_claim: Optional[str] = Field(
        default=None,
        description="Câu khẳng định trong thân bài gắn với trích dẫn này (None nếu là orphan_reference)"
    )
    marker: Optional[str] = Field(
        default=None,
        description="Marker trích dẫn trong văn bản (ví dụ [1], [15], (Vaswani et al., 2017))"
    )
    label: PrimaryLabel = Field(
        ..., description="Nhãn chính theo phân loại chuẩn của VeriCite"
    )
    subtype: CitationSubtype = Field(
        ..., description="Phân loại chi tiết của mẫu (đặc biệt tách ghost_in_text và orphan_reference)"
    )
    evidence_source_url: str = Field(
        ..., description="URL hoặc định danh nguồn chứng cứ công khai để kiểm tra lại (Crossref, S2, OpenAlex, arXiv...)"
    )
    evidence_source_id: Optional[str] = Field(
        default=None,
        description="ID trên hệ thống chứng cứ (S2 paperId, OpenAlex W-ID, DOI)"
    )
    verification_date: str = Field(
        ..., description="Ngày xác minh thông tin theo chuẩn YYYY-MM-DD"
    )
    rationale: str = Field(
        ..., description="Giải thích lý do khoa học xác đáng vì sao gán nhãn này"
    )
    annotator: str = Field(
        ..., description="Người thực hiện gán nhãn (ví dụ lead_author, annotator_phong)"
    )
    adjudicator: Optional[str] = Field(
        default=None,
        description="Người thẩm định / phản biện nhãn độc lập (nếu có)"
    )
    license: str = Field(
        default="CC0-1.0-Evaluation",
        description="Điều kiện sử dụng / bản quyền dữ liệu"
    )
    sample_type: SampleType = Field(
        ..., description="Bản chất mẫu: real (thực tế) hoặc synthetic (tạo dựng có kiểm soát)"
    )
    review_status: ReviewStatus = Field(
        default=ReviewStatus.VERIFIED,
        description="Trạng thái kiểm duyệt của mẫu"
    )

    @model_validator(mode="after")
    def validate_provenance_rules(self) -> "BenchmarkCitationSample":
        # 1. Quy tắc DOI: Nếu không có DOI thì bắt buộc phải có doi_absence_reason cụ thể
        if not self.doi and not self.doi_absence_reason:
            raise ValueError(
                f"Mẫu {self.citation_id} không có DOI nhưng thiếu trường 'doi_absence_reason'."
            )

        # 2. Quy tắc Ghost Citation: In-text marker không có reference trong danh mục
        if self.subtype == CitationSubtype.GHOST_IN_TEXT:
            if self.raw_reference:
                raise ValueError(
                    f"Mẫu {self.citation_id} là 'ghost_in_text' thì 'raw_reference' phải là None hoặc rỗng."
                )
            if not self.in_text_claim and not self.marker:
                raise ValueError(
                    f"Mẫu ghost {self.citation_id} phải có ít nhất in_text_claim hoặc marker trong thân bài."
                )

        # 3. Quy tắc Orphan Reference: Có reference trong danh mục nhưng không được trích dẫn trong thân bài
        if self.subtype == CitationSubtype.ORPHAN_REFERENCE:
            if self.in_text_claim:
                raise ValueError(
                    f"Mẫu {self.citation_id} là 'orphan_reference' thì không được gắn với in_text_claim trong bài."
                )
            if not self.raw_reference:
                raise ValueError(
                    f"Mẫu orphan {self.citation_id} bắt buộc phải có 'raw_reference' trong danh mục."
                )

        # 4. Quy tắc Fabricated Source: Nguồn hoàn toàn bịa đặt thì không thể có DOI hợp lệ thực tế
        if self.subtype == CitationSubtype.FABRICATED_SOURCE:
            if self.doi:
                raise ValueError(
                    f"Mẫu {self.citation_id} là nguồn bịa đặt (fabricated_source) thì không thể có DOI thật: {self.doi}"
                )

        # 5. Quy tắc Rationale tối thiểu
        if len(self.rationale.strip()) < 10:
            raise ValueError(
                f"Mẫu {self.citation_id} có rationale quá ngắn ({len(self.rationale.strip())} chars), cần giải thích chi tiết căn cứ."
            )

        return self
