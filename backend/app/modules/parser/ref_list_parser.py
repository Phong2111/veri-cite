import re
from typing import List, Optional, Tuple, Dict, Any

from backend.app.modules.parser.unicode_patterns import (
    APA_AUTHOR_LINE_START_RE,
    APA_ENTRY_START_RE,
    APA_REF_LINE_MARKER_RE,
    APA_TITLE_VENUE_SPLIT_RE,
    DOT_NUMBERED_START_RE,
    LATIN_ALPHA_CHARS,
    LATIN_UPPER_CHARS,
    is_ref_subgroup_header,
)
from backend.app.schemas.citation import CitationStyle, ReferenceEntry


class ReferenceListParser:
    """
    Parser bóc tách danh mục tài liệu tham khảo (References / Bibliography).
    - Hỗ trợ chuẩn APA 7 (Author-Date) và IEEE (Numbered [1], [2]...).
    - Tự động phân đoạn (segmentation) từng entry bất chấp việc gãy dòng (line-wrapping) trong PDF.
    - Bóc tách có cấu trúc: ref_id, authors, year, title, venue, volume, issue, pages, doi, url.
    - Fallback parser linh hoạt khi trích dẫn không tuân thủ hoàn toàn 100% cú pháp.
    """

    # Regex nhận diện DOI chuẩn
    DOI_REGEX = re.compile(
        r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*|https?://doi\.org/)?(10\.\d{4,9}/[^\s\"<>]+)",
        re.IGNORECASE
    )

    # Regex nhận diện arXiv DOI hoặc ID
    ARXIV_REGEX = re.compile(
        r"(?:https?://arxiv\.org/(?:abs|pdf)/|arXiv:\s*)(\d{4}\.\d{4,5}(?:v\d+)?)",
        re.IGNORECASE
    )

    # Regex nhận diện URL thông thường
    URL_REGEX = re.compile(
        r"(https?://[^\s\"<>]+)",
        re.IGNORECASE
    )

    # IEEE: Bắt đầu bằng [1], [2]...
    IEEE_START_REGEX = re.compile(r"^\s*\[(\d+)\]")
    DOT_NUMBERED_REGEX = DOT_NUMBERED_START_RE

    # APA 7: Thường bắt đầu bằng Tên tác giả (hỗ trợ cả prefix số '1. ') và (Năm)
    APA_START_REGEX = APA_ENTRY_START_RE

    # Natbib / ACL / NeurIPS / AAAI: "Author1, Author2. 2020. Title..."
    _NATBIB_YEAR_RE = re.compile(
        rf"^([{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\;\'\-&]{{2,220}}?)\.\s+((?:19|20)\d{{2}}[a-z]?)\.\s+(.*)$"
    )
    # AAAI format without dot before year: "Caselli, T.; and Vossen, P. 2017. Title..." or "Author1 and Author2. 2025. Title..."
    _AAAI_YEAR_RE = re.compile(
        rf"^([{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\;\'\-&]{{2,220}}?)\s+((?:19|20)\d{{2}}[a-z]?)\.\s+(.*)$"
    )
    # Trailing year format: "Antony, M. V. Is 'consciousness' ambiguous? Journal, 8(2):19-44, 2001."
    _TRAILING_YEAR_RE = re.compile(r"(?:,\s*|\s+\()((?:19|20)\d{2}[a-z]?)\)?\.?\s*$")

    def parse_references(
        self,
        raw_text: str,
        expected_style: Optional[CitationStyle] = None
    ) -> List[ReferenceEntry]:
        """
        Nhận vào toàn bộ chuỗi văn bản của mục References và trả về danh sách các ReferenceEntry đã bóc tách.
        """
        if not raw_text or not raw_text.strip():
            return []

        # 1. Xác định Style chủ đạo nếu chưa được chỉ định rõ
        detected_style = expected_style or self.detect_style(raw_text)

        # 2. Phân đoạn danh mục thành danh sách các chuỗi raw citation riêng biệt
        raw_entries = self.segment_entries(raw_text, detected_style)

        # 3. Bóc tách chi tiết từng entry và bảo đảm ref_id duy nhất (tránh đè dict khi trùng họ + năm như 'Nguyễn2023')
        parsed_entries: List[ReferenceEntry] = []
        used_ids: set[str] = set()
        for idx, (ref_id, entry_str) in enumerate(raw_entries, start=1):
            entry = self.parse_single_entry(
                raw_text=entry_str,
                fallback_id=ref_id or str(idx),
                style=detected_style
            )
            base_id = entry.ref_id or str(idx)
            candidate_id = base_id
            suffix = 2
            while candidate_id in used_ids:
                candidate_id = f"{base_id}_{suffix}"
                suffix += 1
            entry.ref_id = candidate_id
            used_ids.add(candidate_id)
            parsed_entries.append(entry)

        return parsed_entries

    def detect_style(self, text: str) -> CitationStyle:
        """
        Phân tích văn bản để nhận diện chuẩn trích dẫn: IEEE vs APA 7.
        """
        ieee_count = len(re.findall(r"(?:^|\n)\s*\[\d+\]", text))
        dot_num_count = sum(
            1 for ln in text.splitlines() if self.DOT_NUMBERED_REGEX.match(ln.strip())
        )
        apa_count = len(APA_REF_LINE_MARKER_RE.findall(text))
        natbib_year_count = len(re.findall(r"(?:^|\n).{10,180}?\.\s+(?:19|20)\d{2}[a-z]?\.\s+", text))

        if ieee_count >= 2 and ieee_count >= apa_count:
            return CitationStyle.IEEE
        if dot_num_count >= 2 and (apa_count == 0 or re.search(r":\s+[A-Z\"]", text)):
            return CitationStyle.IEEE
        if apa_count >= 2 or natbib_year_count >= 2:
            return CitationStyle.APA

        # Kiểm tra thêm mẫu IEEE không có newline (inline)
        if len(re.findall(r"\[\d+\]", text)) >= 3:
            return CitationStyle.IEEE

        return CitationStyle.UNKNOWN

    def segment_entries(
        self,
        raw_text: str,
        style: CitationStyle
    ) -> List[Tuple[Optional[str], str]]:
        """
        Tách khối văn bản References thành danh sách các cặp (ref_id, raw_citation_text).
        Giải quyết vấn đề xuống dòng tự do trong văn bản trích xuất từ PDF.
        """
        cleaned_text = self._preprocess_text(raw_text)
        lines = [ln for ln in cleaned_text.splitlines() if not is_ref_subgroup_header(ln)]

        if self._has_numbered_markers(lines):
            return self._segment_numbered(lines, self.IEEE_START_REGEX)
        if self._has_dot_numbered_markers(lines):
            return self._segment_numbered(lines, self.DOT_NUMBERED_REGEX)
        if style == CitationStyle.APA:
            return self._segment_apa(lines)

        if style == CitationStyle.UNKNOWN:
            # Kiểm tra xem có phải các mục tách bởi dòng trống trong APA/Natbib không (dòng 1 có năm, dòng 2 kết thúc bằng năm)
            if any(self._NATBIB_YEAR_RE.match(ln.strip()) or self._AAAI_YEAR_RE.match(ln.strip()) for ln in lines):
                return self._segment_apa(lines)
            if any(self._TRAILING_YEAR_RE.search(ln.strip()) for ln in lines):
                return self._segment_fallback(lines)

        ieee_res = self._segment_numbered(lines, self.IEEE_START_REGEX)
        if len(ieee_res) >= 2:
            return ieee_res
        apa_res = self._segment_apa(lines)
        if len(apa_res) >= 2:
            return apa_res
        return self._segment_fallback(lines)

    def parse_single_entry(
        self,
        raw_text: str,
        fallback_id: str,
        style: CitationStyle = CitationStyle.UNKNOWN
    ) -> ReferenceEntry:
        """
        Bóc tách một dòng/chuỗi trích dẫn đơn lẻ thành các trường có cấu trúc.
        """
        raw_clean = " ".join(raw_text.split()).strip()

        # Trích xuất DOI & URL trước
        doi, url = self._extract_doi_and_url(raw_clean)

        # Chọn thuật toán bóc tách phù hợp với Style & cấu trúc dòng
        if self.IEEE_START_REGEX.match(raw_clean) or (
            style == CitationStyle.IEEE and not self.APA_START_REGEX.match(raw_clean)
        ):
            entry = self._parse_ieee(raw_clean, fallback_id, doi, url)
        elif (
            style == CitationStyle.APA
            or self.APA_START_REGEX.match(raw_clean)
            or self._NATBIB_YEAR_RE.search(raw_clean)
            or self._AAAI_YEAR_RE.search(raw_clean)
            or self._TRAILING_YEAR_RE.search(self._strip_dois_and_urls(raw_clean))
        ):
            entry = self._parse_apa(raw_clean, fallback_id, doi, url)
        elif self.DOT_NUMBERED_REGEX.match(raw_clean):
            entry = self._parse_ieee(raw_clean, fallback_id, doi, url)
        else:
            entry = self._parse_generic(raw_clean, fallback_id, doi, url)

        return entry

    # =========================================================================
    # PHÂN ĐOẠN (SEGMENTATION)
    # =========================================================================

    def _segment_numbered(
        self,
        lines: List[str],
        pattern: re.Pattern,
    ) -> List[Tuple[Optional[str], str]]:
        """Segment bracketed [1] or dot-numbered 1. reference entries cleanly."""
        entries: List[Tuple[Optional[str], str]] = []
        current_id: Optional[str] = None
        current_lines: List[str] = []

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            match = pattern.match(stripped)
            if match:
                if current_lines:
                    entries.append((current_id, " ".join(current_lines)))
                current_id = match.group(1)
                current_lines = [stripped]
            elif current_lines:
                current_lines.append(stripped)

        if current_lines:
            entries.append((current_id, " ".join(current_lines)))

        return entries

    def _segment_ieee(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        return self._segment_numbered(lines, self.IEEE_START_REGEX)

    def _segment_apa(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        entries: List[Tuple[Optional[str], str]] = []
        current_lines: List[str] = []
        current_id: Optional[str] = None

        for line in lines:
            stripped = line.strip()
            if not stripped:
                # Blank line reliably separates bibliography entries in multi-page LaTeX/arXiv PDFs
                if current_lines:
                    entries.append((current_id, " ".join(current_lines)))
                    current_lines = []
                    current_id = None
                continue

            # Kiểm tra xem dòng có phải là điểm bắt đầu của một APA / Natbib / AAAI entry mới
            is_natbib_start = bool(self._NATBIB_YEAR_RE.match(stripped) or self._AAAI_YEAR_RE.match(stripped))
            is_new_entry = bool(
                self.APA_START_REGEX.match(stripped)
                or is_natbib_start
                or (current_lines and self._looks_like_apa_author_start(stripped))
            )

            if is_new_entry and current_lines:
                full_entry_str = " ".join(current_lines)
                entries.append((current_id, full_entry_str))
                current_lines = [stripped]
                current_id = self._guess_apa_id(stripped)
            else:
                if not current_lines:
                    current_id = self._guess_apa_id(stripped)
                current_lines.append(stripped)

        if current_lines:
            entries.append((current_id, " ".join(current_lines)))

        return entries

    def _segment_fallback(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        """Phân tách theo dòng trống hoặc dấu chấm cuối dòng."""
        entries: List[Tuple[Optional[str], str]] = []
        current_lines: List[str] = []

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if current_lines:
                    entries.append((str(len(entries) + 1), " ".join(current_lines)))
                    current_lines = []
                continue
            current_lines.append(stripped)

        if current_lines:
            entries.append((str(len(entries) + 1), " ".join(current_lines)))

        return entries

    def _has_numbered_markers(self, lines: List[str]) -> bool:
        count = sum(1 for line in lines if self.IEEE_START_REGEX.match(line.strip()))
        return count >= 2

    def _has_dot_numbered_markers(self, lines: List[str]) -> bool:
        non_empty = [line.strip() for line in lines if line.strip()]
        count = sum(1 for line in non_empty if self.DOT_NUMBERED_REGEX.match(line))
        if count < 2:
            return False
        # Require at least one dot-numbered marker near the top of References so numbered lists
        # in trailing sections/appendices cannot hijack an APA/Natbib bibliography.
        return any(self.DOT_NUMBERED_REGEX.match(line) for line in non_empty[:5])

    def _looks_like_apa_author_start(self, line: str) -> bool:
        # Nhận diện dòng bắt đầu tác giả APA (Unicode): "Lastname, A. B." hoặc "Firstname Lastname, ..."
        return bool(
            APA_AUTHOR_LINE_START_RE.match(line)
            or re.match(rf"^[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+,\s+[{LATIN_UPPER_CHARS}]\.", line)
        )

    def _guess_apa_id(self, text: str) -> str:
        # Tạo ID tạm kiểu "Vaswani2017"
        stripped = re.sub(r"^\s*\d{1,3}\.\s+", "", text)
        author_match = re.match(rf"^([{LATIN_ALPHA_CHARS}\-]+)", stripped)
        year_match = re.search(r"[\(\s]((?:19|20)\d{2}[a-z]?)[\)\.]", stripped)
        author = author_match.group(1) if author_match else "Ref"
        year = year_match.group(1) if year_match else ""
        return f"{author}{year}".strip()

    @staticmethod
    def _strip_dois_and_urls(text: str) -> str:
        """Remove DOI/arXiv/URL strings before scanning bibliographic numbers like years/pages."""
        cleaned = re.sub(r"https?://\S+", " ", text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b(?:doi:\s*|10\.\d{4,9}/)\S+", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\barXiv:\s*\S+", " ", cleaned, flags=re.IGNORECASE)
        return cleaned

    # =========================================================================
    # PARSING CHI TIẾT THEO STYLE
    # =========================================================================

    def _parse_ieee(
        self,
        raw_text: str,
        fallback_id: str,
        doi: Optional[str],
        url: Optional[str]
    ) -> ReferenceEntry:
        """
        Bóc tách chi tiết entry định dạng IEEE:
        Cấu trúc chuẩn: [1] J. K. Author, "Title of paper," Abbrev. Title of Periodical, vol. x, no. y, pp. xxx-yyy, Month, year, doi: ...
        """
        ref_id = fallback_id
        text = raw_text

        # Bóc tách số [1] hoặc 1. và loại bỏ ký tự bullet đầu dòng nếu có
        text = re.sub(r"^\s*[•▪●○◦\-\–—\*]+\s*", "", text)
        id_match = self.IEEE_START_REGEX.match(text) or self.DOT_NUMBERED_REGEX.match(text)
        if id_match:
            ref_id = id_match.group(1)
            text = text[id_match.end():].strip()

        # Bóc tách Title (thường nằm giữa nháy kép "..." hoặc “...”)
        title = None
        authors = []
        venue = None
        year = None
        volume = None
        issue = None
        pages = None

        colon_match = re.match(
            rf"^(.+?):\s+([{LATIN_UPPER_CHARS}].*)$",
            self._strip_dois_and_urls(text),
        )
        is_lncs_colon = bool(
            colon_match
            and not re.search(r"[\(\[](?:19|20)\d{2}[a-z]?[\)\]]", colon_match.group(1))
        )

        # 1. Tìm tiêu đề trong dấu ngoặc kép
        quote_match = re.search(r'["“]([^"”]+)["”]', text)
        if quote_match:
            title = quote_match.group(1).strip().rstrip(",.")
            authors_part = text[:quote_match.start()].strip().rstrip(",")
            remainder = text[quote_match.end():].strip().lstrip(",.")
        elif is_lncs_colon and colon_match is not None:
            # Springer LNCS: "Ji, Z., ... Fung, P.: Survey of hallucination in natural language generation. Venue (2023)"
            authors_part = colon_match.group(1).strip().rstrip(",.")
            rest = colon_match.group(2).strip()
            t_match = APA_TITLE_VENUE_SPLIT_RE.search(rest)
            if t_match:
                title = t_match.group(1).strip()
                remainder = t_match.group(2).strip()
            else:
                title = rest
                remainder = ""
            y_end = re.search(r"\(((?:19|20)\d{2}[a-z]?)\)", rest)
            if y_end:
                year = int(y_end.group(1)[:4])
        else:
            # 2. Kiểm tra nếu có năm trong ngoặc (YYYY) hoặc (YYYY, Month) hoặc [YYYY]
            # (rất phổ biến khi bài viết dùng số [N] nhưng nội dung theo APA hoặc hybrid)
            year_match_inline = re.search(
                r"[\(\[]((?:19|20)\d{2}[a-z]?)(?:,\s*[A-Za-z]+\.?(?:\s+\d{1,2}(?:[\-\–]\d{1,2})?)?)?[\)\]]",
                text,
            )
            if year_match_inline:
                year = int(year_match_inline.group(1)[:4])
                authors_part = text[:year_match_inline.start()].strip().rstrip(".,; ")
                remainder = text[year_match_inline.end():].strip().lstrip(".,;: ")

                # Tách title và venue từ remainder (hỗ trợ cả venue 'arXiv')
                t_match = APA_TITLE_VENUE_SPLIT_RE.search(remainder)
                if t_match:
                    title = t_match.group(1).strip()
                    remainder = t_match.group(2).strip()
                else:
                    c_match = re.search(
                        r"^(.*?),\s*(?:Springer|AMLbook|Addison|Wiley|O'Reilly|MIT Press|Elsevier|Academic Press|Prentice Hall|McGraw|[1-9]\w*\s+Edition|Proceedings|IEEE|ACM)",
                        remainder,
                        re.I,
                    )
                    if c_match:
                        title = c_match.group(1).strip()
                        remainder = remainder[len(title):].strip().lstrip(",. ")
                    else:
                        parts = remainder.split(".")
                        title = parts[0].strip()
                        remainder = ".".join(parts[1:]).strip() if len(parts) > 1 else ""
            else:
                # Không có ngoặc kép lẫn năm trong ngoặc: tách bằng dấu chấm nhưng tránh viết tắt
                parts = re.split(r"(?<!\b[A-Z])\.\s+", text, maxsplit=2)
                if len(parts) >= 2:
                    authors_part = parts[0].strip()
                    title = parts[1].strip()
                    remainder = parts[2].strip() if len(parts) > 2 else ""
                else:
                    authors_part = ""
                    title = text
                    remainder = ""

        # Bóc tách Authors
        if authors_part:
            authors = self._parse_author_list(authors_part)

        # Bóc tách Volume, Issue, Pages từ phần còn lại (đã loại DOI/arXiv/URL để không bắt nhầm số năm từ ID)
        clean_remainder = self._strip_dois_and_urls(remainder) if remainder else ""
        if clean_remainder:
            vol_match = re.search(r"\bvol\.\s*(\d+)\b", clean_remainder, re.IGNORECASE)
            if vol_match:
                volume = vol_match.group(1)

            no_match = re.search(r"\bno\.\s*(\d+)\b", clean_remainder, re.IGNORECASE)
            if no_match:
                issue = no_match.group(1)

            pp_match = re.search(r"\bpp\.\s*([0-9\-\–]+)\b", clean_remainder, re.IGNORECASE)
            if pp_match:
                pages = pp_match.group(1)

            # Chỉ gán year nếu chưa lấy được từ inline (YYYY) — tránh DOI/arXiv ghi đè năm xuất bản thực
            if year is None:
                year_match = re.search(r"\b((?:19|20)\d{2})\b", clean_remainder)
                if year_match:
                    year = int(year_match.group(1))

            # Venue thường nằm ở đầu phần remainder trước khi đến vol/pp/năm
            venue_candidate = re.split(
                r",?\s*(?:vol\.|no\.|pp\.|\b(?:19|20)\d{2}\b|doi:|https?:)",
                clean_remainder,
                maxsplit=1,
                flags=re.IGNORECASE
            )[0].strip().rstrip(",.")
            if venue_candidate and len(venue_candidate) > 2:
                venue = venue_candidate

        # Fallback year nếu chưa tìm thấy (quét trên bản đã loại DOI/arXiv)
        if not year:
            y_match = re.search(r"\b((?:19|20)\d{2})\b", self._strip_dois_and_urls(text))
            if y_match:
                year = int(y_match.group(1))

        return ReferenceEntry(
            ref_id=ref_id,
            raw_text=raw_text,
            style=CitationStyle.IEEE,
            authors=authors,
            year=year,
            title=title,
            venue=venue,
            volume=volume,
            issue=issue,
            pages=pages,
            doi=doi,
            url=url
        )

    def _parse_apa(
        self,
        raw_text: str,
        fallback_id: str,
        doi: Optional[str],
        url: Optional[str]
    ) -> ReferenceEntry:
        """
        Bóc tách chi tiết entry định dạng APA 7:
        Cấu trúc chuẩn: Author, A. A., & Author, B. B. (Year). Title of article. Title of Periodical, xx(x), pp-pp. https://doi.org/...
        """
        ref_id = fallback_id
        text = raw_text

        # Loại bỏ bullet hoặc số thứ tự ở đầu nếu có (ví dụ "• ", "1. " hoặc "[1]")
        text = re.sub(r"^\s*(?:[•▪●○◦\-\–—\*]+\s*)?(?:\[\d+\]|\d+\.)?\s*", "", text)

        authors = []
        year = None
        title = None
        venue = None
        volume = None
        issue = None
        pages = None

        # 1. Tìm năm xuất bản trong ngoặc đơn hoặc ngoặc vuông: (YYYY), (YYYY, Month), hoặc [YYYY]
        year_match = re.search(
            r"[\(\[]((?:19|20)\d{2}[a-z]?)(?:,\s*[A-Za-z]+\.?(?:\s+\d{1,2}(?:[\-\–]\d{1,2})?)?)?[\)\]]",
            text,
        )
        natbib_match = None if year_match else (self._NATBIB_YEAR_RE.match(text) or self._AAAI_YEAR_RE.match(text))
        if year_match:
            year_str = year_match.group(1)
            # Lấy 4 số đầu làm int
            digits = re.search(r"\d{4}", year_str)
            if digits:
                year = int(digits.group(0))

            authors_part = re.sub(
                rf"(?<!\b[{LATIN_UPPER_CHARS}])\.\s*$",
                "",
                text[:year_match.start()].strip(),
            )
            remainder = text[year_match.end():].strip().lstrip(".: ")
        elif natbib_match:
            authors_part = natbib_match.group(1).strip().rstrip(".")
            digits = re.search(r"\d{4}", natbib_match.group(2))
            if digits:
                year = int(digits.group(0))
            remainder = natbib_match.group(3).strip().lstrip(".: ")
        else:
            # Kiểm tra định dạng kết thúc bằng ", YYYY." (ví dụ: "Antony, M. V. Title? Journal, 8(2):19-44, 2001.")
            clean_text = self._strip_dois_and_urls(text).strip()
            trailing_m = self._TRAILING_YEAR_RE.search(clean_text)
            if trailing_m:
                year = int(re.search(r"\d{4}", trailing_m.group(1)).group(0))
                head = clean_text[:trailing_m.start()].strip()
                split_m = re.match(
                    rf"^([{LATIN_UPPER_CHARS}].*?(?:\b[{LATIN_UPPER_CHARS}]\.|Jr\.|Sr\.))\s+([{LATIN_UPPER_CHARS}].*)$",
                    head,
                )
                if split_m:
                    authors_part = split_m.group(1).strip()
                    remainder = split_m.group(2).strip()
                else:
                    parts = re.split(rf"(?<!\b[{LATIN_UPPER_CHARS}])\.\s+", head, maxsplit=1)
                    authors_part = parts[0].strip() if len(parts) >= 2 else ""
                    remainder = parts[1].strip() if len(parts) >= 2 else head
            else:
                authors_part = ""
                remainder = ""

        if year_match or natbib_match or (authors_part and year is not None):
            if authors_part:
                authors = self._parse_author_list(authors_part)
                if not fallback_id or fallback_id.isdigit() or fallback_id.lower().startswith("ref") or fallback_id == "1":
                    # Tạo ID chuẩn tác giả - năm: ví dụ "Vaswani2017"
                    first_author = authors[0].split(",")[0].strip() if authors else "Ref"
                    ref_id = f"{first_author}{year}" if year else first_author

            # Trong APA, Title thường kết thúc bằng dấu chấm trước phần Tên Tạp chí / Nhà xuất bản
            # Hỗ trợ tiêu đề tiếng Việt bắt đầu bằng chữ hoa Unicode (Đ, Á, Ứng, ...)
            title_match = APA_TITLE_VENUE_SPLIT_RE.search(remainder)
            if title_match:
                title = title_match.group(1).strip()
                venue_part = title_match.group(2).strip()
            else:
                c_match = re.search(
                    r"^(.*?),\s*(?:Springer|AMLbook|Addison|Wiley|O'Reilly|MIT Press|Elsevier|Academic Press|Prentice Hall|McGraw|[1-9]\w*\s+Edition|Proceedings|IEEE|ACM)",
                    remainder,
                    re.I,
                )
                if c_match:
                    title = c_match.group(1).strip()
                    venue_part = remainder[len(title):].strip().lstrip(",. ")
                else:
                    # Nếu không có dấu chấm rõ ràng
                    q_split = re.match(r"^(.*?\?)\s+(.*)$", remainder)
                    if q_split:
                        title = q_split.group(1).strip()
                        venue_part = q_split.group(2).strip()
                    else:
                        title = remainder.split(".")[0].strip()
                        venue_part = remainder[len(title):].strip().lstrip(". ")

            if venue_part:
                # Tách pages: ưu tiên dải trang có dấu gạch ngang (ví dụ 5998-6008 hoặc 770-778)
                pages_match = re.search(r"(?:pp\.\s*|,\s*|\b)([0-9]+[\-\–][0-9]+)\b", venue_part)
                if pages_match:
                    pages = pages_match.group(1)

                # Tách volume(issue)
                vol_iss_match = re.search(r"(\d+)\s*\(([\w\-]+)\)", venue_part)
                if vol_iss_match:
                    volume = vol_iss_match.group(1)
                    issue = vol_iss_match.group(2)
                else:
                    # Tìm volume đứng đơn lẻ trước dấu phẩy và trang: e.g. ", 30, 5998-6008"
                    vol_match = re.search(r",\s*(\d+)\s*,\s*[0-9]+[\-\–][0-9]+", venue_part)
                    if vol_match:
                        volume = vol_match.group(1)

                # Venue là phần chữ trước số volume hoặc dấu phẩy phân tách
                venue_clean = re.split(
                    r",?\s*(?:\d+\s*\(|\bvol\.|\bpp\.|\bdoi:|https?:|,\s*\d+\s*,)",
                    venue_part,
                    maxsplit=1,
                    flags=re.IGNORECASE
                )[0].strip().rstrip(",.")
                if venue_clean and len(venue_clean) > 2:
                    venue = venue_clean
        else:
            # Không tìm thấy năm theo APA/Natbib: fallback
            entry = self._parse_generic(raw_text, fallback_id, doi, url)
            entry.style = CitationStyle.APA
            return entry

        return ReferenceEntry(
            ref_id=ref_id,
            raw_text=raw_text,
            style=CitationStyle.APA,
            authors=authors,
            year=year,
            title=title,
            venue=venue,
            volume=volume,
            issue=issue,
            pages=pages,
            doi=doi,
            url=url
        )

    def _parse_generic(
        self,
        raw_text: str,
        fallback_id: str,
        doi: Optional[str],
        url: Optional[str]
    ) -> ReferenceEntry:
        """
        Fallback parser khi trích dẫn có cấu trúc tự do.
        """
        year = None
        y_match = re.search(r"\b((?:19|20)\d{2})\b", raw_text)
        if y_match:
            year = int(y_match.group(1))

        # Thử đoán title nếu có ngoặc kép
        title = None
        quote_match = re.search(r'["“]([^"”]+)["”]', raw_text)
        if quote_match:
            title = quote_match.group(1).strip()
        else:
            # Lấy chuỗi ở giữa
            parts = [p.strip() for p in raw_text.split(".") if p.strip()]
            if len(parts) >= 2:
                title = parts[1]
            elif parts:
                title = parts[0]

        return ReferenceEntry(
            ref_id=fallback_id,
            raw_text=raw_text,
            style=CitationStyle.UNKNOWN,
            authors=[],
            year=year,
            title=title,
            venue=None,
            doi=doi,
            url=url
        )

    # =========================================================================
    # HELPERS
    # =========================================================================

    def _parse_author_list(self, raw_authors: str) -> List[str]:
        """
        Chuẩn hóa danh sách tên tác giả thành List[str].
        Hỗ trợ các định dạng học thuật đa dạng:
        - APA: 'Vaswani, A., Shazeer, N., & Uszkoreit, J.'
        - APA full: 'Vaswani, Ashish, Shazeer, Noam, & Uszkoreit, Jakob'
        - Western full: 'Ashish Vaswani, Noam Shazeer, and Jakob Uszkoreit'
        - IEEE: 'A. Vaswani, N. Shazeer, and J. Uszkoreit'
        - Single: 'Ashish Vaswani' hoặc 'Vaswani, Ashish'
        - Semicolon-separated: 'Mikolov, Tomas; Sutskever, Ilya; Chen, Kai'
        """
        text = raw_authors.strip()
        # Loại bỏ ký tự bullet đầu dòng nếu có
        text = re.sub(r"^\s*[•▪●○◦\-\–—\*]+\s*", "", text)
        # Loại bỏ hậu tố 'et al.', 'et all', 'and/en/und others', 'và cs.' ở cuối chuỗi tác giả
        text = re.sub(
            r"(?:,?\s+(?:and|&|en|und|et|và)\s+(?:others|andere|cs\.?|cộng\s+sự)\.?|,?\s+et\s+all?\.?|,?\s+et\s+alii\.?|,?\s+u\.\s*a\.?)\s*$",
            "",
            text,
            flags=re.IGNORECASE,
        ).strip()
        # Loại bỏ dấu phẩy hoặc chấm kết thúc nếu không phải viết tắt
        text = re.sub(r",\s*$", "", text)
        text = re.sub(rf"(?<!\b[{LATIN_UPPER_CHARS}])\.\s*$", "", text)
        if not text:
            return []

        # Nếu phân tách bằng dấu chấm phẩy (;), đây là phân tách giữa các tác giả cấp cao nhất
        if ";" in text:
            parts = [p.strip() for p in text.split(";") if p.strip()]
            if len(parts) >= 2:
                return parts

        # Phân tách theo liên từ đa ngôn ngữ:
        # - Không phân biệt hoa/thường: 'and', '&', 'và'
        # - Chỉ khớp chữ thường: 'en' (Hà Lan), 'und' (Đức), 'et' (Pháp, trừ 'et al') để không cắt nhầm tên riêng như 'En Chen'
        chunks_ci = re.split(r"(?:,\s*|\s+)(?:and|&|và)\s+", text, flags=re.IGNORECASE)
        major_chunks: List[str] = []
        for ch in chunks_ci:
            major_chunks.extend(re.split(r"(?:,\s*|\s+)(?:en|und|et(?!\s+all?\b))\s+", ch))
        authors: List[str] = []

        _placeholder_re = re.compile(r"^(?:others|andere|et\s+all?\.?|cs\.?|cộng\s+sự)$", re.IGNORECASE)

        def _clean_part(part: str) -> str:
            p = part.strip().rstrip(",")
            p = re.sub(r"^[•▪●○◦\-\–—\*]+\s*", "", p)
            p = re.sub(r"^(?:and|&|và)\s+", "", p, flags=re.IGNORECASE)
            p = re.sub(r"^(?:en|und)\s+", "", p)
            return p.strip()

        for chunk in major_chunks:
            chunk = _clean_part(chunk)
            if not chunk or _placeholder_re.match(chunk):
                continue
            raw_parts = [_clean_part(p) for p in chunk.split(",")]
            raw_parts = [p for p in raw_parts if p and not _placeholder_re.match(p)]
            if not raw_parts:
                continue

            if len(raw_parts) == 1:
                authors.append(raw_parts[0])
            elif len(raw_parts) == 2:
                p1, p2 = raw_parts[0], raw_parts[1]
                p1_words = p1.split()
                p2_words = p2.split()
                # p2 là viết tắt (e.g. 'A.', 'A. B.')
                is_p2_initials = bool(re.match(r"^[A-Z](?:\.[A-Z]\.?|\.|\s[A-Z]\.?)*$", p2))
                # p1 là một họ (1 từ hoặc tiền tố họ như 'van', 'de', 'le') và p2 là tên given name (1-2 từ)
                is_p1_single = len(p1_words) == 1 or (
                    len(p1_words) == 2 and p1_words[0].lower() in {
                        "van", "von", "de", "del", "da", "di", "le", "la", "al", "el", "bin", "ibn"
                    }
                )
                if is_p2_initials or (is_p1_single and len(p2_words) <= 2):
                    # Là định dạng 'Last, First' của 1 tác giả
                    authors.append(f"{p1}, {p2}")
                else:
                    # Hai tác giả riêng biệt viết dạng 'First Last, First Last'
                    authors.append(p1)
                    authors.append(p2)
            else:
                # 3 phần tử trở lên trong 1 chunk
                i = 0
                while i < len(raw_parts):
                    p = raw_parts[i]
                    if i + 1 < len(raw_parts):
                        next_p = raw_parts[i + 1]
                        is_next_initials = bool(re.match(r"^[A-Z](?:\.[A-Z]\.?|\.|\s[A-Z]\.?)*$", next_p))
                        p_words = p.split()
                        next_words = next_p.split()
                        is_p_single = len(p_words) == 1 or (
                            len(p_words) == 2 and p_words[0].lower() in {
                                "van", "von", "de", "del", "da", "di", "le", "la", "al", "el", "bin", "ibn"
                            }
                        )
                        if is_next_initials or (is_p_single and len(next_words) <= 2 and len(p_words) == 1):
                            authors.append(f"{p}, {next_p}")
                            i += 2
                            continue
                    authors.append(p)
                    i += 1

        return authors

    def _extract_doi_and_url(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Trích xuất và chuẩn hóa DOI / arXiv / URL.
        """
        doi = None
        url = None

        # 1. Tìm DOI chính thống (10.xxxx/...)
        doi_match = self.DOI_REGEX.search(text)
        if doi_match:
            raw_doi = doi_match.group(1).strip()
            # Loại bỏ ký tự thừa ở đuôi (dấu chấm, phẩy, ngoặc)
            clean_doi = re.sub(r"[\.,;>\)\]]+$", "", raw_doi)
            doi = clean_doi
            url = f"https://doi.org/{clean_doi}"

        # 2. Nếu không có DOI thì kiểm tra arXiv
        if not doi:
            arxiv_match = self.ARXIV_REGEX.search(text)
            if arxiv_match:
                arxiv_id = arxiv_match.group(1).strip()
                doi = f"10.48550/arXiv.{arxiv_id}"
                url = f"https://arxiv.org/abs/{arxiv_id}"

        # 3. Nếu chưa có URL thì tìm URL thường
        if not url:
            url_match = self.URL_REGEX.search(text)
            if url_match:
                raw_u = url_match.group(1).strip()
                clean_u = re.sub(r"[\.,;>\)\]]+$", "", raw_u)
                url = clean_u

        return doi, url

    def _preprocess_text(self, text: str) -> str:
        """
        Làm sạch ký tự Unicode, gộp dấu gạch nối ngắt dòng (hyphenation).
        """
        # Gộp các từ bị bẻ dòng có dấu gạch ngang: 'trans-\nformer' -> 'transformer'
        res = re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)
        # Chuẩn hóa khoảng trắng ngang
        res = re.sub(r"[ \t]+", " ", res)
        return res
