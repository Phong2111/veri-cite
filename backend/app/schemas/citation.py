from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class CitationStyle(str, Enum):
    APA = "APA"
    IEEE = "IEEE"
    UNKNOWN = "UNKNOWN"


class ReferenceEntry(BaseModel):
    """
    Biểu diễn một mục tài liệu tham khảo đã được chuẩn hóa và bóc tách.
    """
    ref_id: str = Field(..., description="Định danh reference (số thứ tự với IEEE, author-year với APA)")
    raw_text: str = Field(..., description="Chuỗi nguyên bản của reference entry")
    style: CitationStyle = Field(default=CitationStyle.UNKNOWN, description="Phong cách trích dẫn nhận diện được")
    authors: List[str] = Field(default_factory=list, description="Danh sách tên các tác giả đã chuẩn hóa")
    year: Optional[int] = Field(default=None, description="Năm xuất bản")
    title: Optional[str] = Field(default=None, description="Tiêu đề bài báo/tài liệu")
    venue: Optional[str] = Field(default=None, description="Tạp chí, Hội nghị hoặc Nhà xuất bản")
    volume: Optional[str] = Field(default=None, description="Tập (Volume)")
    issue: Optional[str] = Field(default=None, description="Số phát hành (Issue)")
    pages: Optional[str] = Field(default=None, description="Trang (Pages)")
    doi: Optional[str] = Field(default=None, description="Mã định danh số (DOI), ví dụ: 10.1145/...")
    url: Optional[str] = Field(default=None, description="Liên kết URL hoặc link arXiv/DOI")


class InTextCitation(BaseModel):
    """
    Biểu diễn một vị trí trích dẫn trong thân bài (In-text citation).
    """
    citation_id: str = Field(..., description="ID duy nhất của in-text citation")
    marker: str = Field(..., description="Ký hiệu trích dẫn, ví dụ: [1], [1, 2], hoặc (Vaswani et al., 2017)")
    claim_sentence: str = Field(..., description="Câu hoặc ngữ cảnh chứa trích dẫn")
    page_number: Optional[int] = Field(default=None, description="Số trang chứa trích dẫn")
    matched_ref_id: Optional[str] = Field(default=None, description="ref_id tương ứng trong Reference list")
    confidence: float = Field(default=1.0, description="Độ tin cậy của việc map in-text với reference")
