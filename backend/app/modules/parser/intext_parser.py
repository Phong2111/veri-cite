"""
Module bóc tách In-text Citation trong thân bài.

Hỗ trợ đầy đủ các chuẩn phổ biến & biến thể thực tế:
- IEEE (Numbered): [1], [1, 2], [1-3], [4]-[6], [1, 3-5, 7]
- Vancouver / Numbered Parenthetical (khi bật allow_paren_numeric): (1), (2, 3), (4-6)
- APA 7 / Harvard / AAAI / Tiếng Việt (Author-Date):
  + Parenthetical: (Smith, 2023), (Smith 2020: 815), (Smith, 2023a, 2023b),
    (Miller and Chen 2019, Garcia 2021), (Smith & Jones, 2023; Lee, 2022)
  + Narrative: Smith (2023), Smith (2023a, 2023b), van der Berg and de la Cruz (2020),
    Kahneman, Sibony, and Sunstein (2021), Theo Nguyễn Văn An (2022)
- Hỗn hợp (Mixed APA + IEEE trong cùng một tài liệu).
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Set

from backend.app.modules.parser.unicode_patterns import (
    LATIN_ALPHA_CHARS,
    LATIN_LOWER_CHARS,
    LATIN_UPPER_CHARS,
    LOWERCASE_PARTICLE_RE_STR,
    normalize_academic_text,
)
from backend.app.schemas.citation import CitationStyle, InTextCitation


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class ParsedCitationInfo:
    """
    Kết quả parse kèm metadata bổ sung, dùng cho CitationMapper.
    """
    citation: InTextCitation
    ieee_ref_number: Optional[int] = None
    apa_author_key: Optional[str] = None
    apa_year: Optional[str] = None
    apa_coauthors: List[str] = field(default_factory=list)


# =============================================================================
# MAIN PARSER CLASS
# =============================================================================

class InTextParser:
    """
    Bóc tách tất cả in-text citation từ thân bài tiểu luận/bài báo.
    """

    # --- IEEE ---
    IEEE_ADJACENT_RANGE_RE = re.compile(
        r'\[([1-9]\d*)\]\s*[-–]\s*\[([1-9]\d*)\]'
    )

    IEEE_BRACKET_RE = re.compile(
        r'\[(([1-9]\d*)(?:\s*[,;\s]\s*[1-9]\d*|\s*[-–]\s*[1-9]\d*)*)\]'
    )

    IEEE_RANGE_RE = re.compile(r'([1-9]\d*)\s*[-–]\s*([1-9]\d*)')
    IEEE_SINGLE_NUM_RE = re.compile(r'([1-9]\d*)')

    # Ngữ cảnh toán học/kỹ thuật trước [N] không phải trích dẫn
    _TECH_BRACKET_CTX_RE = re.compile(
        r"(?:shape|size|dim(?:ension)?s?|matrix|tensor|array|vector|interval|range|"
        r"batch\s+size|stride|kernel|padding|ngoài|miền|khoảng|đoạn)\s*(?:of\s+|is\s+|=\s*|in\s+)?$"
        r"|[∈=]\s*$",
        re.IGNORECASE,
    )

    # --- Vancouver Parenthetical Numeric (1), (2, 3), (4-6) ---
    PAREN_NUM_RE = re.compile(
        r'\(([1-9]\d*(?:\s*[,;]\s*[1-9]\d*|\s*[-–]\s*[1-9]\d*)*)\)'
    )
    _PAREN_NUM_CTX_RE = re.compile(
        r"(?:Eq|Eqn|Equation|Fig|Figs|Figure|Table|Sec|Section|Step|Ch|Chapter|Part|"
        r"Appendix|Bảng|Hình|Mục|Điều)\.?\s*$",
        re.IGNORECASE,
    )

    # --- APA Parenthetical ---
    PAREN_RE = re.compile(r'\(([^()]{4,450})\)')

    APA_VALIDATE_RE = re.compile(
        rf"(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+"
        r".*?"
        r"(?:19|20)\d{2}",
        re.DOTALL,
    )

    # --- APA Narrative ---
    _PARTICLE_OPT = LOWERCASE_PARTICLE_RE_STR
    _NAME_WORD = rf"[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]*"
    _PERSON_NAME = rf"(?:{_PARTICLE_OPT}{_NAME_WORD}(?:\s+(?:van|von|de|del|der|den|da|di|la|le|{_NAME_WORD})){{0,4}})"
    APA_NARRATIVE_RE = re.compile(
        r"(?i:\b(?:Theo|Như|Xem|Tại)\s+)?"
        rf"({_PERSON_NAME}"
        r"(?:"
        r"\s+(?:et\s+al\.?|và\s+cs\.?|và\s+cộng\s+sự|cùng\s+cs\.?)"
        rf"|(?:,\s*{_PERSON_NAME})*\s*,?\s+(?:and|\&|và)\s+{_PERSON_NAME}"
        r")?"
        r")\s+"
        r"\(\s*((?:19|20)\d{2}[a-z]?(?:\s*,\s*(?:19|20)\d{2}[a-z]?)*)\s*\)"
    )

    # --- Filters ---
    FALSE_POS_RE = re.compile(
        r"^(?:"
        r"\d+(?:\.\d+)?[%°]"
        r"|[ivxlcdm]+$"
        r"|(?:Fig|Figs|Table|Eq|Eqn|Sec|Ch|Appendix"
        r"|Python|Java|PyTorch|TensorFlow|Node|Version|Release|ISO|RFC"
        r"|Conference\s+Proceedings|Proceedings|Workshop"
        r"|Bảng|Hình|Sơ\s+đồ|Biểu\s+đồ|Chương|Mục|Phần|Điều|Khoản|Phụ\s+lục"
        r"|Nghị\s+định|Quyết\s+định|Thông\s+tư|Luật|Bộ\s+luật|Hiến\s+pháp|Chiến\s+lược)\b"
        r"|pp?\.\s*\d+"
        r"|\d+\s*(?:ms|sec|min|hr|Hz|KB|MB|GB|TB)\b"
        r"|n\s*=\s*\d+"
        r"|[Rr]\s*[²=]"
        r"|[α-ωΑ-Ω]\s*[=<>]"
        r")",
        re.IGNORECASE,
    )

    _NON_CIT_CONTENT_RE = re.compile(
        r"(?:\b(?:released|updated)\b\s+(?:19|20)\d{2}"
        r"|\bVersion\s+\d"
        r"|\bISO\s+\d+"
        r"|arXiv:\d{4}\.\d{4,5}\s*\["
        r"|^\d{4}\s*$)",
        re.IGNORECASE,
    )

    _NON_AUTHOR_PHRASE_RE = re.compile(
        r"^(?:Luật|Bộ\s+luật|Nghị\s+định|Quyết\s+định|Thông\s+tư|Hiến\s+pháp|"
        r"Chiến\s+lược|Quy\s+chuẩn|Tiêu\s+chuẩn|Section|Chapter|Table|Figure|"
        r"Version|ISO|Python|Conference|Proceedings|Workshop)\b"
        r"|/\d{4}/|\b(?:NĐ-CP|QĐ-TTg|TT-BTC)\b",
        re.IGNORECASE,
    )

    _DISCOURSE_ADVERB_PREFIX_RE = re.compile(
        r"^(?:Indeed|Meanwhile|However|Additionally|Moreover|Furthermore|Therefore|"
        r"Specifically|Notably|Similarly|Conversely|Importantly|Finally|Instead|Overall|"
        r"First|Second|Third|Also|Thus|Hence|Yet|Still|Besides|"
        r"Ngoài\s+ra|Tuy\s+nhiên|Bên\s+cạnh\s+đó|Hơn\s+nữa|Đồng\s+thời|Tóm\s+lại),\s+",
        re.IGNORECASE,
    )

    APA_PREFIX_RE = re.compile(
        r"^(?:e\.g\.,?\s*|i\.e\.,?\s*|see\s+also\s+|see\s+|cf\.\s*|also\s+"
        r"|as\s+cited\s+in\s+|ví\s+dụ:?\s*|xem\s+thêm\s+|xem\s+|theo\s+)",
        re.IGNORECASE,
    )

    ET_AL_RE = re.compile(r"\s*(?:\bet\s+al\.?|\bvà\s+cs\.?|\bvà\s+cộng\s+sự|\bcùng\s+cs\.?)\s*", re.IGNORECASE)

    NON_AUTHOR_WORDS = frozenset({
        'Table', 'Figure', 'Fig', 'Equation', 'Eq', 'Section', 'Sec',
        'Chapter', 'Ch', 'Appendix', 'Step', 'Phase', 'Part', 'Version',
        'Type', 'Model', 'Method', 'Algorithm', 'Experiment', 'Study',
        'Note', 'Example', 'Case', 'Group', 'Sample', 'Set', 'Level',
        'Volume', 'Issue', 'Page', 'Item', 'Class', 'Category', 'Ref',
        'About', 'After', 'Before', 'Between', 'During', 'Since', 'Until',
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December',
        'Python', 'ISO', 'Conference', 'Proceedings', 'Workshop', 'Release',
        'Dataset', 'Benchmark', 'Framework', 'System',
        # Vietnamese structural / legal / non-author words
        'Bảng', 'Hình', 'Sơ', 'Biểu', 'Chương', 'Mục', 'Phần', 'Điều', 'Khoản',
        'Nghị', 'Quyết', 'Thông', 'Luật', 'Hiến', 'Phụ', 'Theo', 'Xem', 'Ví',
        'Nguồn', 'Ghi', 'Tác', 'Nghiên', 'Kết', 'Tháng', 'Năm', 'Quý',
        'Việt', 'Hà', 'Sài', 'Đà', 'Cần', 'Chiến', 'NĐ-CP', 'QĐ-TTg', 'TT-BTC',
    })
    _NON_AUTHOR_WORDS_LOWER = frozenset(w.casefold() for w in NON_AUTHOR_WORDS)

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
        allow_paren_numeric: bool = False,
        allow_mixed: bool = False,
    ) -> List[ParsedCitationInfo]:
        """
        Bóc tách tất cả in-text citations từ thân bài.
        """
        if not body_text or not body_text.strip():
            return []

        self._counter = 0
        # Chuẩn hóa LaTeX spacing diacritics & từ bị bẻ dòng bằng dấu gạch nối (giữ nguyên \n bình thường)
        scan_text = normalize_academic_text(body_text, join_hyphens=True)

        if allow_mixed:
            return self._parse_mixed(scan_text, allow_paren_numeric=allow_paren_numeric)

        if style == CitationStyle.UNKNOWN:
            style = self._detect_style(scan_text)

        if style == CitationStyle.IEEE:
            ieee_res = self._parse_ieee(scan_text)
            if allow_paren_numeric and not ieee_res:
                return self._parse_paren_numeric(scan_text)
            if allow_paren_numeric:
                paren_res = self._parse_paren_numeric(scan_text)
                if paren_res:
                    ieee_res.extend(paren_res)
            return ieee_res
        elif style == CitationStyle.APA:
            return self._parse_apa(scan_text)
        else:
            ieee_results = self._parse_ieee(scan_text)
            self._counter = 0
            apa_results = self._parse_apa(scan_text)
            if ieee_results and apa_results:
                return self._parse_mixed(scan_text, allow_paren_numeric=allow_paren_numeric)
            if allow_paren_numeric and not ieee_results and not apa_results:
                return self._parse_paren_numeric(scan_text)
            return ieee_results if len(ieee_results) >= len(apa_results) else apa_results

    def _parse_mixed(self, text: str, allow_paren_numeric: bool = False) -> List[ParsedCitationInfo]:
        """Extract both APA author-date and IEEE/numeric citations in mixed-style documents."""
        results: List[Tuple[int, ParsedCitationInfo]] = []
        apa_res, apa_spans = self._parse_apa_with_spans(text)
        for pos, item in apa_res:
            results.append((pos, item))

        ieee_res, ieee_spans = self._parse_ieee_with_spans(text)
        for pos, item in ieee_res:
            if not self._overlaps_any(pos, pos + len(item.citation.marker), apa_spans):
                results.append((pos, item))

        if allow_paren_numeric:
            for pos, item in self._parse_paren_numeric_with_spans(text):
                if not self._overlaps_any(pos, pos + len(item.citation.marker), apa_spans + ieee_spans):
                    results.append((pos, item))

        results.sort(key=lambda x: x[0])
        return [item for _, item in results]

    # =========================================================================
    # IEEE & NUMBERED PARSERS
    # =========================================================================

    def _parse_ieee(self, text: str) -> List[ParsedCitationInfo]:
        items, _spans = self._parse_ieee_with_spans(text)
        return [item for _, item in items]

    def _parse_ieee_with_spans(self, text: str) -> Tuple[List[Tuple[int, ParsedCitationInfo]], List[Tuple[int, int]]]:
        """Bóc tách trích dẫn dạng IEEE: [1], [1, 2], [1-3], [4]-[6], [1, 3-5, 7]."""
        results: List[Tuple[int, ParsedCitationInfo]] = []
        processed_spans: List[Tuple[int, int]] = []

        # 1. Xử lý dải ngoặc vuông nối tiếp nhau: [4]-[6] hoặc [4]–[6]
        for match in self.IEEE_ADJACENT_RANGE_RE.finditer(text):
            lo, hi = int(match.group(1)), int(match.group(2))
            pos_start, pos_end = match.start(), match.end()
            if 0 < hi - lo <= 50 and hi <= 500:
                marker = match.group(0)
                claim = self._extract_claim_sentence(text, pos_start, pos_end)
                for num in range(lo, hi + 1):
                    cit = InTextCitation(
                        citation_id=self._make_id("IEEE"),
                        marker=marker,
                        claim_sentence=claim,
                        page_number=None,
                        matched_ref_id=str(num),
                        confidence=1.0,
                    )
                    results.append((pos_start, ParsedCitationInfo(citation=cit, ieee_ref_number=num)))
                processed_spans.append((pos_start, pos_end))

        # 2. Xử lý các ngoặc vuông chuẩn: [1], [2, 3], [1-3]
        for match in self.IEEE_BRACKET_RE.finditer(text):
            pos_start, pos_end = match.start(), match.end()
            if self._overlaps_any(pos_start, pos_end, processed_spans):
                continue

            content = match.group(1).strip()
            marker = match.group(0)

            # Lọc ma trận/mảng 2 chiều lồng ngoặc vuông (vd: [[12, 2, 1], [2, 26, 2], [0, 0, 30]])
            raw_tokens = [int(t) for t in self.IEEE_SINGLE_NUM_RE.findall(content)]
            if len(raw_tokens) >= 2:
                line_start = text.rfind("\n", 0, pos_start) + 1
                prefix_on_line = text[line_start:pos_start]
                if prefix_on_line.count("[") > prefix_on_line.count("]"):
                    continue
                # Trích dẫn IEEE không bao giờ lặp lại cùng 1 số trong cùng dấu ngoặc (vd: [2, 26, 2])
                if not re.search(r"[-–]", content) and len(raw_tokens) != len(set(raw_tokens)):
                    continue
                # Khoảng giá trị số học (vd: trong [1,200])
                if (
                    len(raw_tokens) == 2
                    and not re.search(r"[-–]", content)
                    and raw_tokens[1] - raw_tokens[0] >= 50
                    and re.search(r"(?:trong|in)\s*$", text[max(0, pos_start - 15):pos_start], re.IGNORECASE)
                ):
                    continue

            numbers = self._expand_ieee_content(content)
            if not numbers or max(numbers) > 500:
                continue

            # Lọc tensor shape [16, 32] hoặc batch size [64] theo ngữ cảnh đứng ngay trước
            ctx_before = text[max(0, pos_start - 40):pos_start]
            if self._TECH_BRACKET_CTX_RE.search(ctx_before):
                continue

            claim = self._extract_claim_sentence(text, pos_start, pos_end)
            for num in numbers:
                cit = InTextCitation(
                    citation_id=self._make_id("IEEE"),
                    marker=marker,
                    claim_sentence=claim,
                    page_number=None,
                    matched_ref_id=str(num),
                    confidence=1.0,
                )
                results.append((pos_start, ParsedCitationInfo(citation=cit, ieee_ref_number=num)))
            processed_spans.append((pos_start, pos_end))

        results.sort(key=lambda x: x[0])
        return results, processed_spans

    def _parse_paren_numeric(self, text: str) -> List[ParsedCitationInfo]:
        return [item for _, item in self._parse_paren_numeric_with_spans(text)]

    def _parse_paren_numeric_with_spans(self, text: str) -> List[Tuple[int, ParsedCitationInfo]]:
        """Parse parenthetical numeric citations like (1), (2, 3), (4-6) for Vancouver essays."""
        results: List[Tuple[int, ParsedCitationInfo]] = []
        for match in self.PAREN_NUM_RE.finditer(text):
            pos_start, pos_end = match.start(), match.end()
            ctx_before = text[max(0, pos_start - 20):pos_start]
            if self._PAREN_NUM_CTX_RE.search(ctx_before):
                continue

            content = match.group(1).strip()
            numbers = self._expand_ieee_content(content)
            if not numbers or max(numbers) > 250:
                continue

            marker = match.group(0)
            claim = self._extract_claim_sentence(text, pos_start, pos_end)
            for num in numbers:
                cit = InTextCitation(
                    citation_id=self._make_id("IEEE"),
                    marker=marker,
                    claim_sentence=claim,
                    page_number=None,
                    matched_ref_id=str(num),
                    confidence=1.0,
                )
                results.append((pos_start, ParsedCitationInfo(citation=cit, ieee_ref_number=num)))
        return results

    def _expand_ieee_content(self, content: str) -> List[int]:
        """Mở rộng nội dung ngoặc vuông IEEE thành danh sách số nguyên."""
        nums: Set[int] = set()
        remaining = content
        for m in self.IEEE_RANGE_RE.finditer(content):
            lo, hi = int(m.group(1)), int(m.group(2))
            if 0 < hi - lo <= 50:
                for n in range(lo, hi + 1):
                    nums.add(n)
            remaining = remaining.replace(m.group(0), ' ', 1)

        for m in self.IEEE_SINGLE_NUM_RE.finditer(remaining):
            nums.add(int(m.group(1)))

        return sorted(nums)

    # =========================================================================
    # APA / HARVARD / AUTHOR-DATE PARSER
    # =========================================================================

    def _parse_apa(self, text: str) -> List[ParsedCitationInfo]:
        items, _spans = self._parse_apa_with_spans(text)
        return [item for _, item in items]

    def _parse_apa_with_spans(self, text: str) -> Tuple[List[Tuple[int, ParsedCitationInfo]], List[Tuple[int, int]]]:
        """Bóc tách trích dẫn dạng Author-Date (Parenthetical & Narrative)."""
        results: List[Tuple[int, ParsedCitationInfo]] = []
        processed_spans: List[Tuple[int, int]] = []

        # --- Dạng 1: Parenthetical ---
        for match in self.PAREN_RE.finditer(text):
            content = match.group(1).strip()
            marker = match.group(0)
            pos_start, pos_end = match.start(), match.end()

            if not self.APA_VALIDATE_RE.search(content):
                continue

            # Loại bỏ prefix TRƯỚC khi chạy FALSE_POS_RE (bắt được '(see Figure 2, 2021)', '(xem Bảng 2, 2022)')
            clean_content = self.APA_PREFIX_RE.sub('', content).strip()
            if self.FALSE_POS_RE.match(clean_content) or self._NON_CIT_CONTENT_RE.search(clean_content):
                continue

            # Tách theo dấu chấm phẩy (;) trước, sau đó tách dấu phẩy giữa 2 citation (e.g. 'Miller 2019, Garcia 2021')
            semi_parts = re.split(r'\s*;\s*', clean_content)
            sub_parts: List[str] = []
            for sp in semi_parts:
                sp = sp.strip()
                if not sp:
                    continue
                comma_cits = re.split(
                    rf"(?:(?<=(?:19|20)\d{{2}})|(?<=(?:19|20)\d{{2}}[a-z]))\s*,\s*(?=(?:{self._PARTICLE_OPT})[{LATIN_UPPER_CHARS}])",
                    sp,
                )
                sub_parts.extend(c.strip() for c in comma_cits if c.strip())

            claim = self._extract_claim_sentence(text, pos_start, pos_end)

            parsed_any = False
            for part in sub_parts:
                extracted = self._extract_apa_author_years(part)
                if not extracted:
                    continue
                author_key, years, coauthors = extracted
                if self._is_non_author(author_key):
                    continue

                parsed_any = True
                for yr_str in years:
                    cit = InTextCitation(
                        citation_id=self._make_id("APA"),
                        marker=marker,
                        claim_sentence=claim,
                        page_number=None,
                        matched_ref_id=None,
                        confidence=1.0,
                    )
                    results.append((
                        pos_start,
                        ParsedCitationInfo(
                            citation=cit,
                            apa_author_key=author_key,
                            apa_year=yr_str,
                            apa_coauthors=coauthors,
                        ),
                    ))

            if parsed_any:
                processed_spans.append((pos_start, pos_end))

        # --- Dạng 2: Narrative (tác giả NGOÀI ngoặc, năm TRONG ngoặc) ---
        for match in self.APA_NARRATIVE_RE.finditer(text):
            author_part = match.group(1).strip()
            years_raw = match.group(2).strip()
            pos_start, pos_end = match.start(), match.end()

            if self._overlaps_any(pos_start, pos_end, processed_spans):
                continue

            # Strip leading discourse adverb clause ("Indeed, ...", "Meanwhile, ...") cleanly
            adv_m = self._DISCOURSE_ADVERB_PREFIX_RE.match(author_part)
            marker = match.group(0)
            if adv_m:
                author_part = author_part[adv_m.end():].strip()
                marker = marker[adv_m.end():].strip()
                pos_start += adv_m.end()

            if self._NON_AUTHOR_PHRASE_RE.search(author_part):
                continue

            author_key = self._normalize_apa_author(author_part)
            if not author_key or self._is_non_author(author_key):
                continue

            coauthors = self._extract_coauthors(author_part, author_key)
            years = [y.strip() for y in re.findall(r"(?:19|20)\d{2}[a-z]?", years_raw)]
            if not years:
                continue

            claim = self._extract_claim_sentence(text, pos_start, pos_end)

            for yr_str in years:
                cit = InTextCitation(
                    citation_id=self._make_id("APA"),
                    marker=marker,
                    claim_sentence=claim,
                    page_number=None,
                    matched_ref_id=None,
                    confidence=1.0,
                )
                results.append((
                    pos_start,
                    ParsedCitationInfo(
                        citation=cit,
                        apa_author_key=author_key,
                        apa_year=yr_str,
                        apa_coauthors=coauthors,
                    ),
                ))
            processed_spans.append((pos_start, pos_end))

        results.sort(key=lambda x: x[0])
        return results, processed_spans

    def _is_non_author(self, author_key: str) -> bool:
        if not author_key:
            return True
        if self._NON_AUTHOR_PHRASE_RE.search(author_key):
            return True
        first_word = author_key.split()[0]
        if first_word in self.NON_AUTHOR_WORDS or first_word.casefold() in self._NON_AUTHOR_WORDS_LOWER:
            return True
        return False

    def _extract_apa_author_year(self, part: str) -> Optional[Tuple[str, str]]:
        res = self._extract_apa_author_years(part)
        if not res:
            return None
        author_key, years, _ = res
        return author_key, years[0]

    def _extract_apa_author_years(self, part: str) -> Optional[Tuple[str, List[str], List[str]]]:
        """Trích xuất (author_key, [years], coauthors) từ một APA/Harvard citation đơn lẻ."""
        clean_part = re.sub(r":\s*\d+(?:[-–]\d+)?\s*$", "", part.strip())
        clean_part = re.sub(r",?\s*(?:pp?|tr)\.\s*\d+(?:[-–]\d+)?\s*$", "", clean_part, flags=re.IGNORECASE)

        years = re.findall(r'((?:19|20)\d{2}[a-z]?)', clean_part)
        if not years:
            return None

        first_year_m = re.search(r'((?:19|20)\d{2}[a-z]?)', clean_part)
        if not first_year_m:
            return None

        author_part = clean_part[:first_year_m.start()].strip().rstrip(',').strip()
        if not author_part or self._NON_AUTHOR_PHRASE_RE.search(author_part):
            return None

        author_key = self._normalize_apa_author(author_part)
        if not author_key:
            return None

        coauthors = self._extract_coauthors(author_part, author_key)
        return author_key, years, coauthors

    def _normalize_apa_author(self, author_str: str) -> Optional[str]:
        """Chuẩn hóa phần tác giả thành key (họ tác giả đầu tiên) để matching."""
        if not author_str:
            return None

        normalized = re.sub(r"\s+", " ", author_str).strip()
        cleaned = self.ET_AL_RE.sub('', normalized).strip().rstrip(',&').strip()

        first_author = re.split(r'\s*(?:&|\band\b|\bvà\b)\s*', cleaned, flags=re.IGNORECASE)[0].strip()
        first_author = re.split(r'\s*,\s*', first_author)[0].strip()
        if not first_author:
            return None

        # Cho phép lowercase particle ('van der Berg', 'da Silva', 'de la Cruz') nếu sau đó có chữ viết hoa
        if first_author[0].isupper():
            return first_author
        if re.match(rf"^(?:{self._PARTICLE_OPT})[{LATIN_UPPER_CHARS}]", first_author):
            return first_author
        return None

    def _extract_coauthors(self, author_str: str, first_author: str) -> List[str]:
        """Extract remaining co-author tokens/surnames for same-surname disambiguation."""
        normalized = re.sub(r"\s+", " ", author_str).strip()
        cleaned = self.ET_AL_RE.sub("", normalized).strip().rstrip(",&").strip()
        chunks = re.split(r"\s*(?:,|&|\band\b|\bvà\b)\s*", cleaned, flags=re.IGNORECASE)
        coauthors: List[str] = []
        first_low = first_author.casefold()
        for ch in chunks:
            tok = ch.strip()
            if tok and tok.casefold() != first_low and len(tok) >= 2:
                coauthors.append(tok)
        return coauthors

    # =========================================================================
    # SENTENCE EXTRACTION
    # =========================================================================

    def _extract_claim_sentence(self, text: str, match_start: int, match_end: int) -> str:
        """Trích xuất câu ngữ cảnh (claim sentence) chứa citation."""
        text_len = len(text)

        sent_start = 0
        i = match_start - 1
        while i >= 0:
            ch = text[i]
            if ch == '\n' and i > 0 and text[i - 1] == '\n':
                sent_start = i + 1
                break
            if ch in '.!?' and i < match_start - 2:
                preceding_text = text[max(0, i - 12):i + 1]
                words = preceding_text.split()
                last_word = words[-1].rstrip('.!?') if words else ""
                if last_word not in self.ABBREVIATIONS:
                    next_char_pos = i + 1
                    if next_char_pos < text_len and text[next_char_pos] in ' \n\t':
                        sent_start = next_char_pos + 1
                        break
            i -= 1

        sent_end = text_len
        i = match_end
        while i < text_len:
            ch = text[i]
            if ch == '\n' and i + 1 < text_len and text[i + 1] == '\n':
                sent_end = i
                break
            if ch in '.!?':
                preceding_text = text[max(0, i - 12):i + 1]
                words = preceding_text.split()
                last_word = words[-1].rstrip('.!?') if words else ""
                if last_word not in self.ABBREVIATIONS:
                    sent_end = i + 1
                    break
            i += 1

        claim = text[sent_start:sent_end].strip()
        if len(claim) > 1000:
            local_start = max(0, match_start - sent_start - 300)
            local_end = min(len(claim), match_end - sent_start + 300)
            claim = claim[local_start:local_end].strip()

        return re.sub(r'\s+', ' ', claim).strip()

    # =========================================================================
    # STYLE DETECTION
    # =========================================================================

    def _detect_style(self, text: str) -> CitationStyle:
        """Nhận diện phong cách trích dẫn từ thân bài dựa trên số lượng marker."""
        ieee_count = len(self.IEEE_BRACKET_RE.findall(text))

        apa_count = 0
        for m in self.PAREN_RE.finditer(text):
            clean = self.APA_PREFIX_RE.sub('', m.group(1).strip()).strip()
            if self.APA_VALIDATE_RE.search(clean) and not self.FALSE_POS_RE.match(clean):
                apa_count += 1
        apa_count += len(self.APA_NARRATIVE_RE.findall(text))

        if ieee_count >= 3 and ieee_count > apa_count:
            return CitationStyle.IEEE
        elif apa_count >= 2:
            return CitationStyle.APA

        return CitationStyle.UNKNOWN

    @staticmethod
    def _overlaps_any(start: int, end: int, spans: List[Tuple[int, int]]) -> bool:
        for s, e in spans:
            if start < e and end > s:
                return True
        return False
