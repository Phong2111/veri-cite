import re
from typing import List, Optional, Tuple
from urllib.parse import urlparse

from backend.app.modules.parser.unicode_patterns import (
    APA_AUTHOR_LINE_START_RE,
    APA_ENTRY_START_RE,
    APA_REF_LINE_MARKER_RE,
    APA_TITLE_VENUE_SPLIT_RE,
    BULLET_START_RE,
    DOT_NUMBERED_START_RE,
    LATIN_ALPHA_CHARS,
    LATIN_LOWER_CHARS,
    LATIN_UPPER_CHARS,
    LOWERCASE_PARTICLE_RE_STR,
    PAREN_NUMBERED_START_RE,
    is_ref_subgroup_header,
    normalize_academic_text,
)
from backend.app.schemas.citation import CitationStyle, ReferenceEntry


class ReferenceListParser:
    """
    Parser bóc tách danh mục tài liệu tham khảo (References / Bibliography).
    - Hỗ trợ chuẩn APA 7, IEEE ([1], 1.), Vancouver (1), (1)), Harvard, Chicago, MLA, BGDĐT/TCVN, và tùy hứng.
    - Tự động phân đoạn (segmentation) từng entry bất chấp việc gãy dòng / hanging-indent trong PDF.
    - Bóc tách có cấu trúc: ref_id, authors, year, title, venue, volume, issue, pages, doi, url.
    - Fallback parser linh hoạt khi trích dẫn không tuân thủ hoàn toàn 100% cú pháp.
    """

    DOI_REGEX = re.compile(
        r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*|https?://doi\.org/)?(10\.\d{4,9}/[^\s\"<>]+)",
        re.IGNORECASE,
    )

    ARXIV_REGEX = re.compile(
        r"(?:https?://arxiv\.org/(?:abs|pdf)/|arXiv:\s*)(\d{4}\.\d{4,5}(?:v\d+)?)",
        re.IGNORECASE,
    )

    URL_REGEX = re.compile(r"(https?://[^\s\"<>]+)", re.IGNORECASE)

    # Numbered markers: [1], 1., 1) / (1)
    IEEE_START_REGEX = re.compile(r"^\s*\[(\d+)\]")
    DOT_NUMBERED_REGEX = DOT_NUMBERED_START_RE
    PAREN_NUMBERED_REGEX = PAREN_NUMBERED_START_RE
    EXPLICIT_NUM_PREFIX_RE = re.compile(r"^\s*(?:\[(\d{1,3})\]|(\d{1,3})[\.\)]|\((\d{1,3})\))\s+")

    # APA 7 (hỗ trợ cả prefix số '1. ' và lowercase surname particles)
    APA_START_REGEX = APA_ENTRY_START_RE

    # Natbib / ACL / NeurIPS / AAAI / Harvard: "Author1, Author2. 2020. Title..."
    _NATBIB_YEAR_RE = re.compile(
        rf"^((?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\;\'\-&]{{2,600}}?)\.\s+((?:19|20)\d{{2}}[a-z]?)\.\s+(.*)$"
    )
    # AAAI format without dot before year: "Caselli, T.; and Vossen, P. 2017. Title..." or "Author1 and Author2. 2025. Title..."
    _AAAI_YEAR_RE = re.compile(
        rf"^((?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\;\'\-&]{{2,600}}?)\s+((?:19|20)\d{{2}}[a-z]?)\.\s+(.*)$"
    )
    # Trailing year format: "Antony, M. V. Is 'consciousness' ambiguous? Journal, 8(2):19-44, 2001."
    _TRAILING_YEAR_RE = re.compile(r"(?:,\s*|\s+\()((?:19|20)\d{2}[a-z]?)\)?\.?\s*$")

    # MLA format: Author. "Title." Venue, vol. X, no. Y, YYYY, pp. A-B.
    _MLA_QUOTED_RE = re.compile(
        rf"^((?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\'\-&]{{1,260}}?)\.\s+[\"“]([^\"”]+)[\"”]\.?\s*(.*)$"
    )

    # Vancouver author initials without dots: "Felizardo KR, Carver JC. Title..." or "Adhikari S. Title..."
    _VANCOUVER_AUTHORS_RE = re.compile(
        rf"^((?:(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+(?:\s+[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+)?\s+[{LATIN_UPPER_CHARS}]{{1,3}})"
        rf"(?:,\s*(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+(?:\s+[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+)?\s+[{LATIN_UPPER_CHARS}]{{1,3}})*)\.\s+(.+)$"
    )

    _NOISE_PAGE_LINE_RE = re.compile(r"^\s*(?:page\s*)?\d{1,3}\s*$", re.IGNORECASE)

    _VENUE_PREFIX_HINT_RE = re.compile(
        r"^(?:Tạp\s+chí|NXB|Nhà\s+xuất\s+bản|Kỷ\s+yếu|Journal|Proceedings|In\s+Proc|Advances\s+in|"
        r"Findings\s+of|Review\s+of|Information|IEEE|ACM|Springer|Elsevier|MIT\s+Press|Oxford|Cambridge|"
        r"Little,\s*Brown|Basic\s+books|WHO\s+Press|Scientometrics|Informatics|Applied\s+Sciences|"
        r"số\s+\d|tập\s+\d|vol\.|pp\.|tr\.|\d+\s*\(\d+\))",
        re.IGNORECASE,
    )

    _CORPORATE_PREFIXES = (
        "bộ ", "sở ", "viện ", "ủy ban ", "hội đồng ", "chính phủ", "quốc hội",
        "world ", "united ", "national ", "ministry ", "department ", "association ",
        "international ", "stanford ", "mozilla ", "openai", "huggingface", "google ", "microsoft ",
    )

    def parse_references(
        self,
        raw_text: str,
        expected_style: Optional[CitationStyle] = None,
    ) -> List[ReferenceEntry]:
        """
        Nhận vào toàn bộ chuỗi văn bản của mục References và trả về danh sách các ReferenceEntry đã bóc tách.
        """
        if not raw_text or not raw_text.strip():
            return []

        detected_style = (
            expected_style
            if (expected_style is not None and expected_style != CitationStyle.UNKNOWN)
            else self.detect_style(raw_text)
        )

        raw_entries = self.segment_entries(raw_text, detected_style)

        parsed_entries: List[ReferenceEntry] = []
        used_ids: set[str] = set()
        for idx, (ref_id, entry_str) in enumerate(raw_entries, start=1):
            entry = self.parse_single_entry(
                raw_text=entry_str,
                fallback_id=ref_id or str(idx),
                style=detected_style,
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
        paren_num_count = sum(
            1 for ln in text.splitlines() if self.PAREN_NUMBERED_REGEX.match(ln.strip())
        )
        dot_num_count = sum(
            1 for ln in text.splitlines() if self.DOT_NUMBERED_REGEX.match(ln.strip())
        )
        apa_count = len(APA_REF_LINE_MARKER_RE.findall(text))
        natbib_year_count = len(re.findall(r"(?:^|\n).{10,260}?\.\s+(?:19|20)\d{2}[a-z]?\.\s+", text))

        if ieee_count >= 2 and ieee_count >= apa_count:
            return CitationStyle.IEEE
        if paren_num_count >= 2 and apa_count == 0:
            return CitationStyle.IEEE
        if dot_num_count >= 2 and (apa_count == 0 or re.search(r":\s+[A-Z\"]", text)):
            return CitationStyle.IEEE
        if apa_count >= 2 or natbib_year_count >= 2:
            return CitationStyle.APA

        if len(re.findall(r"\[\d+\]", text)) >= 3:
            return CitationStyle.IEEE

        return CitationStyle.UNKNOWN

    def segment_entries(
        self,
        raw_text: str,
        style: CitationStyle,
    ) -> List[Tuple[Optional[str], str]]:
        """
        Tách khối văn bản References thành danh sách các cặp (ref_id, raw_citation_text).
        """
        cleaned_text = self._preprocess_text(raw_text)
        lines = [
            ln
            for ln in cleaned_text.splitlines()
            if not is_ref_subgroup_header(ln) and not self._NOISE_PAGE_LINE_RE.match(ln.strip())
        ]

        if self._has_numbered_markers(lines):
            return self._segment_numbered(lines, self.IEEE_START_REGEX)
        if self._has_mixed_or_bullet_markers(lines):
            return self._segment_mixed_adhoc(lines)
        if self._has_paren_numbered_markers(lines):
            return self._segment_numbered(lines, self.PAREN_NUMBERED_REGEX)
        if self._has_dot_numbered_markers(lines):
            return self._segment_numbered(lines, self.DOT_NUMBERED_REGEX)
        if style == CitationStyle.APA:
            return self._segment_apa(lines)

        if style == CitationStyle.UNKNOWN:
            if any(
                self.APA_START_REGEX.match(ln.strip())
                or self._NATBIB_YEAR_RE.match(ln.strip())
                or self._AAAI_YEAR_RE.match(ln.strip())
                for ln in lines
            ):
                return self._segment_apa(lines)
            if any(self._TRAILING_YEAR_RE.search(ln.strip()) for ln in lines):
                return self._segment_apa(lines)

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
        style: CitationStyle = CitationStyle.UNKNOWN,
    ) -> ReferenceEntry:
        """
        Bóc tách một dòng/chuỗi trích dẫn đơn lẻ thành các trường có cấu trúc.
        """
        raw_clean = " ".join(normalize_academic_text(raw_text, join_hyphens=True).split()).strip()
        doi, url = self._extract_doi_and_url(raw_clean)

        num_match = self.EXPLICIT_NUM_PREFIX_RE.match(raw_clean)
        explicit_num = next((g for g in num_match.groups() if g), None) if num_match else None
        effective_fallback = explicit_num or fallback_id

        is_bullet = bool(BULLET_START_RE.match(raw_clean))
        body_no_bullet = BULLET_START_RE.sub("", raw_clean).strip()
        body_no_num = raw_clean[num_match.end():].strip() if num_match else body_no_bullet
        no_url_text = self._strip_dois_and_urls(body_no_num).strip()

        # Phát hiện sớm các dạng tùy hứng đặc trưng (URL thuần, "Title" by Author, dash-separated)
        is_pure_or_leading_url = bool(re.match(r"^https?://", body_no_num, re.IGNORECASE))
        is_title_by_author = bool(re.match(r'^["“][^"”]+["”]\s+by\s+', body_no_num, re.IGNORECASE))
        dash_parts = re.split(r"\s+[-–—]\s+", no_url_text)
        before_yr = re.split(r"\(\s*(?:19|20)\d{2}[a-z]?\s*\)", no_url_text, maxsplit=1)[0]
        is_standard_apa_with_title_dash = bool(
            self.APA_START_REGEX.match(body_no_num)
            and not re.search(r"\s+[-–—]\s+", before_yr)
            and not re.search(r"\(\s*(?:19|20)\d{2}[a-z]?\s*\)\s+[-–—]\s+", no_url_text)
        )
        is_dash_adhoc = bool(
            (len(dash_parts) >= 3 or re.search(r"\s+[-–—]\s+", before_yr))
            and not is_standard_apa_with_title_dash
            and not self.IEEE_START_REGEX.match(raw_clean)
            and not re.match(r"^[A-Z][A-Za-z\-]+,\s+[A-Z]\.", body_no_bullet)
        )

        if is_pure_or_leading_url or is_title_by_author or is_dash_adhoc:
            entry = self._parse_generic(raw_clean, effective_fallback, doi, url)
        elif self.IEEE_START_REGEX.match(raw_clean) or (
            style == CitationStyle.IEEE and not self.APA_START_REGEX.match(body_no_bullet)
        ):
            entry = self._parse_ieee(raw_clean, effective_fallback, doi, url)
        elif self.PAREN_NUMBERED_REGEX.match(raw_clean) and not self.APA_START_REGEX.match(body_no_num):
            # 1) Vancouver hoặc 1) Phạm Quang Huy, "Title", Venue, 2021.
            if self._VANCOUVER_AUTHORS_RE.match(body_no_num) or re.search(r'["“][^"”]+["”]', body_no_num):
                entry = self._parse_ieee(raw_clean, effective_fallback, doi, url)
            else:
                entry = self._parse_generic(raw_clean, effective_fallback, doi, url)
        elif (
            self.APA_START_REGEX.match(raw_clean)
            or self.APA_START_REGEX.match(body_no_bullet)
            or self._NATBIB_YEAR_RE.search(body_no_num)
            or self._AAAI_YEAR_RE.search(body_no_num)
            or self._MLA_QUOTED_RE.match(body_no_num)
            or self._TRAILING_YEAR_RE.search(no_url_text)
            or style == CitationStyle.APA
        ):
            entry = self._parse_apa(raw_clean, effective_fallback, doi, url, has_explicit_num=bool(explicit_num))
        elif self.DOT_NUMBERED_REGEX.match(raw_clean):
            entry = self._parse_ieee(raw_clean, effective_fallback, doi, url)
        elif is_bullet:
            entry = self._parse_generic(raw_clean, effective_fallback, doi, url)
        else:
            entry = self._parse_generic(raw_clean, effective_fallback, doi, url)

        if explicit_num and not entry.ref_id.isdigit():
            # Preserve numeric ref_id when reference entry explicitly starts with a number
            entry.ref_id = explicit_num
        return entry

    # =========================================================================
    # PHÂN ĐOẠN (SEGMENTATION)
    # =========================================================================

    def _segment_numbered(
        self,
        lines: List[str],
        pattern: re.Pattern,
    ) -> List[Tuple[Optional[str], str]]:
        """Segment bracketed [1], dot-numbered 1., or paren-numbered 1) / (1) entries cleanly."""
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
                # Support patterns with 1 or 2 capture groups (e.g. 1) vs (1))
                matched_id = next((g for g in match.groups() if g), None)
                current_id = matched_id
                current_lines = [stripped]
            elif current_lines:
                current_lines.append(stripped)

        if current_lines:
            entries.append((current_id, " ".join(current_lines)))

        return entries

    def _segment_ieee(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        return self._segment_numbered(lines, self.IEEE_START_REGEX)

    def _segment_mixed_adhoc(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        """Segment chaotic/mixed lists containing bullets (•, -, +, *), numbers, URLs, and APA lines."""
        entries: List[Tuple[Optional[str], str]] = []
        current_lines: List[str] = []
        current_id: Optional[str] = None

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            num_m = self.EXPLICIT_NUM_PREFIX_RE.match(stripped)
            is_bullet = bool(BULLET_START_RE.match(stripped))
            is_url = bool(re.match(r"^https?://", stripped, re.IGNORECASE))
            is_author_yr = bool(
                self.APA_START_REGEX.match(stripped)
                or self._NATBIB_YEAR_RE.match(stripped)
                or self._AAAI_YEAR_RE.match(stripped)
                or re.match(rf"^[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.]{{1,40}}et\s+al\.\s+(?:19|20)\d{{2}}", stripped)
            )
            is_new = bool(num_m or is_bullet or is_url or is_author_yr)

            if is_new and current_lines:
                joined_curr = " ".join(current_lines)
                # Wrapped URL belonging to an entry that does not yet have a URL
                if is_url and not re.search(r"https?://", joined_curr, re.I):
                    current_lines.append(stripped)
                    continue
                # Wrapped continuation of a multi-line author list (e.g. "6. Ji, Z., ...,\nMadotto, A., & Fung, P. (2023).")
                if is_author_yr and not (num_m or is_bullet or is_url) and not self._is_entry_complete(joined_curr):
                    current_lines.append(stripped)
                    continue
                # Discard empty umbrella lead-in header ending with ':' immediately preceding bullet sub-items
                is_empty_umbrella = (
                    is_bullet
                    and joined_curr.rstrip().endswith(":")
                    and not self._is_entry_complete(joined_curr)
                    and not re.search(r'["“][^"”]+["”]', joined_curr)
                )
                if not is_empty_umbrella:
                    entries.append((current_id, joined_curr))
                current_lines = [stripped]
                current_id = next((g for g in num_m.groups() if g), None) if num_m else self._guess_apa_id(stripped)
            else:
                if not current_lines:
                    current_id = next((g for g in num_m.groups() if g), None) if num_m else self._guess_apa_id(stripped)
                current_lines.append(stripped)

        if current_lines:
            entries.append((current_id, " ".join(current_lines)))

        return entries

    def _segment_apa(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        entries: List[Tuple[Optional[str], str]] = []
        current_lines: List[str] = []
        current_id: Optional[str] = None

        n = len(lines)
        for idx, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                if not current_lines:
                    continue
                # Look ahead to next non-empty line before splitting on blank lines
                next_ln = ""
                for j in range(idx + 1, n):
                    if lines[j].strip():
                        next_ln = lines[j].strip()
                        break
                joined = " ".join(current_lines)
                if not next_ln:
                    entries.append((current_id, joined))
                    current_lines = []
                    current_id = None
                    continue

                if (
                    self._is_entry_complete(joined)
                    and not self._looks_like_continuation_line(next_ln)
                    and (
                        self.APA_START_REGEX.match(next_ln)
                        or self._NATBIB_YEAR_RE.match(next_ln)
                        or self._AAAI_YEAR_RE.match(next_ln)
                        or self._MLA_QUOTED_RE.match(next_ln)
                        or self._looks_like_apa_author_start(next_ln)
                        or joined.endswith((".", ")", "/"))
                        or bool(re.search(r"(?:https?://\S+|\b(?:19|20)\d{2}[a-z]?\.?|\d+[-–]\d+\.?)$", joined))
                    )
                ):
                    entries.append((current_id, joined))
                    current_lines = []
                    current_id = None
                continue

            is_explicit_start = bool(
                self.APA_START_REGEX.match(stripped)
                or self._NATBIB_YEAR_RE.match(stripped)
                or self._AAAI_YEAR_RE.match(stripped)
                or self._MLA_QUOTED_RE.match(stripped)
            )
            is_author_start = self._looks_like_apa_author_start(stripped)

            if current_lines and (is_explicit_start or is_author_start):
                joined = " ".join(current_lines)
                if self._is_entry_complete(joined) and not self._looks_like_continuation_line(stripped):
                    entries.append((current_id, joined))
                    current_lines = [stripped]
                    current_id = self._guess_apa_id(stripped)
                    continue

            if not current_lines:
                current_id = self._guess_apa_id(stripped)
            current_lines.append(stripped)

        if current_lines:
            entries.append((current_id, " ".join(current_lines)))

        return entries

    def _is_entry_complete(self, joined: str) -> bool:
        """Return True when accumulated text already contains a plausible complete bibliography entry."""
        s = joined.strip()
        if not s:
            return False
        if s.endswith((",", ";", "-", "–", ":", "&")):
            return False
        if re.search(r"\b(?:and|và|et|of|in|on|the|ở|của)\s*$", s, re.IGNORECASE):
            return False
        has_anchor = bool(
            re.search(r"\b(?:19|20)\d{2}[a-z]?\b", s)
            or re.search(r"\(n\.\s*d\.\)", s, re.IGNORECASE)
            or re.search(r"https?://|doi:", s, re.IGNORECASE)
        )
        return has_anchor

    def _looks_like_continuation_line(self, line: str) -> bool:
        """Return True if a line is clearly the continuation tail of a wrapped citation."""
        s = line.strip()
        if not s:
            return True
        if re.match(r"^(?:https?://|doi:|arXiv:|pp?\.|vol\.|no\.|;|&\s|\d+[-–]\d+)", s, re.IGNORECASE):
            return True
        # Lowercase start that is NOT a known surname particle (e.g. "ngưỡng ở Hà Nội...", "and Dinesh...")
        if s[0].islower() and not re.match(rf"^(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}]", s):
            if not re.match(r"^(?:van|von|de|del|der|den|da|di|la|le)\s+", s):
                return True
        # Short venue/page/publisher tail with NO year and NO author pattern
        has_year = bool(re.search(r"\b(?:19|20)\d{2}\b|\(n\.\s*d\.\)", s, re.IGNORECASE))
        has_author = bool(
            self.APA_START_REGEX.match(s)
            or self._NATBIB_YEAR_RE.match(s)
            or self._AAAI_YEAR_RE.match(s)
            or self._looks_like_apa_author_start(s)
        )
        if not has_year and not has_author:
            if len(s) <= 130 and (
                re.search(r"\d+\s*\(\d+\)|\d+[-–]\d+|https?://|Tạp chí|Journal|Proceedings|Press|CVPR|NeurIPS|Scientometrics|Management|Systems", s, re.IGNORECASE)
                or s.count(".") <= 2
            ):
                return True
        return False

    def _segment_fallback(self, lines: List[str]) -> List[Tuple[Optional[str], str]]:
        """Phân tách theo dòng trống."""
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

    def _has_paren_numbered_markers(self, lines: List[str]) -> bool:
        non_empty = [line.strip() for line in lines if line.strip()]
        count = sum(1 for line in non_empty if self.PAREN_NUMBERED_REGEX.match(line))
        if count < 2:
            return False
        return any(self.PAREN_NUMBERED_REGEX.match(line) for line in non_empty[:5])

    def _has_dot_numbered_markers(self, lines: List[str]) -> bool:
        non_empty = [line.strip() for line in lines if line.strip()]
        count = sum(1 for line in non_empty if self.DOT_NUMBERED_REGEX.match(line))
        if count < 2:
            return False
        return any(self.DOT_NUMBERED_REGEX.match(line) for line in non_empty[:5])

    def _has_mixed_or_bullet_markers(self, lines: List[str]) -> bool:
        non_empty = [line.strip() for line in lines if line.strip()]
        if not non_empty:
            return False
        bullet_count = sum(1 for ln in non_empty if BULLET_START_RE.match(ln))
        ieee_count = sum(1 for ln in non_empty if self.IEEE_START_REGEX.match(ln))
        paren_num_count = sum(1 for ln in non_empty if self.PAREN_NUMBERED_REGEX.match(ln))
        dot_num_count = sum(1 for ln in non_empty if self.DOT_NUMBERED_REGEX.match(ln))
        if bullet_count >= 2:
            return True
        if bullet_count >= 1 and (ieee_count >= 1 or paren_num_count >= 1 or dot_num_count >= 1):
            return True
        return False

    def _looks_like_apa_author_start(self, line: str) -> bool:
        return bool(
            APA_AUTHOR_LINE_START_RE.match(line)
            or re.match(
                rf"^(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\'\-]+,\s+[{LATIN_UPPER_CHARS}]\.",
                line,
            )
        )

    def _guess_apa_id(self, text: str) -> str:
        stripped = re.sub(r"^\s*(?:[•▪●○◦\-\–—\*\+]\s*)?(?:\[\d+\]|\d{1,3}[\.\)]|\(\d{1,3}\))?\s*", "", text)
        author_match = re.match(rf"^((?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_ALPHA_CHARS}\-]+)", stripped)
        year_match = re.search(r"[\(\s]((?:19|20)\d{2}[a-z]?)[\)\.]", stripped)
        author = author_match.group(1) if author_match else "Ref"
        year = year_match.group(1) if year_match else ""
        return f"{author}{year}".strip()

    @staticmethod
    def _strip_dois_and_urls(text: str) -> str:
        """Remove DOI/arXiv/URL strings and access tags before scanning bibliographic numbers."""
        cleaned = re.sub(r"https?://\S+", " ", text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b(?:doi:\s*|10\.\d{4,9}/)\S+", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\barXiv:\s*\S+", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\[(?:Accessed|Truy\s+cập)[^\]]*\]", " ", cleaned, flags=re.IGNORECASE)
        return cleaned

    # =========================================================================
    # PARSING CHI TIẾT THEO STYLE
    # =========================================================================

    def _parse_ieee(
        self,
        raw_text: str,
        fallback_id: str,
        doi: Optional[str],
        url: Optional[str],
    ) -> ReferenceEntry:
        """
        Bóc tách chi tiết entry định dạng IEEE / Springer LNCS / Vancouver / numbered variants.
        """
        ref_id = fallback_id
        text = raw_text

        # Bóc tách bullet trước hoặc sau số thứ tự ([5] • Author..., 1), (1), 1.)
        text = re.sub(r"^\s*[•▪●○◦\-\–—\*\+]+\s*", "", text)
        id_match = (
            self.IEEE_START_REGEX.match(text)
            or self.PAREN_NUMBERED_REGEX.match(text)
            or self.DOT_NUMBERED_REGEX.match(text)
        )
        if id_match:
            ref_id = next((g for g in id_match.groups() if g), fallback_id)
            text = text[id_match.end():].strip()
        text = re.sub(r"^\s*[•▪●○◦\-\–—\*\+]+\s*", "", text)

        title = None
        authors: List[str] = []
        venue = None
        year: Optional[int] = None
        volume = None
        issue = None
        pages = None
        authors_part = ""
        remainder = ""

        # Xử lý (YYYY) ở cuối cùng chuỗi (như arXiv preprint arXiv:2412.08905 (2024).)
        no_url = self._strip_dois_and_urls(text).strip()
        trailing_paren_yr = re.search(r"\s*\(((?:19|20)\d{2}[a-z]?)\)\.?\s*$", no_url)

        # Kiểm tra Springer LNCS: "Ji, Z., ... Fung, P.: Survey of hallucination... Venue (2023)"
        colon_match = re.match(
            rf"^(.+?):\s+([{LATIN_UPPER_CHARS}].*)$",
            no_url,
        )
        is_lncs_colon = bool(
            colon_match
            and len(colon_match.group(1)) <= 350
            and not re.search(r"[\(\[](?:19|20)\d{2}[a-z]?[\)\]]", colon_match.group(1))
            and not re.search(r"\b(?:Available|Accessed|Online|http|doi|URL)\b|[\[\]]", colon_match.group(1), re.I)
            and re.search(r",\s*[{A-Z}]|\.[,\s]|and\s+[{A-Z}]", colon_match.group(1))
            and not re.match(r"^(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d", colon_match.group(2), re.I)
        )

        # 1. Tìm tiêu đề trong dấu ngoặc kép ("..." hoặc “...”)
        quote_match = re.search(r'["“]([^"”]+)["”]', text)
        if quote_match:
            title = quote_match.group(1).strip().rstrip(",.")
            authors_part = text[:quote_match.start()].strip().rstrip(",")
            remainder = text[quote_match.end():].strip().lstrip(",.")
        elif is_lncs_colon and colon_match is not None:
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
            # 2. Kiểm tra (YYYY) nằm ở giữa chuỗi (sau tác giả, trước tiêu đề)
            year_match_inline = re.search(
                r"[\(\[]((?:19|20)\d{2}[a-z]?)(?:,\s*[A-Za-z]+\.?(?:\s+\d{1,2}(?:[\-\–]\d{1,2})?)?)?[\)\]]",
                text,
            )
            has_non_trivial_tail = bool(
                year_match_inline and len(self._strip_dois_and_urls(text[year_match_inline.end():]).strip(" .,;:")) >= 10
            )
            if year_match_inline and has_non_trivial_tail:
                year = int(year_match_inline.group(1)[:4])
                authors_part = text[:year_match_inline.start()].strip().rstrip(".,; ")
                remainder = text[year_match_inline.end():].strip().lstrip(".,;: ")

                t_match = APA_TITLE_VENUE_SPLIT_RE.search(remainder)
                if t_match:
                    title = t_match.group(1).strip()
                    remainder = t_match.group(2).strip()
                else:
                    c_match = re.search(
                        r"^(.*?),\s*(?:Springer|AMLbook|Addison|Wiley|O'Reilly|MIT Press|Elsevier|Academic Press|Prentice Hall|McGraw|[1-9]\w*\s+Edition|Proceedings|IEEE|ACM|Manning)",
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
                # 3. Natbib / AAAI unparenthesized year inside numbered entry: "[1] Maya Anderson... 2024. Title. arXiv..."
                work_text = text
                if trailing_paren_yr:
                    year = int(trailing_paren_yr.group(1)[:4])
                    work_text = re.sub(r"\s*\((?:19|20)\d{2}[a-z]?\)\.?\s*$", "", text).strip()
                natbib_m = self._NATBIB_YEAR_RE.match(work_text) or self._AAAI_YEAR_RE.match(work_text)
                if natbib_m:
                    authors_part = natbib_m.group(1).strip().rstrip(".")
                    year = int(natbib_m.group(2)[:4])
                    rest = natbib_m.group(3).strip()
                    t_match = APA_TITLE_VENUE_SPLIT_RE.search(rest)
                    if t_match:
                        title = t_match.group(1).strip()
                        remainder = t_match.group(2).strip()
                    else:
                        title = rest.rstrip(".")
                        remainder = ""
                else:
                    # 4. Vancouver initials without dots ("Felizardo KR, Carver JC. Title. Venue. 2020...")
                    vanc_m = self._VANCOUVER_AUTHORS_RE.match(work_text)
                    if vanc_m:
                        authors_part = vanc_m.group(1).strip()
                        rest = vanc_m.group(2).strip()
                        q_or_p = re.match(r"^(.+?[?!])\s+(.+)$", rest)
                        if q_or_p:
                            title = q_or_p.group(1).strip()
                            remainder = q_or_p.group(2).strip()
                        else:
                            t_match = APA_TITLE_VENUE_SPLIT_RE.search(rest)
                            if t_match:
                                title = t_match.group(1).strip()
                                remainder = t_match.group(2).strip()
                            else:
                                title = rest.rstrip(".")
                                remainder = ""
                    else:
                        # 5. Fallback dot-split (tránh viết tắt 1 chữ cái)
                        parts = re.split(r"(?<!\b[A-Z])\.\s+", work_text, maxsplit=2)
                        if len(parts) >= 2:
                            authors_part = parts[0].strip()
                            title = parts[1].strip()
                            remainder = parts[2].strip() if len(parts) > 2 else ""
                        else:
                            authors_part = ""
                            title = work_text
                            remainder = ""

        # Làm sạch markdown (**Title**), dấu phẩy/chấm thừa ở title
        if title:
            title = re.sub(r"^\*+|\*+$", "", title).strip()
            title = re.sub(r"^_+|_+$", "", title).strip().rstrip(",.")

        if authors_part:
            authors = self._parse_author_list(authors_part)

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

            # Vancouver: "2020 Mar;25(2):327-355"
            vanc_tail = re.search(
                r"\b((?:19|20)\d{2})(?:\s+[A-Za-z]{3,9})?\s*;\s*(\d+)(?:\(([\w\-]+)\))?\s*:\s*([0-9A-Za-z\-\–]+)",
                clean_remainder,
            )
            if vanc_tail:
                if year is None:
                    year = int(vanc_tail.group(1))
                volume = volume or vanc_tail.group(2)
                issue = issue or vanc_tail.group(3)
                pages = pages or vanc_tail.group(4)

            if year is None:
                year_match = re.search(r"\b((?:19|20)\d{2})\b", clean_remainder)
                if year_match:
                    year = int(year_match.group(1))

            venue_candidate = re.split(
                r",?\s*(?:vol\.|no\.|pp\.|\b(?:19|20)\d{2}\b|doi:|https?:|\[\s*Accessed|\[\s*Online)",
                clean_remainder,
                maxsplit=1,
                flags=re.IGNORECASE,
            )[0].strip().rstrip(",.([:; ")
            if venue_candidate and len(venue_candidate) > 2:
                venue = venue_candidate

        if not year:
            y_match = re.search(r"\b((?:19|20)\d{2})\b", no_url)
            if y_match:
                year = int(y_match.group(1))
            else:
                acc_y = re.search(r"\[Accessed:[^\]]*\b((?:19|20)\d{2})\b[^\]]*\]", text, re.IGNORECASE)
                if acc_y:
                    year = int(acc_y.group(1))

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
            url=url,
        )

    def _parse_apa(
        self,
        raw_text: str,
        fallback_id: str,
        doi: Optional[str],
        url: Optional[str],
        has_explicit_num: bool = False,
    ) -> ReferenceEntry:
        """
        Bóc tách chi tiết entry định dạng APA 7 / Natbib / AAAI / Harvard / MLA / BGDĐT.
        """
        ref_id = fallback_id
        text = raw_text

        # Loại bỏ bullet hoặc số thứ tự ở đầu
        text = re.sub(
            r"^\s*(?:[•▪●○◦\-\–—\*\+]+\s*)?(?:\[\d+\]|\d{1,3}[\.\)]|\(\d{1,3}\))?\s*(?:[•▪●○◦\-\–—\*\+]+\s*)?",
            "",
            text,
        )

        authors: List[str] = []
        year: Optional[int] = None
        year_token: Optional[str] = None
        title: Optional[str] = None
        venue: Optional[str] = None
        volume: Optional[str] = None
        issue: Optional[str] = None
        pages: Optional[str] = None

        year_match = re.search(
            r"[\(\[]((?:19|20)\d{2}[a-z]?|n\.\s*d\.)(?:,\s*[A-Za-z]+\.?(?:\s+\d{1,2}(?:[\-\–]\d{1,2})?)?)?[\)\]]",
            text,
            re.IGNORECASE,
        )
        natbib_match = None if year_match else (self._NATBIB_YEAR_RE.match(text) or self._AAAI_YEAR_RE.match(text))
        mla_match = None if (year_match or natbib_match) else self._MLA_QUOTED_RE.match(text)

        authors_part = ""
        remainder = ""

        if year_match:
            year_str = year_match.group(1).strip()
            digits = re.search(r"\d{4}[a-z]?", year_str)
            if digits:
                year_token = digits.group(0)
                year = int(year_token[:4])
            else:
                year_token = "nd"
            authors_part = re.sub(
                rf"(?<!\b[{LATIN_UPPER_CHARS}])\.\s*$",
                "",
                text[:year_match.start()].strip(),
            )
            remainder = text[year_match.end():].strip().lstrip(".,:; ")
        elif natbib_match:
            authors_part = natbib_match.group(1).strip()
            if re.search(rf"\b[{LATIN_UPPER_CHARS}]$", authors_part):
                authors_part += "."
            else:
                authors_part = authors_part.rstrip(".")
            year_token = natbib_match.group(2).strip()
            year = int(year_token[:4])
            remainder = natbib_match.group(3).strip().lstrip(".,:; ")
        elif mla_match:
            authors_part = mla_match.group(1).strip()
            title = mla_match.group(2).strip().rstrip(",.")
            venue_tail = self._strip_dois_and_urls(mla_match.group(3)).strip()
            y_m = re.search(r"\b((?:19|20)\d{2}[a-z]?)\b", venue_tail)
            if y_m:
                year_token = y_m.group(1)
                year = int(year_token[:4])
            remainder = venue_tail
        else:
            clean_text = self._strip_dois_and_urls(text).strip()
            trailing_m = self._TRAILING_YEAR_RE.search(clean_text)
            if trailing_m:
                year_token = trailing_m.group(1)
                year = int(year_token[:4])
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

        if year_match or natbib_match or mla_match or (authors_part and year is not None):
            if authors_part:
                authors = self._parse_author_list(authors_part)
                if not has_explicit_num and (
                    not fallback_id or fallback_id.isdigit() or fallback_id.lower().startswith("ref") or fallback_id == "1"
                ):
                    first_author = authors[0].split(",")[0].strip() if authors else "Ref"
                    ref_id = f"{first_author}{year_token}" if year_token else first_author

            if mla_match:
                venue_part = remainder
            else:
                title, venue_part = self._split_apa_title_and_venue(remainder)

            if title:
                title = title.strip().rstrip(",.")

            if venue_part:
                clean_vp = self._strip_dois_and_urls(venue_part).strip()
                # Tách pages
                pages_match = re.search(r"(?:pp?\.\s*|tr\.\s*|,\s*|\b)([0-9]+[\-\–][0-9]+)\b", clean_vp, re.I)
                if pages_match:
                    pages = pages_match.group(1)

                # Tách volume(issue)
                vol_iss_match = re.search(r"(?:số\s*)?(\d+)\s*\(([\w\-]+)\)", clean_vp, re.I)
                if vol_iss_match:
                    volume = vol_iss_match.group(1)
                    issue = vol_iss_match.group(2)
                else:
                    vol_match = re.search(r"(?:,\s*|tập\s*)(\d+)\s*,\s*(?:số\s*\d+|[0-9]+[\-\–][0-9]+)", clean_vp, re.I)
                    if vol_match:
                        volume = vol_match.group(1)
                    vol_mla = re.search(r"\bvol\.\s*(\d+)\b", clean_vp, re.I)
                    if vol_mla:
                        volume = volume or vol_mla.group(1)
                    no_mla = re.search(r"\bno\.\s*(\d+)\b", clean_vp, re.I)
                    if no_mla:
                        issue = issue or no_mla.group(1)

                venue_clean = re.split(
                    r",?\s*(?:\d+\s*\(|\bvol\.|\bno\.|\bpp\.|\btr\.|\bsố\b|\btập\b|\bdoi:|https?:|,\s*\d+\s*,|,\s*\d+[\-\–]\d+|,\s*(?:19|20)\d{2}\b)",
                    clean_vp,
                    maxsplit=1,
                    flags=re.IGNORECASE,
                )[0].strip().rstrip(",.([:; ")
                if venue_clean and len(venue_clean) > 2:
                    venue = venue_clean
        else:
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
            url=url,
        )

    def _split_apa_title_and_venue(self, remainder: str) -> Tuple[Optional[str], str]:
        """Split APA/Harvard/BGDĐT remainder cleanly into (title, venue_part)."""
        rem = (remainder or "").strip()
        if not rem:
            return None, ""

        # 1. Harvard single-quoted title ('Title', Journal...) or double-quoted title ("Title", ...)
        sq_m = re.match(r"^['‘]([^'’]{6,})['’]\s*[,\.]?\s*(.*)$", rem)
        if sq_m:
            return sq_m.group(1).strip(), sq_m.group(2).strip()
        dq_m = re.match(r'^["“]([^"”]{6,})["”]\s*[,\.]?\s*(.*)$', rem)
        if dq_m:
            return dq_m.group(1).strip(), dq_m.group(2).strip()

        # 2. Tách trên bản không chứa URL/Truy cập để dấu chấm URL không phá vỡ title
        no_url_rem = self._strip_dois_and_urls(rem).strip()
        no_url_rem = re.sub(r"[\s,;]+$", "", no_url_rem).strip()
        if not no_url_rem:
            return None, ""

        # 3. Chuẩn APA: phân tách bằng dấu chấm (bỏ qua viết tắt như TP.HCM hoặc viết tắt 1 chữ cái)
        safe_rem = no_url_rem.replace("TP.HCM", "TP__HCM").replace("tp.hcm", "tp__hcm")
        title_match = APA_TITLE_VENUE_SPLIT_RE.search(safe_rem)
        if title_match:
            t = title_match.group(1).replace("TP__HCM", "TP.HCM").replace("tp__hcm", "tp.hcm").strip()
            v = title_match.group(2).replace("TP__HCM", "TP.HCM").replace("tp__hcm", "tp.hcm").strip()
            return t, v

        # 4. Chuẩn dấu hỏi kết thúc title ("Is 'consciousness' ambiguous? Journal...")
        q_split = re.match(r"^(.*?\?)\s+(.*)$", no_url_rem)
        if q_split:
            return q_split.group(1).strip(), q_split.group(2).strip()

        # 5. Chuẩn tiếng Việt BGDĐT / dấu phẩy: "Title, Tạp chí..., số 18(3), tr. 10-22"
        comma_parts = [p.strip() for p in safe_rem.split(",") if p.strip()]
        if len(comma_parts) >= 2:
            split_idx = None
            for idx in range(1, len(comma_parts)):
                if self._VENUE_PREFIX_HINT_RE.match(comma_parts[idx]):
                    split_idx = idx
                    break
            if split_idx is None and len(comma_parts) >= 2:
                # Nếu phần sau là tên tạp chí/NXB ngắn viết hoa
                if len(comma_parts[0].split()) >= 4 and len(comma_parts[1].split()) >= 2:
                    split_idx = 1
            if split_idx is not None:
                title_str = ", ".join(comma_parts[:split_idx]).replace("TP__HCM", "TP.HCM").strip()
                venue_str = ", ".join(comma_parts[split_idx:]).replace("TP__HCM", "TP.HCM").strip()
                return title_str, venue_str

        # 6. Fallback dấu chấm đơn giản (không cắt tại TP.HCM hay tr.)
        parts = re.split(r"(?<!\btr)(?<!\bpp)(?<!\bTP)\.\s+", no_url_rem, maxsplit=1)
        t = parts[0].strip()
        v = parts[1].strip() if len(parts) > 1 else ""
        return t, v

    def _parse_generic(
        self,
        raw_text: str,
        fallback_id: str,
        doi: Optional[str],
        url: Optional[str],
    ) -> ReferenceEntry:
        """
        Parser cho trích dẫn tùy hứng (student messy formats):
        - Pure URL / URL-leading: 'https://github.com/...' hoặc 'https://... (VnExpress, 2024)'
        - '"Title" by Author, Venue Year'
        - Dash-separated: 'Author (Year) - Title - Venue/URL'
        - Comma-separated casual: '1) Author, "Title", Venue, Year'
        - '5) Stanford HAI AI Index Report 2024: https://...'
        """
        ref_id = fallback_id
        text = re.sub(
            r"^\s*(?:[•▪●○◦\-\–—\*\+]+\s*)?(?:\[\d+\]|\d{1,3}[\.\)]|\(\d{1,3}\))?\s*(?:[•▪●○◦\-\–—\*\+]+\s*)?",
            "",
            raw_text,
        ).strip()

        clean_no_url = self._strip_dois_and_urls(text).strip()
        year: Optional[int] = None
        y_match = re.search(r"\b((?:19|20)\d{2})\b", clean_no_url)
        if y_match:
            year = int(y_match.group(1))

        authors: List[str] = []
        title: Optional[str] = None
        venue: Optional[str] = None

        # 1. URL ở đầu dòng (ví dụ: "https://github.com/..." hoặc "https://vnexpress.net/... (VnExpress, 2024)")
        if re.match(r"^https?://", text, re.IGNORECASE):
            paren_m = re.search(r"\(([^()]{2,80})\)", clean_no_url)
            if paren_m:
                inside = paren_m.group(1).strip()
                auth_only = re.sub(r",?\s*\b(?:19|20)\d{2}[a-z]?\b", "", inside).strip(" ,")
                if auth_only:
                    authors = self._parse_author_list(auth_only)
                leftover = re.sub(r"\([^()]*\)", "", clean_no_url).strip(" .,-:")
                title = leftover if leftover else self._title_from_url(url or text)
            else:
                title = clean_no_url if len(clean_no_url) > 4 else self._title_from_url(url or text)
            if authors and year and (not fallback_id or fallback_id.isdigit() or fallback_id.lower().startswith("ref")):
                ref_id = f"{authors[0]}{year}"
            return ReferenceEntry(
                ref_id=ref_id, raw_text=raw_text, style=CitationStyle.UNKNOWN,
                authors=authors, year=year, title=title, venue=venue, doi=doi, url=url,
            )

        # 2. '"Title" by Author[, Venue Year]'
        by_m = re.match(r'^["“]([^"”]+)["”]\s+by\s+(.+)$', clean_no_url, re.IGNORECASE)
        if by_m:
            title = by_m.group(1).strip()
            rest = by_m.group(2).strip()
            parts = [p.strip() for p in rest.split(",") if p.strip()]
            if parts:
                authors = self._parse_author_list(parts[0])
            if len(parts) >= 2:
                v_cand = re.sub(r"\b(?:19|20)\d{2}\b", "", ", ".join(parts[1:])).strip(" ,.")
                if v_cand:
                    venue = v_cand
            return ReferenceEntry(
                ref_id=ref_id, raw_text=raw_text, style=CitationStyle.UNKNOWN,
                authors=authors, year=year, title=title, venue=venue, doi=doi, url=url,
            )

        # 3. Dash-separated: "Author [(Year)] - Title [(Year)] [- Venue]"
        if re.search(r"\s+[-–—]\s+", clean_no_url):
            segs = [s.strip(" .") for s in re.split(r"\s+[-–—]\s+", clean_no_url) if s.strip(" .")]
            if len(segs) >= 2:
                seg0 = re.sub(r"\(\s*(?:19|20)\d{2}[a-z]?\s*\)", "", segs[0]).strip()
                seg0 = re.sub(r"\s+(?:19|20)\d{2}[a-z]?\s*$", "", seg0).strip()
                if seg0:
                    authors = self._parse_author_list(seg0)
                seg1 = re.sub(r"\(\s*(?:19|20)\d{2}[a-z]?\s*\)", "", segs[1]).strip()
                title = seg1 or segs[1]
                if len(segs) >= 3:
                    seg2 = re.sub(r"\(\s*(?:19|20)\d{2}[a-z]?\s*\)", "", segs[2]).strip()
                    seg2 = re.sub(r"\s*\b(?:19|20)\d{2}\b\s*$", "", seg2).strip(" ,.")
                    if seg2:
                        venue = seg2
                return ReferenceEntry(
                    ref_id=ref_id, raw_text=raw_text, style=CitationStyle.UNKNOWN,
                    authors=authors, year=year, title=title, venue=venue, doi=doi, url=url,
                )

        # 4. Ngoặc kép trong câu tùy hứng ("Title")
        quote_m = re.search(r'["“]([^"”]+)["”]', clean_no_url)
        if quote_m:
            title = quote_m.group(1).strip()
            before = clean_no_url[:quote_m.start()].strip(" ,.")
            if before:
                authors = self._parse_author_list(before)
            after = re.sub(r"\b(?:19|20)\d{2}\b", "", clean_no_url[quote_m.end():]).strip(" ,.")
            if after:
                venue = after
            return ReferenceEntry(
                ref_id=ref_id, raw_text=raw_text, style=CitationStyle.UNKNOWN,
                authors=authors, year=year, title=title, venue=venue, doi=doi, url=url,
            )

        # 5. Comma-separated casual: "Author [và cộng sự], Title, [Venue,] Year"
        comma_parts = [p.strip(" .") for p in clean_no_url.split(",") if p.strip(" .")]
        if len(comma_parts) >= 2 and re.match(rf"^[{LATIN_UPPER_CHARS}]", comma_parts[0]):
            authors = self._parse_author_list(comma_parts[0])
            mid = [re.sub(r"\b(?:19|20)\d{2}\b", "", p).strip() for p in comma_parts[1:]]
            mid = [p for p in mid if p]
            if mid:
                title = mid[0]
                if len(mid) >= 2:
                    venue = ", ".join(mid[1:])
            return ReferenceEntry(
                ref_id=ref_id, raw_text=raw_text, style=CitationStyle.UNKNOWN,
                authors=authors, year=year, title=title, venue=venue, doi=doi, url=url,
            )

        # 6. Title + Year + ": URL" (ví dụ: "Stanford HAI AI Index Report 2024: https://...")
        stripped_title = re.sub(r"[\s:,\-]+$", "", clean_no_url)
        stripped_title = re.sub(r"\s+\b(?:19|20)\d{2}\b\s*$", "", stripped_title).strip()
        for org_prefix in ("Stanford HAI", "Mozilla MDN Web Docs", "OpenAI", "HuggingFace"):
            if stripped_title.lower().startswith(org_prefix.lower() + " "):
                authors = [org_prefix]
                title = stripped_title[len(org_prefix):].strip(" :-")
                break
        if title is None:
            title = stripped_title or (self._title_from_url(url) if url else raw_text)

        return ReferenceEntry(
            ref_id=ref_id,
            raw_text=raw_text,
            style=CitationStyle.UNKNOWN,
            authors=authors,
            year=year,
            title=title,
            venue=venue,
            doi=doi,
            url=url,
        )

    @staticmethod
    def _title_from_url(raw_url: Optional[str]) -> str:
        if not raw_url:
            return ""
        parsed = urlparse(raw_url.strip())
        host = parsed.netloc.removeprefix("www.")
        path = parsed.path.strip("/")
        if path:
            return f"{host}/{path}" if "github.com" in host else path.split("/")[-1]
        return host or raw_url

    # =========================================================================
    # HELPERS
    # =========================================================================

    def _parse_author_list(self, raw_authors: str) -> List[str]:
        """
        Chuẩn hóa danh sách tên tác giả thành List[str].
        """
        text = raw_authors.strip()
        text = re.sub(r"^\s*[•▪●○◦\-\–—\*\+]+\s*", "", text)
        # Loại bỏ dấu ba chấm APA 7 ('... &' -> '&')
        text = re.sub(r",?\s*(?:\.\.\.|…)\s*", ", ", text)
        # Loại bỏ hậu tố 'et al.', 'et all', 'and/en/und others', 'và cs.' ở cuối chuỗi tác giả
        text = re.sub(
            r"(?:,?\s+(?:and|&|en|und|et|và)\s+(?:others|andere|cs\.?|cộng\s+sự)\.?|,?\s+et\s+all?\.?|,?\s+et\s+alii\.?|,?\s+u\.\s*a\.?)\s*$",
            "",
            text,
            flags=re.IGNORECASE,
        ).strip()
        text = re.sub(r",\s*$", "", text)
        text = re.sub(rf"(?<!\b[{LATIN_UPPER_CHARS}])\.\s*$", "", text)
        if not text:
            return []

        # Nếu là tên cơ quan/tổ chức đơn lẻ ("Bộ Giáo dục và Đào tạo", "World Health Organization") -> giữ nguyên
        low_text = text.lower()
        if any(low_text.startswith(p) for p in self._CORPORATE_PREFIXES) and ";" not in text and "," not in text:
            return [text]

        # Nếu phân tách bằng dấu chấm phẩy (;)
        if ";" in text:
            raw_semi = [p.strip() for p in text.split(";") if p.strip()]
            if len(raw_semi) >= 2:
                cleaned_semi: List[str] = []
                for p in raw_semi:
                    p = re.sub(r"^(?:and|&|và|en|und)\s+", "", p, flags=re.IGNORECASE).strip()
                    p = re.sub(r"(?:,?\s+et\s+all?\.?|,?\s+và\s+cs\.?)\s*$", "", p, flags=re.IGNORECASE).strip()
                    p = re.sub(rf"(?<!\b[{LATIN_UPPER_CHARS}])\.\s*$", "", p).strip()
                    if p and p not in ("...", "…"):
                        cleaned_semi.append(p)
                return cleaned_semi

        # Phân tách theo liên từ đa ngôn ngữ
        chunks_ci = re.split(r"(?:,\s*|\s+)(?:and|&|và)\s+", text, flags=re.IGNORECASE)
        major_chunks: List[str] = []
        for ch in chunks_ci:
            major_chunks.extend(re.split(r"(?:,\s*|\s+)(?:en|und|et(?!\s+all?\b))\s+", ch))
        authors: List[str] = []

        _placeholder_re = re.compile(r"^(?:others|andere|et\s+all?\.?|cs\.?|cộng\s+sự|\.\.\.|…)$", re.IGNORECASE)

        def _clean_part(part: str) -> str:
            p = part.strip().rstrip(",")
            p = re.sub(r"^[•▪●○◦\-\–—\*\+]+\s*", "", p)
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
                is_p2_initials = bool(
                    re.match(
                        rf"^[{LATIN_UPPER_CHARS}](?:\.[{LATIN_UPPER_CHARS}]\.?|\.|\s[{LATIN_UPPER_CHARS}]\.?)*$",
                        p2,
                    )
                )
                is_p1_single = len(p1_words) == 1 or (
                    len(p1_words) >= 2 and p1_words[0].lower() in {
                        "van", "von", "de", "del", "der", "da", "di", "le", "la", "al", "el", "bin", "ibn", "o'connor"
                    }
                )
                if is_p2_initials or (is_p1_single and len(p2_words) <= 2):
                    authors.append(f"{p1}, {p2}")
                else:
                    authors.append(p1)
                    authors.append(p2)
            else:
                i = 0
                while i < len(raw_parts):
                    p = raw_parts[i]
                    if i + 1 < len(raw_parts):
                        next_p = raw_parts[i + 1]
                        is_next_initials = bool(
                            re.match(
                                rf"^[{LATIN_UPPER_CHARS}](?:\.[{LATIN_UPPER_CHARS}]\.?|\.|\s[{LATIN_UPPER_CHARS}]\.?)*$",
                                next_p,
                            )
                        )
                        p_words = p.split()
                        next_words = next_p.split()
                        is_p_single = len(p_words) == 1 or (
                            len(p_words) >= 2 and p_words[0].lower() in {
                                "van", "von", "de", "del", "der", "da", "di", "le", "la", "al", "el", "bin", "ibn"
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
        """Trích xuất và chuẩn hóa DOI / arXiv / URL."""
        doi = None
        url = None

        doi_match = self.DOI_REGEX.search(text)
        if doi_match:
            raw_doi = doi_match.group(1).strip()
            clean_doi = re.sub(r"[\.,;>\)\]]+$", "", raw_doi)
            doi = clean_doi
            url = f"https://doi.org/{clean_doi}"

        if not doi:
            arxiv_match = self.ARXIV_REGEX.search(text)
            if arxiv_match:
                arxiv_id = arxiv_match.group(1).strip()
                doi = f"10.48550/arXiv.{arxiv_id}"
                url = f"https://arxiv.org/abs/{arxiv_id}"

        if not url:
            url_match = self.URL_REGEX.search(text)
            if url_match:
                raw_u = url_match.group(1).strip()
                clean_u = re.sub(r"[\.,;>\)\]]+$", "", raw_u)
                url = clean_u

        return doi, url

    def _preprocess_text(self, text: str) -> str:
        """Làm sạch ký tự Unicode, LaTeX spacing diacritics, và gộp dấu gạch nối ngắt dòng."""
        res = normalize_academic_text(text, join_hyphens=True)
        res = re.sub(r"[ \t]+", " ", res)
        return res
