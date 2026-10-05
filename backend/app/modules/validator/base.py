"""
Abstract Base Class và shared data models cho tất cả API clients học thuật.

Mỗi API client (CrossRef, Semantic Scholar, OpenAlex) kế thừa
``AcademicAPIClient`` và cung cấp lookup theo DOI hoặc Title+Author.
"""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from pydantic import BaseModel, Field

from backend.app.core.constants import APISource


# ─── Shared Data Models ──────────────────────────────────────────────────────


class ExternalPaperRecord(BaseModel):
    """
    Biểu diễn chuẩn hóa một paper được tìm thấy từ bất kỳ API nào.

    Tất cả API clients phải normalize response về format này.
    """

    source: APISource = Field(
        ..., description="API nguồn trả kết quả"
    )
    title: str = Field(
        ..., description="Tiêu đề bài báo đã chuẩn hóa"
    )
    authors: List[str] = Field(
        default_factory=list,
        description="Danh sách tên tác giả (dạng 'LastName, FirstName' nếu có)",
    )
    year: Optional[int] = Field(
        default=None, description="Năm xuất bản"
    )
    doi: Optional[str] = Field(
        default=None, description="DOI (không bao gồm URL prefix)"
    )
    venue: Optional[str] = Field(
        default=None, description="Tạp chí / Hội nghị"
    )
    abstract: Optional[str] = Field(
        default=None,
        description="Abstract của paper — input quan trọng cho Tầng 3",
    )
    url: Optional[str] = Field(
        default=None, description="URL trực tiếp đến paper"
    )
    external_id: Optional[str] = Field(
        default=None,
        description="ID nội bộ trên hệ thống nguồn (S2 paperId, OpenAlex id…)",
    )
    attribution: Optional[str] = Field(
        default=None,
        description="Thông tin attribution / giấy phép bản quyền theo yêu cầu của từng nguồn",
    )
    raw_response: Optional[dict[str, Any]] = Field(
        default=None,
        description="Response gốc từ API (dùng để debug)",
        exclude=True,
    )


class LookupAttempt(BaseModel):
    """Log chi tiết một lần tra cứu API."""

    source: APISource
    lookup_type: str  # "doi" | "title_author"
    query: str
    success: bool
    cached: bool = False
    error_message: Optional[str] = None
    response_time_ms: Optional[float] = None


# ─── Abstract Base Class ─────────────────────────────────────────────────────


class AcademicAPIClient(ABC):
    """
    Interface chung cho tất cả API clients học thuật.

    Mỗi client cần triển khai:
    - ``search_by_doi``: tra cứu theo DOI (chính xác nhất)
    - ``search_by_title_author``: tra cứu theo Title + Author (fallback)
    """

    @abstractmethod
    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng DOI.

        Args:
            doi: Mã DOI (không bao gồm ``https://doi.org/``).

        Returns:
            ``ExternalPaperRecord`` nếu tìm thấy, ``None`` nếu không.
        """
        ...

    @abstractmethod
    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng tiêu đề và tác giả (tùy chọn).

        Args:
            title: Tiêu đề bài báo.
            authors: Danh sách tên tác giả (tùy chọn, tăng precision).

        Returns:
            ``ExternalPaperRecord`` nếu tìm thấy, ``None`` nếu không.
        """
        ...

    @property
    @abstractmethod
    def source_name(self) -> APISource:
        """Trả về enum xác định nguồn API."""
        ...
