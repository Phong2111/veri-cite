import re
from typing import List, Optional, Tuple, Dict, Any
from pathlib import Path
import pymupdf

from backend.app.schemas.document import TextBlock, ExtractedPage, ExtractedDocument
from backend.app.schemas.citation import CitationStyle
from backend.app.modules.parser.unicode_patterns import (
    APA_INTEXT_MARKER_RE,
    APA_REF_LINE_MARKER_RE,
    REF_HEADER_PATTERN as _SHARED_REF_HEADER_PATTERN,
)


class PDFExtractor:
    """
    Trích xuất văn bản từ tài liệu PDF học thuật sử dụng PyMuPDF.
    - Giữ đúng cấu trúc thứ tự đọc (hỗ trợ single-column và multi-column).
    - Loại bỏ thông minh header, footer, số trang và running watermarks.
    - Nhận diện và phân tách phân vùng thân bài (body) và tài liệu tham khảo (References).
    """

    # Regex nhận diện tiêu đề mục Tài liệu tham khảo
    REF_HEADER_PATTERN = _SHARED_REF_HEADER_PATTERN

    # Regex nhận diện số trang
    PAGE_NUMBER_PATTERN = re.compile(
        r"^\s*(?:page\s*)?(?:\d+|[ivxlcdm]+)(?:\s*(?:of|/)\s*\d+)?\s*$",
        re.IGNORECASE
    )

    # Regex nhận diện watermark arXiv ở lề trang
    ARXIV_WATERMARK_PATTERN = re.compile(
        r"arXiv:\d{4}\.\d{4,5}(?:v\d+)?\s*\[[a-z\.\-]+\]",
        re.IGNORECASE
    )

    def __init__(
        self,
        margin_top_ratio: float = 0.07,
        margin_bottom_ratio: float = 0.07,
    ):
        """
        Khởi tạo PDFExtractor với cấu hình tỉ lệ biên an toàn header/footer.
        """
        self.margin_top_ratio = margin_top_ratio
        self.margin_bottom_ratio = margin_bottom_ratio

    def extract_from_file(self, file_path: str) -> ExtractedDocument:
        """Trích xuất dữ liệu từ đường dẫn file PDF."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Không tìm thấy file PDF tại: {file_path}")

        doc = pymupdf.open(str(path))
        try:
            return self._process_document(doc, filename=path.name)
        finally:
            doc.close()

    def extract_from_bytes(self, pdf_bytes: bytes, filename: Optional[str] = None) -> ExtractedDocument:
        """Trích xuất dữ liệu từ byte stream PDF."""
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        try:
            return self._process_document(doc, filename=filename)
        finally:
            doc.close()

    def _process_document(self, doc: pymupdf.Document, filename: Optional[str] = None) -> ExtractedDocument:
        total_pages = len(doc)
        if total_pages == 0:
            return ExtractedDocument(
                filename=filename,
                total_pages=0,
                pages=[],
                full_text="",
                body_text="",
                references_raw_text="",
                has_references=False,
                detected_style=CitationStyle.UNKNOWN
            )

        # Bước 1: Thu thập sơ bộ các block văn bản và thống kê tần suất xuất hiện ở rìa trang
        raw_pages_blocks: List[List[Dict[str, Any]]] = []
        margin_text_counts: Dict[str, int] = {}

        for page_idx, page in enumerate(doc):
            page_height = page.rect.height
            page_width = page.rect.width
            top_bound = page_height * self.margin_top_ratio
            bottom_bound = page_height * (1.0 - self.margin_bottom_ratio)

            # Lấy blocks dạng (x0, y0, x1, y1, text, block_no, block_type)
            # block_type == 0 là text block, 1 là image block
            page_blocks = []
            for b in page.get_text("blocks"):
                if b[6] == 0:  # chỉ xử lý text
                    text = b[4].strip()
                    if not text:
                        continue
                    bbox = (b[0], b[1], b[2], b[3])
                    is_in_margin = (bbox[3] <= top_bound) or (bbox[1] >= bottom_bound)
                    
                    if is_in_margin:
                        # Chuẩn hóa ngắn gọn để đếm tần suất lặp lại giữa các trang
                        norm = re.sub(r"\s+", " ", text).strip().lower()
                        margin_text_counts[norm] = margin_text_counts.get(norm, 0) + 1

                    page_blocks.append({
                        "bbox": bbox,
                        "text": text,
                        "block_no": b[5],
                        "in_margin": is_in_margin,
                    })

            raw_pages_blocks.append(page_blocks)

        # Bước 2: Lọc header/footer và sắp xếp thứ tự đọc (reading order) cho từng trang
        extracted_pages: List[ExtractedPage] = []
        full_cleaned_pages_text: List[str] = []

        for page_idx, page in enumerate(doc):
            page_height = page.rect.height
            page_width = page.rect.width
            top_bound = page_height * self.margin_top_ratio
            bottom_bound = page_height * (1.0 - self.margin_bottom_ratio)
            page_blocks = raw_pages_blocks[page_idx]

            valid_blocks: List[Dict[str, Any]] = []
            for b in page_blocks:
                bbox = b["bbox"]
                text = b["text"]
                norm = re.sub(r"\s+", " ", text).strip().lower()

                # Kiểm tra lọc Header/Footer
                if b["in_margin"]:
                    # 1. Là số trang (1, 2, Page 3, iii...)
                    if self.PAGE_NUMBER_PATTERN.match(text):
                        continue
                    # 2. Text lặp lại từ 2 trang trở lên (Running headers / Author names / Conference names)
                    if margin_text_counts.get(norm, 0) >= 2 and total_pages > 1:
                        continue
                    # 3. Watermark arXiv thường nằm sát mép
                    if self.ARXIV_WATERMARK_PATTERN.search(text):
                        continue

                valid_blocks.append(b)

            # Sắp xếp các block theo thứ tự đọc tự nhiên (Hỗ trợ 2-column)
            sorted_blocks = self._sort_reading_order(valid_blocks, page_width)

            # Xây dựng TextBlock schemas
            text_blocks_schema: List[TextBlock] = []
            page_text_parts: List[str] = []
            for idx, b in enumerate(sorted_blocks):
                tb = TextBlock(
                    text=b["text"],
                    bbox=b["bbox"],
                    page_number=page_idx + 1,
                    block_num=idx
                )
                text_blocks_schema.append(tb)
                page_text_parts.append(b["text"])

            page_cleaned_text = "\n\n".join(page_text_parts)
            extracted_pages.append(
                ExtractedPage(
                    page_number=page_idx + 1,
                    width=page_width,
                    height=page_height,
                    text=page_cleaned_text,
                    blocks=text_blocks_schema
                )
            )
            full_cleaned_pages_text.append(page_cleaned_text)

        full_text = "\n\n".join(full_cleaned_pages_text)

        # Bước 3: Phân tách phân vùng Thân bài (body) và References
        body_text, ref_text, has_ref = self._split_references_section(full_text)

        # Nhận diện sơ bộ phong cách trích dẫn trong văn bản (xét cả References lẫn Body để tránh lệch Springer LNCS)
        detected_style = self._detect_citation_style(ref_text if has_ref else full_text, body_text=body_text)

        metadata = {
            "title": doc.metadata.get("title") if doc.metadata else None,
            "author": doc.metadata.get("author") if doc.metadata else None,
            "creator": doc.metadata.get("creator") if doc.metadata else None,
            "producer": doc.metadata.get("producer") if doc.metadata else None,
        }

        return ExtractedDocument(
            filename=filename,
            total_pages=total_pages,
            pages=extracted_pages,
            full_text=full_text,
            body_text=body_text,
            references_raw_text=ref_text,
            has_references=has_ref,
            detected_style=detected_style,
            metadata=metadata
        )

    def _sort_reading_order(
        self,
        blocks: List[Dict[str, Any]],
        page_width: float
    ) -> List[Dict[str, Any]]:
        """
        Sắp xếp các khối văn bản theo thứ tự đọc tự nhiên.
        Tự động phân biệt cấu trúc văn bản 1 cột (single-column) hoặc 2 cột (two-column).
        """
        if len(blocks) <= 1:
            return blocks

        mid_x = page_width / 2.0

        # Kiểm tra xem trang có cấu trúc 2 cột rõ rệt hay không
        left_blocks = []
        right_blocks = []
        full_width_blocks = []

        for b in blocks:
            x0, y0, x1, y1 = b["bbox"]
            width = x1 - x0
            # Nếu block trải rộng hơn 65% chiều rộng trang -> coi là block tràn cột (Title, Abstract, Section header)
            if width > page_width * 0.65:
                full_width_blocks.append(b)
            elif x1 <= mid_x + (page_width * 0.08):
                left_blocks.append(b)
            elif x0 >= mid_x - (page_width * 0.08):
                right_blocks.append(b)
            else:
                full_width_blocks.append(b)

        # Nếu có sự xuất hiện rõ rệt của cả 2 cột bên trái và phải (mỗi bên ít nhất 2 blocks)
        is_two_column = (len(left_blocks) >= 2 and len(right_blocks) >= 2)

        if not is_two_column:
            # Sắp xếp đơn giản từ trên xuống dưới (theo y0), nếu y0 xấp xỉ thì theo x0
            return sorted(blocks, key=lambda b: (round(b["bbox"][1] / 8.0) * 8.0, b["bbox"][0]))

        # Với trang 2 cột:
        # Nhóm theo phân vùng ngang:
        # 1. Các full_width_blocks nằm ở phía trên (trước cột)
        # 2. Cột trái (từ trên xuống dưới)
        # 3. Cột phải (từ trên xuống dưới)
        # 4. Các full_width_blocks nằm ở phía dưới
        top_span = []
        bottom_span = []
        
        # Tìm tọa độ y0 thấp nhất và y1 cao nhất của 2 cột
        col_min_y = min([b["bbox"][1] for b in left_blocks + right_blocks])
        col_max_y = max([b["bbox"][3] for b in left_blocks + right_blocks])

        for b in full_width_blocks:
            if b["bbox"][3] <= col_min_y + 15:
                top_span.append(b)
            elif b["bbox"][1] >= col_max_y - 15:
                bottom_span.append(b)
            else:
                # Nằm giữa lưng chừng 2 cột: xếp tạm vào cột trái theo tọa độ y
                left_blocks.append(b)

        top_span.sort(key=lambda b: b["bbox"][1])
        left_blocks.sort(key=lambda b: b["bbox"][1])
        right_blocks.sort(key=lambda b: b["bbox"][1])
        bottom_span.sort(key=lambda b: b["bbox"][1])

        return top_span + left_blocks + right_blocks + bottom_span

    def _split_references_section(self, full_text: str) -> Tuple[str, str, bool]:
        """
        Tìm tiêu đề mục References và tách văn bản thành thân bài (body) và danh mục tài liệu tham khảo (references).
        """
        # Tìm tất cả các vị trí khớp với REF_HEADER_PATTERN
        matches = list(self.REF_HEADER_PATTERN.finditer(full_text))
        if not matches:
            # Thử pattern linh hoạt hơn (ví dụ: 'References' nằm riêng trên 1 dòng kèm khoảng trắng)
            alt_pattern = re.compile(
                r"\n\s*(?:\[?\d+\]?\.?\s*)?(?:REFERENCES|BIBLIOGRAPHY|TÀI LIỆU THAM KHẢO)\s*\n",
                re.IGNORECASE
            )
            matches = list(alt_pattern.finditer(full_text))

        if not matches:
            return full_text, "", False

        # Nếu có nhiều kết quả (ví dụ xuất hiện trong Mục lục đầu bài):
        # Chọn kết quả nằm ở nửa sau của tài liệu (thường ở cuối bài)
        chosen_match = matches[-1]
        text_len = len(full_text)
        for m in reversed(matches):
            if m.start() >= text_len * 0.3:
                chosen_match = m
                break

        header_start = chosen_match.start()
        header_end = chosen_match.end()

        body_text = full_text[:header_start].strip()
        ref_text = full_text[header_end:].strip()

        # Truncate any trailing Appendix / Supplementary section after References
        appendix_match = re.search(
            r"(?:\n\s*(?:APPENDIX|APPENDICES|SUPPLEMENTARY\s+MATERIALS?|Appendix(?:\s+[A-Z0-9]+)?)\s*(?:\n|:|$)|\n\s*A\s*\n\s*[A-Z][a-z]+(?:\s+[A-Za-z\-]+){1,8}\s*\n)",
            ref_text,
        )
        if appendix_match and appendix_match.start() > 100:
            ref_text = ref_text[: appendix_match.start()].strip()

        # Kiểm tra xem phần sau header có thực sự chứa các dòng trích dẫn không
        # Ví dụ có chứa các mẫu [1] hoặc Tên (Năm)
        has_citations = bool(
            re.search(r"\[\d+\]", ref_text) or
            re.search(r"\b(?:19|20)\d{2}\b", ref_text)
        )

        return body_text, ref_text, has_citations

    def _detect_citation_style(self, text: str, body_text: str = "") -> CitationStyle:
        """
        Thống kê các dấu hiệu đặc trưng để nhận diện chuẩn trích dẫn (IEEE vs APA).
        """
        ieee_markers = len(re.findall(r"(?:^|\n)\s*\[\d+\]", text))
        dot_num_markers = len(re.findall(r"(?:^|\n)\s*\d{1,3}\.\s+[A-Z\u00C0-\u024F\u1E00-\u1EFF]", text))
        body_ieee_brackets = len(re.findall(r"\[[1-9]\d*(?:\s*[-–,;]\s*[1-9]\d*)*\]", body_text)) if body_text else 0
        apa_markers = len(APA_INTEXT_MARKER_RE.findall(body_text or text))
        # Also count AAAI/Natbib space-separated parenthetical citations: (Zhao et al. 2025)
        apa_space_markers = len(re.findall(r"\([A-Z\u00C0-\u024F\u1E00-\u1EFF][A-Za-z\u00C0-\u024F\u1E00-\u1EFF\s\.\-&]{1,80}?\s+(?:19|20)\d{2}[a-z]?\)", body_text or text))
        apa_ref_markers = len(APA_REF_LINE_MARKER_RE.findall(text))
        natbib_ref_markers = len(re.findall(r"(?:^|\n).{10,180}?\.\s+(?:19|20)\d{2}[a-z]?\.\s+", text))

        # Only consider dot-numbered markers if they don't look like AAAI/Natbib author lists with year
        if ieee_markers >= 3 and ieee_markers > (apa_markers + apa_space_markers + apa_ref_markers):
            return CitationStyle.IEEE
        if dot_num_markers >= 2 and (body_ieee_brackets >= 2 or re.search(r":\s+[A-Z\"]", text)) and apa_markers < 3:
            return CitationStyle.IEEE
        if (apa_markers + apa_space_markers + apa_ref_markers + natbib_ref_markers) >= 2:
            return CitationStyle.APA

        return CitationStyle.UNKNOWN
