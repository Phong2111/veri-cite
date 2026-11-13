"""
Module bóc tách In-text Citation trong thân bài.

Hỗ trợ hai chuẩn phổ biến nhất trong bài báo khoa học:

- **IEEE (Numbered):** [1], [1, 2], [1-3], [1, 3-5, 7]
  Mỗi số trong ngoặc vuông tương ứng với một reference entry trong danh mục.

- **APA 7 (Author-Date):**
  + Parenthetical: (Smith, 2023), (Smith & Jones, 2023),
    (Smith et al., 2023), (Smith, 2023; Jones, 2022)
  + Narrative: Smith (2023), Smith et al. (2023)

Output: Danh sách ParsedCitationInfo kèm metadata (ref_number / author_key / year)
để CitationMapper có thể ghép cặp mà không cần re-parse.
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Set

from backend.app.modules.parser.unicode_patterns import LATIN_ALPHA_CHARS, LATIN_UPPER_CHARS
from backend.app.schemas.citation import CitationStyle, InTextCitation


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class ParsedCitationInfo:
    """
    Kết quả parse kèm metadata bổ sung, dùng cho CitationMapper.

    Attributes:
        citation: Đối tượng InTextCitation chuẩn (Pydantic schema).
        ieee_ref_number: Số tham chiếu IEEE (ví dụ: 1, 2, 3).
        apa_author_key: Họ tác giả đầu tiên (ví dụ: "Vaswani").
        apa_year: Năm xuất bản (ví dụ: "2017", "2023a").
    """
    citation: InTextCitation
    ieee_ref_number: Optional[int] = None
    apa_author_key: Optional[str] = None
    apa_year: Optional[str] = None


# =============================================================================
# MAIN PARSER CLASS
# =============================================================================

class InTextParser:
    """
    Bóc tách tất cả in-text citation từ thân bài tiểu luận/bài báo.

    Quy trình:
    1. Nhận diện phong cách trích dẫn (IEEE hoặc APA) nếu chưa biết.
    2. Quét toàn bộ thân bài bằng regex phù hợp.
    3. Mở rộng các marker phức hợp ([1, 3-5] → 4 citations riêng biệt).
    4. Trích xuất câu ngữ cảnh (claim_sentence) cho từng citation.
    5. Đóng gói kết quả kèm metadata cho CitationMapper.
    """

    # =========================================================================
    # REGEX PATTERNS
    # =========================================================================

    # --- IEEE ---

    # Bắt ngoặc vuông chứa ít nhất một số nguyên dương, có thể có dấu phẩy/gạch ngang
    # Matches: [1], [1, 2], [1,2,3], [1-3], [1, 3–5], [1,3-5,7]
    # KHÔNG match: [word], [a], [Fig. 1], [Table 2], [0, 1] (khoảng toán học)
    IEEE_BRACKET_RE = re.compile(
        r'\[(([1-9]\d*)(?:\s*[,;\s]\s*[1-9]\d*|\s*[-–]\s*[1-9]\d*)*)\]'
    )

    # Tách range (3-5, 2–7) hoặc số đơn lẻ trong nội dung bracket
    IEEE_RANGE_RE = re.compile(r'([1-9]\d*)\s*[-–]\s*([1-9]\d*)')
    IEEE_SINGLE_NUM_RE = re.compile(r'([1-9]\d*)')

    # --- APA Parenthetical ---

    # Tìm nội dung bên trong ngoặc tròn (5-400 ký tự)
    PAREN_RE = re.compile(r'\(([^()]{5,400})\)')

    # Validate nội dung ngoặc có chứa pattern Author + Year
    APA_VALIDATE_RE = re.compile(
        rf"[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+"
        r".*?"
        r"(?:19|20)\d{2}",
        re.DOTALL,
    )

    # --- APA Narrative ---

    # Hỗ trợ cả họ đơn phương Tây ("Smith (2023)") lẫn tên đầy đủ tiếng Việt
    # ("Theo Nguyễn Văn An (2022)", "Trần Thị Bích & Lê Minh (2021)")
    _NAME_WORD = rf"[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]*"
    _FULL_NAME = rf"{_NAME_WORD}(?:\s+(?:van|von|de|del|der|la|{_NAME_WORD})){{0,3}}"
    APA_NARRATIVE_RE = re.compile(
        r"(?i:\b(?:Theo|Như|Xem|Tại)\s+)?"
        rf"({_FULL_NAME}"                                        # group 1: tác giả đầu (hoặc 1 cặp tác giả)
        r"(?:"
        r"\s+(?:et\s+al\.?|và\s+cs\.?|và\s+cộng\s+sự|cùng\s+cs\.?)"
        rf"|\s+(?:and|\&|và)\s+{_FULL_NAME}"
        r")?"
        r")\s+"
        r"\(((?:19|20)\d{2}[a-z]?)\)"                            # group 2: (năm)
    )

    # --- Filters ---

    # Loại trừ false positive: ngoặc tròn KHÔNG phải citation
    FALSE_POS_RE = re.compile(
        r"^(?:"
        r"\d+(?:\.\d+)?[%°]"                                    # 5%, 3.14°
        r"|[ivxlcdm]+$"                                         # số La Mã
        r"|(?:Fig|Figs|Table|Eq|Eqn|Sec|Ch|Appendix"
        r"|Bảng|Hình|Sơ\s+đồ|Biểu\s+đồ|Chương|Mục|Phần|Điều|Khoản|Phụ\s+lục"
        r"|Nghị\s+định|Quyết\s+định|Thông\s+tư|Luật|Hiến\s+pháp)\b"
        r"|pp?\.\s*\d+"                                          # p. 5, pp. 5-10
        r"|\d+\s*(?:ms|sec|min|hr|Hz|KB|MB|GB|TB)\b"             # đơn vị
        r"|n\s*=\s*\d+"                                          # n = 50
        r"|[Rr]\s*[²=]"                                          # R² = 0.95
        r"|[α-ωΑ-Ω]\s*[=<>]"                                    # α = 0.05
        r")",
        re.IGNORECASE
    )

    # Prefix phổ biến trước citation APA (cần loại bỏ khi parse)
    APA_PREFIX_RE = re.compile(
        r"^(?:e\.g\.,?\s*|i\.e\.,?\s*|see\s+also\s+|see\s+|cf\.\s*|also\s+"
        r"|as\s+cited\s+in\s+|ví\s+dụ:?\s*|xem\s+thêm\s+|xem\s+|theo\s+)",
        re.IGNORECASE
    )

    # Nhận diện "et al."
    ET_AL_RE = re.compile(r"\s*(?:\bet\s+al\.?|\bvà\s+cs\.?|\bvà\s+cộng\s+sự|\bcùng\s+cs\.?)\s*", re.IGNORECASE)

    # Từ KHÔNG phải tên tác giả (dùng để lọc APA Narrative false positive)
    NON_AUTHOR_WORDS = frozenset({
        'Table', 'Figure', 'Fig', 'Equation', 'Eq', 'Section', 'Sec',
        'Chapter', 'Ch', 'Appendix', 'Step', 'Phase', 'Part', 'Version',
        'Type', 'Model', 'Method', 'Algorithm', 'Experiment', 'Study',
        'Note', 'Example', 'Case', 'Group', 'Sample', 'Set', 'Level',
        'Volume', 'Issue', 'Page', 'Item', 'Class', 'Category', 'Ref',
        'About', 'After', 'Before', 'Between', 'During', 'Since', 'Until',
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December',
        # Vietnamese structural / legal / non-author words
        'Bảng', 'Hình', 'Sơ', 'Biểu', 'Chương', 'Mục', 'Phần', 'Điều', 'Khoản',
        'Nghị', 'Quyết', 'Thông', 'Luật', 'Hiến', 'Phụ', 'Theo', 'Xem', 'Ví',
        'Nguồn', 'Ghi', 'Tác', 'Nghiên', 'Kết', 'Tháng', 'Năm', 'Quý',
        'Việt', 'Hà', 'Sài', 'Đà', 'Cần',
    })
    _NON_AUTHOR_WORDS_LOWER = frozenset(w.casefold() for w in NON_AUTHOR_WORDS)

    # Viết tắt KHÔNG nên cắt câu tại dấu chấm
    ABBREVIATIONS = frozenset({
        'al', 'e.g', 'i.e', 'vs', 'cf', 'et', 'Dr', 'Mr', 'Mrs', 'Ms',
        'Prof', 'Fig', 'Figs', 'Eq', 'Eqs', 'Sec', 'Vol', 'vol', 'No',
        'no', 'pp', 'ed', 'eds', 'Rev', 'Trans', 'Proc', 'Int', 'Natl',
        'Dept', 'Univ', 'Inc', 'Ltd', 'Corp', 'cs', 'tr', 'TS', 'PGS', 'GS', 'ThS', 'CN', 'KS',
    })

    def __init__(self):
        self._counter = 0

    def _make_id(self, prefix: str = "CIT") -> str:
        """Tạo citation_id duy nhất, đánh số tăng dần."""
        self._counter += 1
        return f"{prefix}_{self._counter:04d}"

    # =========================================================================
    # PUBLIC API
    # =========================================================================

    def parse(
        self,
        body_text: str,
        style: CitationStyle = CitationStyle.UNKNOWN,
    ) -> List[ParsedCitationInfo]:
        """
        Bóc tách tất cả in-text citations từ thân bài.

        Args:
            body_text: Nội dung thân bài (trường body_text của ExtractedDocument,
                       đã tách khỏi phần References).
            style: Phong cách trích dẫn đã nhận diện. Nếu UNKNOWN, tự detect.

        Returns:
            Danh sách ParsedCitationInfo sắp xếp theo thứ tự xuất hiện.
            - IEEE: ieee_ref_number được điền, matched_ref_id được set sơ bộ.
            - APA: apa_author_key + apa_year được điền, matched_ref_id = None.
        """
        if not body_text or not body_text.strip():
            return []

        self._counter = 0

        if style == CitationStyle.UNKNOWN:
            style = self._detect_style(body_text)

        if style == CitationStyle.IEEE:
            return self._parse_ieee(body_text)
        elif style == CitationStyle.APA:
            return self._parse_apa(body_text)
        else:
            # Thử cả hai, chọn kết quả có nhiều citation hơn
            ieee_results = self._parse_ieee(body_text)
            self._counter = 0
            apa_results = self._parse_apa(body_text)
            return ieee_results if len(ieee_results) >= len(apa_results) else apa_results

    # =========================================================================
    # IEEE PARSER
    # =========================================================================

    def _parse_ieee(self, text: str) -> List[ParsedCitationInfo]:
        """
        Bóc tách trích dẫn dạng IEEE: [1], [1, 2], [1-3], [1, 3-5, 7].
        Mỗi số trong ngoặc vuông được tách thành một ParsedCitationInfo riêng.
        """
        results: List[ParsedCitationInfo] = []

        for match in self.IEEE_BRACKET_RE.finditer(text):
            content = match.group(1).strip()
            marker = match.group(0)          # ví dụ: "[1, 3-5]"
            pos_start = match.start()
            pos_end = match.end()

            # Mở rộng nội dung thành danh sách số
            numbers = self._expand_ieee_content(content)
            if not numbers:
                continue

            # Lọc false positive: số quá lớn (> 500) thường không phải citation
            if max(numbers) > 500:
                continue

            # Trích xuất câu ngữ cảnh
            claim = self._extract_claim_sentence(text, pos_start, pos_end)

            for num in numbers:
                cit = InTextCitation(
                    citation_id=self._make_id("IEEE"),
                    marker=marker,
                    claim_sentence=claim,
                    page_number=None,
                    matched_ref_id=str(num),   # Ghép sơ bộ theo số trong ngoặc
                    confidence=1.0,
                )
                results.append(ParsedCitationInfo(
                    citation=cit,
                    ieee_ref_number=num,
                ))

        return results

    def _expand_ieee_content(self, content: str) -> List[int]:
        """
        Mở rộng nội dung ngoặc vuông IEEE thành danh sách số nguyên.

        Ví dụ:
            '1, 3-5, 7' → [1, 3, 4, 5, 7]
            '1'         → [1]
            '2–4'       → [2, 3, 4]
        """
        nums: Set[int] = set()

        # 1. Xử lý các dải số (range) trước: "3-5", "2–4"
        remaining = content
        for m in self.IEEE_RANGE_RE.finditer(content):
            lo, hi = int(m.group(1)), int(m.group(2))
            if 0 < hi - lo <= 50:  # Giới hạn range hợp lý
                for n in range(lo, hi + 1):
                    nums.add(n)
            # Xóa range đã xử lý để tránh đếm lại số đơn
            remaining = remaining.replace(m.group(0), ' ', 1)

        # 2. Xử lý số đơn lẻ còn lại
        for m in self.IEEE_SINGLE_NUM_RE.finditer(remaining):
            nums.add(int(m.group(1)))

        return sorted(nums)

    # =========================================================================
    # APA PARSER
    # =========================================================================

    def _parse_apa(self, text: str) -> List[ParsedCitationInfo]:
        """
        Bóc tách trích dẫn dạng APA 7.
        Xử lý cả hai dạng:
        - Parenthetical: (Smith, 2023), (Smith & Jones, 2023; Lee, 2022)
        - Narrative: Smith (2023), Smith et al. (2023)
        """
        results: List[ParsedCitationInfo] = []

        # Theo dõi vị trí đã xử lý để tránh trùng lặp
        processed_spans: List[Tuple[int, int]] = []

        # --- Dạng 1: Parenthetical (nội dung hoàn toàn trong ngoặc tròn) ---
        for match in self.PAREN_RE.finditer(text):
            content = match.group(1).strip()
            marker = match.group(0)
            pos_start = match.start()
            pos_end = match.end()

            # Validate cơ bản: phải có Author + Year
            if not self.APA_VALIDATE_RE.search(content):
                continue
            # Loại trừ false positive
            if self.FALSE_POS_RE.match(content):
                continue

            # Loại bỏ prefix ("e.g., ", "see ", ...)
            clean_content = self.APA_PREFIX_RE.sub('', content).strip()

            # Tách các citation riêng biệt (phân cách bằng ;)
            sub_parts = re.split(r'\s*;\s*', clean_content)

            claim = self._extract_claim_sentence(text, pos_start, pos_end)

            parsed_any = False
            for part in sub_parts:
                part = part.strip()
                if not part:
                    continue

                result = self._extract_apa_author_year(part)
                if result is None:
                    continue

                author_key, year_str = result
                parsed_any = True

                cit = InTextCitation(
                    citation_id=self._make_id("APA"),
                    marker=marker,
                    claim_sentence=claim,
                    page_number=None,
                    matched_ref_id=None,       # Chờ CitationMapper ghép
                    confidence=1.0,
                )
                results.append(ParsedCitationInfo(
                    citation=cit,
                    apa_author_key=author_key,
                    apa_year=year_str,
                ))

            if parsed_any:
                processed_spans.append((pos_start, pos_end))

        # --- Dạng 2: Narrative (tác giả NGOÀI ngoặc, năm TRONG ngoặc) ---
        for match in self.APA_NARRATIVE_RE.finditer(text):
            author_part = match.group(1).strip()
            year_str = match.group(2).strip()
            pos_start = match.start()
            pos_end = match.end()

            # Kiểm tra trùng lặp với parenthetical đã parse
            if self._overlaps_any(pos_start, pos_end, processed_spans):
                continue

            # Lọc false positive: từ không phải tên tác giả (so khớp không phân biệt hoa/thường)
            first_word = author_part.split()[0] if author_part else ""
            if first_word in self.NON_AUTHOR_WORDS or first_word.casefold() in self._NON_AUTHOR_WORDS_LOWER:
                continue

            # Trích xuất author key
            author_key = self._normalize_apa_author(author_part)
            if not author_key:
                continue

            marker = match.group(0)  # ví dụ: "Smith et al. (2023)"
            claim = self._extract_claim_sentence(text, pos_start, pos_end)

            cit = InTextCitation(
                citation_id=self._make_id("APA"),
                marker=marker,
                claim_sentence=claim,
                page_number=None,
                matched_ref_id=None,
                confidence=1.0,
            )
            results.append(ParsedCitationInfo(
                citation=cit,
                apa_author_key=author_key,
                apa_year=year_str,
            ))

        # Sắp xếp theo vị trí xuất hiện (dựa trên citation_id tăng dần)
        return results

    def _extract_apa_author_year(self, part: str) -> Optional[Tuple[str, str]]:
        """
        Trích xuất (author_key, year) từ một APA citation đơn lẻ.

        Ví dụ:
            'Smith et al., 2023'   → ('Smith', '2023')
            'Smith & Jones, 2022a' → ('Smith', '2022a')
            'Vaswani, 2017'        → ('Vaswani', '2017')
        """
        # Tìm năm xuất bản
        year_match = re.search(r'((?:19|20)\d{2}[a-z]?)', part)
        if not year_match:
            return None

        year_str = year_match.group(1)
        author_part = part[:year_match.start()].strip().rstrip(',').strip()

        if not author_part:
            return None

        author_key = self._normalize_apa_author(author_part)
        if not author_key:
            return None

        return author_key, year_str

    def _normalize_apa_author(self, author_str: str) -> Optional[str]:
        """
        Chuẩn hóa phần tác giả thành key (họ tác giả đầu tiên) để matching.

        Ví dụ:
            'Smith et al.'       → 'Smith'
            'Smith & Jones'      → 'Smith'
            'Smith, Jones, & Lee'→ 'Smith'
            'van der Berg'       → 'van der Berg'
        """
        if not author_str:
            return None

        # Chuẩn hóa xuống dòng / khoảng trắng kép khi trích dẫn bị ngắt dòng trong PDF
        normalized = re.sub(r"\s+", " ", author_str).strip()
        # Loại bỏ "et al."
        cleaned = self.ET_AL_RE.sub('', normalized).strip().rstrip(',&').strip()

        # Lấy tác giả đầu tiên (trước & hoặc ,)
        first_author = re.split(r'\s*(?:&|\band\b|\bvà\b)\s*', cleaned, flags=re.IGNORECASE)[0].strip()
        # Tách tiếp nếu có dấu phẩy (nhưng giữ "van der Berg, Jones" → "van der Berg")
        first_author = re.split(r'\s*,\s*', first_author)[0].strip()

        if not first_author or not first_author[0].isupper():
            return None

        return first_author

    # =========================================================================
    # SENTENCE EXTRACTION
    # =========================================================================

    def _extract_claim_sentence(
        self, text: str, match_start: int, match_end: int
    ) -> str:
        """
        Trích xuất câu ngữ cảnh (claim sentence) chứa citation.

        Thuật toán:
        1. Từ vị trí citation, tìm ngược về phía trước đến boundary câu gần nhất.
        2. Tìm tiến về phía sau đến boundary câu gần nhất.
        3. Boundary câu: dấu chấm/hỏi/cảm thán + khoảng trắng (không phải viết tắt),
           hoặc xuống dòng kép (paragraph break).
        """
        text_len = len(text)

        # --- Tìm bắt đầu câu ---
        sent_start = 0
        i = match_start - 1
        while i >= 0:
            ch = text[i]

            # Paragraph break (2+ newlines)
            if ch == '\n' and i > 0 and text[i - 1] == '\n':
                sent_start = i + 1
                break

            # Dấu chấm câu + khoảng trắng phía sau
            if ch in '.!?' and i < match_start - 2:
                # Kiểm tra không phải viết tắt
                preceding_text = text[max(0, i - 12):i + 1]
                words = preceding_text.split()
                last_word = words[-1].rstrip('.!?') if words else ""

                if last_word not in self.ABBREVIATIONS:
                    # Kiểm tra có khoảng trắng hoặc newline phía sau dấu chấm
                    next_char_pos = i + 1
                    if next_char_pos < text_len and text[next_char_pos] in ' \n\t':
                        sent_start = next_char_pos + 1
                        break

            i -= 1

        # --- Tìm kết thúc câu ---
        sent_end = text_len
        i = match_end
        while i < text_len:
            ch = text[i]

            # Paragraph break
            if ch == '\n' and i + 1 < text_len and text[i + 1] == '\n':
                sent_end = i
                break

            # Dấu chấm câu
            if ch in '.!?':
                # Kiểm tra không phải viết tắt
                preceding_text = text[max(0, i - 12):i + 1]
                words = preceding_text.split()
                last_word = words[-1].rstrip('.!?') if words else ""

                if last_word not in self.ABBREVIATIONS:
                    sent_end = i + 1
                    break

            i += 1

        # Trích xuất và làm sạch
        claim = text[sent_start:sent_end].strip()

        # Giới hạn độ dài hợp lý (tránh claim quá dài)
        if len(claim) > 1000:
            # Cắt gần match_start
            local_start = max(0, match_start - sent_start - 300)
            local_end = min(len(claim), match_end - sent_start + 300)
            claim = claim[local_start:local_end].strip()

        # Chuẩn hóa khoảng trắng
        claim = re.sub(r'\s+', ' ', claim).strip()

        return claim

    # =========================================================================
    # STYLE DETECTION
    # =========================================================================

    def _detect_style(self, text: str) -> CitationStyle:
        """
        Nhận diện phong cách trích dẫn từ thân bài dựa trên số lượng marker.
        """
        # Đếm IEEE markers: [1], [2], [1, 3]
        ieee_count = len(self.IEEE_BRACKET_RE.findall(text))

        # Đếm APA markers: (Author, Year)
        apa_count = 0
        for m in self.PAREN_RE.finditer(text):
            if self.APA_VALIDATE_RE.search(m.group(1)):
                if not self.FALSE_POS_RE.match(m.group(1).strip()):
                    apa_count += 1
        # Cộng thêm narrative citations
        apa_count += len(self.APA_NARRATIVE_RE.findall(text))

        if ieee_count >= 3 and ieee_count > apa_count:
            return CitationStyle.IEEE
        elif apa_count >= 2:
            return CitationStyle.APA

        return CitationStyle.UNKNOWN

    # =========================================================================
    # UTILITY HELPERS
    # =========================================================================

    @staticmethod
    def _overlaps_any(
        start: int, end: int, spans: List[Tuple[int, int]]
    ) -> bool:
        """Kiểm tra [start, end) có trùng lặp với bất kỳ span nào không."""
        for s, e in spans:
            if start < e and end > s:
                return True
        return False
