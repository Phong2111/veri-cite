from typing import List, Optional, Tuple, Dict, Any
from pydantic import BaseModel, Field
from backend.app.schemas.citation import CitationStyle


class TextBlock(BaseModel):
    """
    Biểu diễn một khối văn bản kèm tọa độ hình học trên trang PDF.
    """
    text: str = Field(..., description="Nội dung văn bản trong block")
    bbox: Tuple[float, float, float, float] = Field(
        ..., description="Tọa độ hình học bounding box: (x0, y0, x1, y1)"
    )
    page_number: int = Field(..., description="Số trang (1-indexed)")
    block_num: int = Field(default=0, description="Chỉ số block trên trang")


class ExtractedPage(BaseModel):
    """
    Biểu diễn dữ liệu văn bản và các khối text của một trang PDF.
    """
    page_number: int = Field(..., description="Số trang (1-indexed)")
    width: float = Field(..., description="Chiều rộng trang (points)")
    height: float = Field(..., description="Chiều cao trang (points)")
    text: str = Field(default="", description="Toàn bộ văn bản trang sau khi lọc header/footer")
    blocks: List[TextBlock] = Field(default_factory=list, description="Danh sách các block văn bản")


class ExtractedDocument(BaseModel):
    """
    Biểu diễn tài liệu PDF đã được trích xuất và phân tách vùng nội dung.
    """
    filename: Optional[str] = Field(default=None, description="Tên file PDF gốc")
    total_pages: int = Field(..., description="Tổng số trang của tài liệu")
    pages: List[ExtractedPage] = Field(default_factory=list, description="Danh sách các trang chi tiết")
    full_text: str = Field(default="", description="Toàn bộ văn bản tài liệu đã làm sạch")
    body_text: str = Field(default="", description="Nội dung thân bài (trước danh mục References)")
    references_raw_text: str = Field(
        default="", description="Nội dung thô của phần References / Danh mục tài liệu tham khảo"
    )
    has_references: bool = Field(default=False, description="Tài liệu có chứa mục References hay không")
    detected_style: CitationStyle = Field(
        default=CitationStyle.UNKNOWN, description="Phong cách trích dẫn nhận diện được"
    )
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata mở rộng của file PDF")
