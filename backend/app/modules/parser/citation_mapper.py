"""
Module ghép cặp (Bipartite Mapping) giữa In-text Citation và danh mục References.

Hỗ trợ:
1. IEEE / Numbered Direct Mapping: [N], (N) -> ref_id "N".
2. APA / Harvard / Author-Date Fuzzy Matching: (author_key, year, suffix, coauthors, acronyms).
3. Mixed-style Hybrid Routing: tự động định tuyến từng citation trong tài liệu hỗn hợp.
4. Ghost Citation Detection (Type 4): Forward Ghost & Backward Orphan.
"""

import re
from typing import List, Optional, Dict, Set, Tuple

from pydantic import BaseModel, Field

from backend.app.schemas.citation import CitationStyle, ReferenceEntry, InTextCitation
from backend.app.modules.parser.intext_parser import ParsedCitationInfo


class GhostCitationWarning(BaseModel):
    """Cảnh báo Trích dẫn ma (Hallucination Type 4)."""
    citation_id: str = Field(..., description="ID của citation hoặc reference liên quan")
    marker: str = Field(default="", description="Ký hiệu trích dẫn gốc")
    claim_sentence: str = Field(default="", description="Câu ngữ cảnh")
    direction: str = Field(..., description="FORWARD hoặc BACKWARD")
    description: str = Field(..., description="Mô tả chi tiết về lỗi ghost citation")


class MappingResult(BaseModel):
    """Kết quả tổng hợp của quá trình ghép cặp citation."""
    mapped_citations: List[InTextCitation] = Field(default_factory=list)
    ghost_citations: List[InTextCitation] = Field(default_factory=list)
    orphan_references: List[ReferenceEntry] = Field(default_factory=list)
    ghost_warnings: List[GhostCitationWarning] = Field(default_factory=list)
    total_in_text: int = 0
    total_references: int = 0
    mapping_rate: float = 0.0


class CitationMapper:
    """Ghép cặp in-text citation với reference entries và phát hiện ghost citations."""

    APA_MATCH_THRESHOLD = 0.5
    _ACRONYM_STOPWORDS = frozenset({"of", "the", "and", "for", "in", "on", "to", "a", "an", "và", "của", "cho"})

    def map_citations(
        self,
        parsed_citations: List[ParsedCitationInfo],
        reference_entries: List[ReferenceEntry],
        style: CitationStyle = CitationStyle.UNKNOWN,
    ) -> MappingResult:
        """Ghép cặp in-text citations với reference entries (hỗ trợ cả pure & mixed styles)."""
        if not parsed_citations:
            return MappingResult(
                orphan_references=list(reference_entries),
                ghost_warnings=[
                    GhostCitationWarning(
                        citation_id=ref.ref_id,
                        marker=f"[{ref.ref_id}]" if ref.style == CitationStyle.IEEE else ref.ref_id,
                        direction="BACKWARD",
                        description=(
                            f"Reference '{ref.ref_id}' tồn tại trong danh mục nhưng "
                            f"không bao giờ được trích dẫn trong thân bài."
                        ),
                    )
                    for ref in reference_entries
                ],
                total_references=len(reference_entries),
            )

        ref_index = self._build_ref_index(reference_entries)

        mapped: List[InTextCitation] = []
        ghosts: List[InTextCitation] = []

        for info in parsed_citations:
            if info.ieee_ref_number is not None:
                m_cits, g_cits = self._match_ieee([info], ref_index)
            elif info.apa_author_key is not None or style == CitationStyle.APA:
                m_cits, g_cits = self._match_apa([info], reference_entries, ref_index)
            else:
                m_cits, g_cits = self._match_ieee([info], ref_index)
            mapped.extend(m_cits)
            ghosts.extend(g_cits)

        cited_ref_ids: Set[str] = {
            cit.matched_ref_id for cit in mapped if cit.matched_ref_id
        }
        orphans = [
            ref for ref in reference_entries
            if ref.ref_id not in cited_ref_ids
        ]

        warnings = self._generate_warnings(ghosts, orphans)
        total = len(parsed_citations)
        rate = len(mapped) / total if total > 0 else 0.0

        return MappingResult(
            mapped_citations=mapped,
            ghost_citations=ghosts,
            orphan_references=orphans,
            ghost_warnings=warnings,
            total_in_text=total,
            total_references=len(reference_entries),
            mapping_rate=round(rate, 4),
        )

    # =========================================================================
    # IEEE DIRECT MAPPING
    # =========================================================================

    def _match_ieee(
        self,
        parsed: List[ParsedCitationInfo],
        ref_index: Dict[str, ReferenceEntry],
    ) -> Tuple[List[InTextCitation], List[InTextCitation]]:
        mapped: List[InTextCitation] = []
        ghosts: List[InTextCitation] = []

        for info in parsed:
            cit = info.citation.model_copy()
            ref_num = info.ieee_ref_number
            ref_id_str = str(ref_num) if ref_num is not None else cit.matched_ref_id

            if ref_id_str and ref_id_str in ref_index:
                cit.matched_ref_id = ref_index[ref_id_str].ref_id
                cit.confidence = 1.0
                mapped.append(cit)
            else:
                cit.matched_ref_id = None
                cit.confidence = 0.0
                ghosts.append(cit)

        return mapped, ghosts

    # =========================================================================
    # APA FUZZY MATCHING
    # =========================================================================

    def _match_apa(
        self,
        parsed: List[ParsedCitationInfo],
        references: List[ReferenceEntry],
        ref_index: Dict[str, ReferenceEntry],
    ) -> Tuple[List[InTextCitation], List[InTextCitation]]:
        mapped: List[InTextCitation] = []
        ghosts: List[InTextCitation] = []

        for info in parsed:
            cit = info.citation.model_copy()
            author_key = info.apa_author_key
            year_str = info.apa_year

            if not author_key:
                cit.matched_ref_id = None
                cit.confidence = 0.0
                ghosts.append(cit)
                continue

            best_ref_id: Optional[str] = None
            best_score: float = 0.0

            for ref in references:
                score = self._compute_apa_match_score(
                    author_key, year_str, ref, in_text_coauthors=info.apa_coauthors
                )
                if score > best_score:
                    best_score = score
                    best_ref_id = ref.ref_id

            if best_ref_id and best_score >= self.APA_MATCH_THRESHOLD:
                cit.matched_ref_id = best_ref_id
                cit.confidence = round(min(best_score, 1.0), 3)
                mapped.append(cit)
            else:
                cit.matched_ref_id = None
                cit.confidence = round(min(best_score, 1.0), 3) if best_score > 0 else 0.0
                ghosts.append(cit)

        return mapped, ghosts

    def _compute_apa_match_score(
        self,
        in_text_author: str,
        in_text_year: Optional[str],
        ref: ReferenceEntry,
        in_text_coauthors: Optional[List[str]] = None,
    ) -> float:
        """
        Tính điểm so khớp giữa in-text citation (author, year, coauthors) và ReferenceEntry.
        """
        score = 0.0
        in_folded = self._fold_diacritics(in_text_author or "")

        # --- 1. So khớp tác giả ---
        if ref.authors:
            first_ref_author = ref.authors[0]
            ref_surname = self._extract_surname(first_ref_author)

            if ref_surname and in_text_author:
                in_lower = in_text_author.lower()
                ref_lower = ref_surname.lower()

                ref_folded = self._fold_diacritics(ref_lower)
                first_ref_folded = self._fold_diacritics(first_ref_author.strip())
                in_tokens = in_folded.split()
                ref_tokens = first_ref_folded.split()
                has_comma_format = "," in first_ref_author
                vn_family_folded = (
                    ref_tokens[0]
                    if not has_comma_format and ref_tokens
                    else ""
                )
                in_first_word_folded = in_tokens[0] if in_tokens else ""

                same_vn_family_only = (
                    not has_comma_format
                    and len(in_tokens) >= 2
                    and len(ref_tokens) >= 2
                    and in_first_word_folded == vn_family_folded
                    and in_folded != first_ref_folded
                    and in_tokens[-1] != ref_tokens[-1]
                )

                if (
                    in_lower == ref_lower
                    or (
                        in_folded
                        and (
                            in_folded == ref_folded
                            or in_folded == first_ref_folded
                            or (not same_vn_family_only and in_folded == vn_family_folded)
                            or (not same_vn_family_only and len(in_tokens) >= 2 and in_first_word_folded in {ref_folded, vn_family_folded})
                            or (len(in_tokens) >= 2 and in_tokens[-1] == ref_folded and not same_vn_family_only)
                        )
                    )
                ):
                    score += 0.55
                elif same_vn_family_only:
                    score += 0.20
                elif self._matches_corporate_acronym(in_text_author, first_ref_author):
                    score += 0.52
                elif in_lower in ref_lower or ref_lower in in_lower:
                    score += 0.35
                elif self._levenshtein_ratio(in_folded, ref_folded) >= 0.8:
                    score += 0.30
        elif in_folded and len(in_folded) >= 4:
            # Fallback cho ad-hoc entry không bóc được authors riêng
            raw_head_folded = self._fold_diacritics(ref.raw_text[:100])
            if re.search(rf"\b{re.escape(in_folded)}\b", raw_head_folded):
                score += 0.35

        # --- 2. So khớp năm (và phân biệt hậu tố 'a'/'b') ---
        if in_text_year and ref.year:
            in_year_m = re.match(r"(\d{4})([a-z])?$", in_text_year.strip(), re.IGNORECASE)
            if in_year_m and int(in_year_m.group(1)) == ref.year:
                in_suf = (in_year_m.group(2) or "").lower()
                ref_suf = self._extract_year_suffix(ref)
                if in_suf and ref_suf:
                    if in_suf == ref_suf:
                        score += 0.40
                    else:
                        score -= 0.25
                else:
                    score += 0.35

        # --- 3. Tie-breaker: đồng tác giả (apa_coauthors) ---
        if in_text_coauthors and len(ref.authors) > 1:
            ref_co_tokens: Set[str] = set()
            for co in ref.authors[1:]:
                sn = self._extract_surname(co)
                if sn:
                    ref_co_tokens.add(self._fold_diacritics(sn))
                for tok in self._fold_diacritics(co).split():
                    if len(tok) >= 2:
                        ref_co_tokens.add(tok)
            co_matched = False
            for in_co in in_text_coauthors:
                in_co_f = self._fold_diacritics(in_co)
                if in_co_f in ref_co_tokens or any(t in ref_co_tokens for t in in_co_f.split() if len(t) >= 2):
                    score += 0.15
                    co_matched = True
                    break
            if not co_matched and ref_co_tokens:
                score -= 0.10

        # --- 4. Bonus: khớp ref_id ---
        if in_text_author and ref.ref_id:
            if in_text_author.lower() in ref.ref_id.lower() or in_folded in self._fold_diacritics(ref.ref_id):
                score += 0.10

        return max(0.0, score)

    @classmethod
    def _matches_corporate_acronym(cls, in_text_author: str, ref_author: str) -> bool:
        """Match abbreviations like 'WHO' against 'World Health Organization'."""
        token = in_text_author.strip()
        if not re.fullmatch(r"[A-ZĐ]{2,8}", token):
            return False
        words = [
            w for w in re.findall(r"[A-Za-zÀ-ỹ]+", ref_author)
            if w.lower() not in cls._ACRONYM_STOPWORDS
        ]
        if len(words) < 2:
            return False
        initials = "".join(cls._fold_diacritics(w)[0].upper() for w in words if cls._fold_diacritics(w))
        return token.upper() == initials

    @staticmethod
    def _extract_year_suffix(ref: ReferenceEntry) -> str:
        """Extract disambiguating year suffix like 'a' or 'b' from ref_id or raw_text."""
        if ref.year is None:
            return ""
        m_id = re.search(rf"{ref.year}([a-z])\b", ref.ref_id or "", re.IGNORECASE)
        if m_id:
            return m_id.group(1).lower()
        m_raw = re.search(rf"[\(\s]{ref.year}([a-z])[\)\.,]", ref.raw_text or "", re.IGNORECASE)
        if m_raw:
            return m_raw.group(1).lower()
        return ""

    # =========================================================================
    # SURNAME EXTRACTION
    # =========================================================================

    @staticmethod
    def _extract_surname(author_str: str) -> Optional[str]:
        if not author_str or not author_str.strip():
            return None

        author = author_str.strip()

        if ',' in author:
            surname = author.split(',')[0].strip()
            return surname if surname else None

        parts = author.split()
        if not parts:
            return None

        if len(parts) >= 2 and all(
            len(p.rstrip('.')) <= 2 and p[0].isupper()
            for p in parts[:-1]
        ):
            return parts[-1]

        lowercase_prefixes = {'van', 'von', 'de', 'del', 'der', 'den', 'da', 'di', 'el', 'al', 'la', 'le'}
        if parts[0].lower() in lowercase_prefixes:
            return ' '.join(parts)

        return parts[-1]

    # =========================================================================
    # FUZZY STRING MATCHING
    # =========================================================================

    @staticmethod
    def _fold_diacritics(text: str) -> str:
        """Chuẩn hóa bỏ dấu tiếng Việt / Unicode / LaTeX spacing diacritics."""
        from backend.app.core.text_utils import fold_diacritics
        return fold_diacritics(text).lower()

    @staticmethod
    def _levenshtein_ratio(s1: str, s2: str) -> float:
        if s1 == s2:
            return 1.0
        if not s1 or not s2:
            return 0.0

        len1, len2 = len(s1), len(s2)
        prev = list(range(len2 + 1))
        curr = [0] * (len2 + 1)

        for i in range(1, len1 + 1):
            curr[0] = i
            for j in range(1, len2 + 1):
                cost = 0 if s1[i - 1] == s2[j - 1] else 1
                curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
            prev, curr = curr, prev

        distance = prev[len2]
        return 1.0 - (distance / max(len1, len2))

    # =========================================================================
    # GHOST CITATION WARNINGS & HELPERS
    # =========================================================================

    def _generate_warnings(
        self,
        ghost_citations: List[InTextCitation],
        orphan_references: List[ReferenceEntry],
    ) -> List[GhostCitationWarning]:
        warnings: List[GhostCitationWarning] = []

        for cit in ghost_citations:
            warnings.append(GhostCitationWarning(
                citation_id=cit.citation_id,
                marker=cit.marker,
                claim_sentence=cit.claim_sentence,
                direction="FORWARD",
                description=(
                    f"Trích dẫn ma (Forward Ghost): Marker '{cit.marker}' xuất hiện "
                    f"trong thân bài nhưng KHÔNG tìm thấy reference tương ứng "
                    f"trong danh mục tài liệu tham khảo. "
                    f"Đây có thể là dấu hiệu của hallucination Type 4."
                ),
            ))

        for ref in orphan_references:
            marker = f"[{ref.ref_id}]" if ref.style == CitationStyle.IEEE else ref.ref_id
            title_snippet = ref.title[:80] + "..." if ref.title and len(ref.title) > 80 else (ref.title or "N/A")

            warnings.append(GhostCitationWarning(
                citation_id=ref.ref_id,
                marker=marker,
                claim_sentence="",
                direction="BACKWARD",
                description=(
                    f"Reference không được trích dẫn (Backward Ghost): "
                    f"Mục '{ref.ref_id}' (Title: \"{title_snippet}\") "
                    f"tồn tại trong danh mục References nhưng không bao giờ "
                    f"được trích dẫn trong thân bài."
                ),
            ))

        return warnings

    @staticmethod
    def _build_ref_index(references: List[ReferenceEntry]) -> Dict[str, ReferenceEntry]:
        """Xây dựng dictionary tra cứu nhanh: ref_id (và số thứ tự đầu dòng nếu có) -> ReferenceEntry."""
        index: Dict[str, ReferenceEntry] = {}
        num_prefix_re = re.compile(r"^\s*(?:\[(\d{1,3})\]|(\d{1,3})[\.\)]|\((\d{1,3})\))\s+")
        for ref in references:
            index[ref.ref_id] = ref
            stripped = ref.ref_id.lstrip("0")
            if stripped and stripped != ref.ref_id:
                index[stripped] = ref
            m = num_prefix_re.match(ref.raw_text or "")
            if m:
                num_key = next((g for g in m.groups() if g), None)
                if num_key and num_key not in index:
                    index[num_key] = ref
        return index

    @staticmethod
    def _infer_style(parsed: List[ParsedCitationInfo]) -> CitationStyle:
        ieee_count = sum(1 for p in parsed if p.ieee_ref_number is not None)
        apa_count = sum(1 for p in parsed if p.apa_author_key is not None)

        if ieee_count > apa_count:
            return CitationStyle.IEEE
        elif apa_count > 0:
            return CitationStyle.APA

        return CitationStyle.UNKNOWN
