import re
import unicodedata
from typing import List, Optional, Tuple, Dict, Any
from pathlib import Path
import pymupdf

from backend.app.schemas.document import TextBlock, ExtractedPage, ExtractedDocument
from backend.app.schemas.citation import CitationStyle
from backend.app.modules.parser.unicode_patterns import (
    APA_INTEXT_MARKER_RE,
    APA_REF_LINE_MARKER_RE,
    BULLET_START_RE,
    LATIN_UPPER_CHARS,
    PAREN_NUMBERED_START_RE,
    REF_HEADER_PATTERN as _SHARED_REF_HEADER_PATTERN,
    TRAILING_SECTION_HEADER_RE,
    is_ref_subgroup_header,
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

    # Regex nhận diện watermark arXiv ở lề trang (kèm category [cs.XX])
    ARXIV_WATERMARK_PATTERN = re.compile(
        r"arXiv:\d{4}\.\d{4,5}(?:v\d+)?\s*\[[a-z\.\-]+\]",
        re.IGNORECASE
    )

    # Watermark arXiv kèm ngày tháng bị PyMuPDF ghép nhầm vào giữa block thân bài
    _ARXIV_INLINE_STAMP_PATTERN = re.compile(
        r"\s*arXiv:\d{4}\.\d{4,5}(?:v\d+)?\s*\[[a-z\.\-]+\]\s*\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\s*",
        re.IGNORECASE,
    )

    _NEW_ENTRY_START_RE = re.compile(
        r"^\s*(?:\[\d+\]|\d{1,3}[\.\)]\s|\(\d{1,3}\)\s|[•▪●○◦\+\*]\s|-\s)"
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
                    text = unicodedata.normalize("NFC", b[4]).strip()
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

        # Bước 2: Lọc header/footer/watermark và sắp xếp thứ tự đọc (reading order) cho từng trang
        extracted_pages: List[ExtractedPage] = []
        full_cleaned_pages_text: List[str] = []

        for page_idx, page in enumerate(doc):
            page_height = page.rect.height
            page_width = page.rect.width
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

                # Lọc watermark arXiv ở lề trái/phải hoặc block ngắn đơn thuần là watermark
                is_side_margin = (bbox[2] <= page_width * 0.14) or (bbox[0] >= page_width * 0.86)
                if self.ARXIV_WATERMARK_PATTERN.search(text) and (is_side_margin or len(text) < 120):
                    continue

                # Làm sạch stamp arXiv kèm ngày bị dính vào giữa block văn bản
                cleaned_block_text = self._ARXIV_INLINE_STAMP_PATTERN.sub(" ", text).strip()
                if not cleaned_block_text:
                    continue
                if cleaned_block_text != text:
                    b = dict(b, text=cleaned_block_text)

                valid_blocks.append(b)

            # Sắp xếp các block theo thứ tự đọc tự nhiên (Hỗ trợ 2-column)
            sorted_blocks = self._sort_reading_order(valid_blocks, page_width)

            # Xây dựng TextBlock schemas
            text_blocks_schema: List[TextBlock] = []
            for idx, b in enumerate(sorted_blocks):
                tb = TextBlock(
                    text=b["text"],
                    bbox=b["bbox"],
                    page_number=page_idx + 1,
                    block_num=idx
                )
                text_blocks_schema.append(tb)

            page_cleaned_text = self._join_page_blocks(text_blocks_schema)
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

    def _join_page_blocks(self, blocks: List[TextBlock]) -> str:
        """Nối các TextBlock trên một trang, giữ nguyên liên kết cho hanging-indent / dòng gãy."""
        if not blocks:
            return ""
        if len(blocks) == 1:
            return blocks[0].text

        parts: List[str] = [blocks[0].text]
        for prev, curr in zip(blocks, blocks[1:]):
            px0, py0, px1, py1 = prev.bbox
            cx0, cy0, cx1, cy1 = curr.bbox
            prev_text = prev.text.strip()
            curr_text = curr.text.strip()

            # Nhảy cột (cột trái sang cột phải) hoặc trang không liên tục theo chiều dọc
            same_vertical_flow = cy0 >= py1 - 4.0
            dy = cy0 - py1
            prev_lines = max(1, prev_text.count("\n") + 1)
            est_lh = max(9.0, (py1 - py0) / prev_lines)

            starts_new_struct = bool(
                self._NEW_ENTRY_START_RE.match(curr_text)
                or self.REF_HEADER_PATTERN.match(curr_text)
                or TRAILING_SECTION_HEADER_RE.match(curr_text)
                or is_ref_subgroup_header(curr_text)
            )
            prev_is_heading = bool(
                self.REF_HEADER_PATTERN.match(prev_text)
                or TRAILING_SECTION_HEADER_RE.match(prev_text)
                or is_ref_subgroup_header(prev_text)
                or (len(prev_text) < 60 and not prev_text.endswith((".", ",", ";", "-", ":")))
            )

            join_single_nl = False
            if same_vertical_flow and not starts_new_struct and not prev_is_heading:
                is_hanging_indent = (cx0 > px0 + 6.0) and (dy <= est_lh * 1.15)
                is_tight_wrap = (
                    dy <= est_lh * 0.45
                    and (
                        prev_text.endswith((",", ";", "-", "–", ":", "&"))
                        or bool(re.search(rf"\b[{LATIN_UPPER_CHARS}]\.$", prev_text))
                        or (curr_text and curr_text[0].islower())
                        or not prev_text.endswith((".", "!", "?"))
                    )
                )
                if is_hanging_indent or is_tight_wrap:
                    join_single_nl = True

            parts.append(("\n" if join_single_nl else "\n\n") + curr_text)

        return "".join(parts)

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

        left_blocks = []
        right_blocks = []
        full_width_blocks = []

        for b in blocks:
            x0, y0, x1, y1 = b["bbox"]
            width = x1 - x0
            # Block trải rộng (>55% chiều rộng trang) hoặc nằm vắt ngang trục giữa (tiêu đề căn giữa như "PHỤ LỤC")
            # luôn là block toàn trang (full_width_blocks), không được gán nhầm vào cột trái/phải.
            if width > page_width * 0.55 or (x0 < mid_x - 6.0 and x1 > mid_x + 6.0):
                full_width_blocks.append(b)
            elif x1 <= mid_x + (page_width * 0.04):
                left_blocks.append(b)
            elif x0 >= mid_x - (page_width * 0.04):
                right_blocks.append(b)
            else:
                full_width_blocks.append(b)

        # Kiểm tra 2 cột dựa trên chồng lấn hình học theo trục dọc, mật độ ký tự, bề rộng cột,
        # và đảm bảo không phải trang 1 cột có bảng/tiêu đề căn giữa xen kẽ giữa các đoạn văn toàn trang.
        is_two_column = False
        if len(left_blocks) >= 1 and len(right_blocks) >= 1:
            left_y0 = min(b["bbox"][1] for b in left_blocks)
            left_y1 = max(b["bbox"][3] for b in left_blocks)
            right_y0 = min(b["bbox"][1] for b in right_blocks)
            right_y1 = max(b["bbox"][3] for b in right_blocks)
            y_overlap = min(left_y1, right_y1) - max(left_y0, right_y0)
            left_chars = sum(len(b["text"]) for b in left_blocks)
            right_chars = sum(len(b["text"]) for b in right_blocks)
            left_max_w = max(b["bbox"][2] - b["bbox"][0] for b in left_blocks) / page_width
            right_max_w = max(b["bbox"][2] - b["bbox"][0] for b in right_blocks) / page_width

            col_top = min(left_y0, right_y0)
            col_bot = max(left_y1, right_y1)
            interleaved_full = [
                fb for fb in full_width_blocks
                if fb["bbox"][1] > col_top + 10.0 and fb["bbox"][3] < col_bot - 10.0
            ]
            interleaved_chars = sum(len(fb["text"]) for fb in interleaved_full)

            if (
                y_overlap > 40.0
                and left_chars >= 40
                and right_chars >= 40
                and left_max_w >= 0.25
                and right_max_w >= 0.25
                and len(interleaved_full) <= 2
                and interleaved_chars <= (left_chars + right_chars) * 0.35
            ):
                is_two_column = True

        if not is_two_column:
            # Sắp xếp đơn giản từ trên xuống dưới (theo y0), nếu y0 xấp xỉ thì theo x0
            return sorted(blocks, key=lambda b: (round(b["bbox"][1] / 8.0) * 8.0, b["bbox"][0]))

        # Với trang 2 cột:
        # 1. Các full_width_blocks nằm ở phía trên (trước cột)
        # 2. Cột trái (từ trên xuống dưới)
        # 3. Cột phải (từ trên xuống dưới)
        # 4. Các full_width_blocks nằm ở phía dưới
        top_span = []
        bottom_span = []

        col_min_y = min(b["bbox"][1] for b in left_blocks + right_blocks)
        col_max_y = max(b["bbox"][3] for b in left_blocks + right_blocks)

        for b in full_width_blocks:
            if b["bbox"][3] <= col_min_y + 15:
                top_span.append(b)
            elif b["bbox"][1] >= col_max_y - 15:
                bottom_span.append(b)
            else:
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
        matches = list(self.REF_HEADER_PATTERN.finditer(full_text))
        if not matches:
            alt_pattern = re.compile(
                r"\n\s*(?:\[?\d+\]?\.?\s*)?"
                r"(?:REFERENCES|BIBLIOGRAPHY|WORKS\s+CITED|SOURCES|REFERENCE\s+LIST"
                r"|TÀI\s+LIỆU\s+THAM\s+KHẢO|NGUỒN\s+THAM\s+KHẢO)\s*\n",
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

        # Cắt bỏ phần phụ lục / ghi chú / lời cảm ơn ở cuối bài chỉ khi khớp đúng tiêu đề độc lập
        for app_match in TRAILING_SECTION_HEADER_RE.finditer(ref_text):
            matched_line = app_match.group(0).strip()
            if app_match.start() > 50 and not (
                re.search(r"\b(?:19|20)\d{2}\b", matched_line)
                or "http" in matched_line.lower()
                or "doi:" in matched_line.lower()
            ):
                ref_text = ref_text[: app_match.start()].strip()
                break

        # Kiểm tra xem phần sau header có thực sự chứa các dòng trích dẫn không
        has_citations = bool(
            re.search(r"\[\d+\]", ref_text)
            or re.search(r"(?:^|\n)\s*(?:\d{1,3}[\.\)]|\(\d{1,3}\))\s+", ref_text)
            or re.search(r"\b(?:19|20)\d{2}\b", ref_text)
            or re.search(r"https?://", ref_text, re.IGNORECASE)
            or re.search(r"\(n\.d\.\)", ref_text, re.IGNORECASE)
        )

        return body_text, ref_text, has_citations

    def _detect_citation_style(self, text: str, body_text: str = "") -> CitationStyle:
        """
        Thống kê các dấu hiệu đặc trưng để nhận diện chuẩn trích dẫn (IEEE vs APA).
        """
        ieee_markers = len(re.findall(r"(?:^|\n)\s*\[\d+\]", text))
        dot_num_markers = len(re.findall(rf"(?:^|\n)\s*\d{{1,3}}\.\s+[{LATIN_UPPER_CHARS}]", text))
        paren_num_markers = sum(
            1 for ln in text.splitlines() if PAREN_NUMBERED_START_RE.match(ln.strip())
        )
        body_ieee_brackets = len(re.findall(r"\[[1-9]\d*(?:\s*[-–,;]\s*[1-9]\d*)*\]", body_text)) if body_text else 0
        body_paren_nums = (
            len(re.findall(r"(?<!Eq\.\s)(?<!Fig\.\s)\(([1-9]\d?(?:\s*[,;\-–]\s*[1-9]\d?)*)\)", body_text))
            if body_text
            else 0
        )
        apa_markers = len(APA_INTEXT_MARKER_RE.findall(body_text or text))
        # Also count AAAI/Natbib space-separated parenthetical citations: (Zhao et al. 2025)
        apa_space_markers = len(
            re.findall(
                rf"\([{LATIN_UPPER_CHARS}][{LATIN_UPPER_CHARS}a-z\u00C0-\u024F\u1E00-\u1EFF\s\.\-&]{{1,80}}?\s+(?:19|20)\d{{2}}[a-z]?\)",
                body_text or text,
            )
        )
        apa_ref_markers = len(APA_REF_LINE_MARKER_RE.findall(text))
        natbib_ref_markers = len(re.findall(r"(?:^|\n).{10,240}?\.\s+(?:19|20)\d{2}[a-z]?\.\s+", text))

        if ieee_markers >= 2 and body_ieee_brackets >= 2 and (apa_markers + apa_space_markers) == 0:
            return CitationStyle.IEEE
        if ieee_markers >= 3 and ieee_markers > (apa_markers + apa_space_markers + apa_ref_markers):
            return CitationStyle.IEEE
        if paren_num_markers >= 2 and (apa_markers + apa_space_markers + apa_ref_markers) < 2:
            return CitationStyle.IEEE
        if paren_num_markers >= 2 and body_paren_nums >= 2 and apa_markers < 2:
            return CitationStyle.IEEE
        if dot_num_markers >= 2 and (body_ieee_brackets >= 2 or re.search(r":\s+[A-Z\"]", text)) and apa_markers < 3:
            return CitationStyle.IEEE
        if (apa_markers + apa_space_markers + apa_ref_markers + natbib_ref_markers) >= 2:
            return CitationStyle.APA

        return CitationStyle.UNKNOWN
