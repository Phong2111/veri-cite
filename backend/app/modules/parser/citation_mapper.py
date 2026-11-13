"""
Module ghép cặp (Bipartite Mapping) giữa In-text Citation và danh mục References.

Thuật toán:
1. **IEEE (Direct Mapping):** Số trong ngoặc vuông [N] → ref_id "N" trong References.
   Hoàn toàn deterministic, confidence = 1.0.

2. **APA (Fuzzy Matching):** So khớp (author_key, year) từ in-text citation
   với (authors, year) của từng ReferenceEntry. Sử dụng surname matching +
   year matching với điểm số tin cậy (confidence).

3. **Ghost Citation Detection (Type 4):**
   - Forward Ghost: Citation xuất hiện trong thân bài nhưng KHÔNG tồn tại trong References.
   - Backward Ghost (Orphan): Reference tồn tại trong References nhưng KHÔNG bao giờ
     được trích dẫn trong thân bài.
"""

import re
import unicodedata
from typing import List, Optional, Dict, Set, Tuple

from pydantic import BaseModel, Field

from backend.app.schemas.citation import CitationStyle, ReferenceEntry, InTextCitation
from backend.app.modules.parser.intext_parser import ParsedCitationInfo


# =============================================================================
# RESULT DATA STRUCTURES
# =============================================================================

class GhostCitationWarning(BaseModel):
    """
    Cảnh báo Trích dẫn ma (Hallucination Type 4).

    Attributes:
        citation_id: ID của citation liên quan (hoặc ref_id nếu là orphan).
        marker: Ký hiệu trích dẫn (ví dụ: [99], (Smith, 2025)).
        claim_sentence: Câu ngữ cảnh chứa citation (rỗng nếu là orphan reference).
        direction: "FORWARD" (in-text → không có ref) hoặc "BACKWARD" (ref → không có in-text).
        description: Mô tả chi tiết về lỗi.
    """
    citation_id: str = Field(..., description="ID của citation hoặc reference liên quan")
    marker: str = Field(default="", description="Ký hiệu trích dẫn gốc")
    claim_sentence: str = Field(default="", description="Câu ngữ cảnh")
    direction: str = Field(..., description="FORWARD hoặc BACKWARD")
    description: str = Field(..., description="Mô tả chi tiết về lỗi ghost citation")


class MappingResult(BaseModel):
    """
    Kết quả tổng hợp của quá trình ghép cặp citation.

    Attributes:
        mapped_citations: Danh sách InTextCitation đã ghép thành công (matched_ref_id != None).
        ghost_citations: Danh sách InTextCitation không tìm thấy reference tương ứng (Forward Ghost).
        orphan_references: Danh sách ReferenceEntry không bao giờ được trích dẫn (Backward Ghost).
        ghost_warnings: Danh sách cảnh báo chi tiết cho tất cả ghost citations.
        total_in_text: Tổng số in-text citations được parse.
        total_references: Tổng số reference entries.
        mapping_rate: Tỉ lệ ghép thành công (0.0 - 1.0).
    """
    mapped_citations: List[InTextCitation] = Field(default_factory=list)
    ghost_citations: List[InTextCitation] = Field(default_factory=list)
    orphan_references: List[ReferenceEntry] = Field(default_factory=list)
    ghost_warnings: List[GhostCitationWarning] = Field(default_factory=list)
    total_in_text: int = 0
    total_references: int = 0
    mapping_rate: float = 0.0


# =============================================================================
# MAIN MAPPER CLASS
# =============================================================================

class CitationMapper:
    """
    Ghép cặp in-text citation với reference entries và phát hiện ghost citations.

    Quy trình:
    1. Nhận danh sách ParsedCitationInfo (từ InTextParser) và ReferenceEntry (từ ReferenceListParser).
    2. Tùy theo style, áp dụng Direct Mapping (IEEE) hoặc Fuzzy Matching (APA).
    3. Phân loại kết quả: matched, ghost (forward), orphan (backward).
    4. Sinh cảnh báo GhostCitationWarning cho mỗi anomaly.
    """

    # Ngưỡng confidence tối thiểu để chấp nhận một APA match
    APA_MATCH_THRESHOLD = 0.5

    # =========================================================================
    # PUBLIC API
    # =========================================================================

    def map_citations(
        self,
        parsed_citations: List[ParsedCitationInfo],
        reference_entries: List[ReferenceEntry],
        style: CitationStyle = CitationStyle.UNKNOWN,
    ) -> MappingResult:
        """
        Ghép cặp in-text citations với reference entries.

        Args:
            parsed_citations: Danh sách ParsedCitationInfo từ InTextParser.parse().
            reference_entries: Danh sách ReferenceEntry từ ReferenceListParser.parse_references().
            style: Phong cách trích dẫn. Nếu UNKNOWN, tự nhận diện từ metadata.

        Returns:
            MappingResult chứa mapped/ghost/orphan citations và cảnh báo.
        """
        if not parsed_citations:
            # Không có in-text citation nào → tất cả references là orphan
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

        # Auto-detect style từ metadata nếu cần
        if style == CitationStyle.UNKNOWN:
            style = self._infer_style(parsed_citations)

        # Xây dựng index tra cứu nhanh cho references
        ref_index = self._build_ref_index(reference_entries)

        # Áp dụng thuật toán matching phù hợp
        if style == CitationStyle.IEEE:
            mapped, ghosts = self._match_ieee(parsed_citations, ref_index)
        elif style == CitationStyle.APA:
            mapped, ghosts = self._match_apa(parsed_citations, reference_entries, ref_index)
        else:
            # Thử IEEE trước (nếu có ieee_ref_number), nếu không thì APA
            has_ieee = any(p.ieee_ref_number is not None for p in parsed_citations)
            if has_ieee:
                mapped, ghosts = self._match_ieee(parsed_citations, ref_index)
            else:
                mapped, ghosts = self._match_apa(
                    parsed_citations, reference_entries, ref_index
                )

        # Phát hiện orphan references (backward ghost)
        cited_ref_ids: Set[str] = {
            cit.matched_ref_id for cit in mapped if cit.matched_ref_id
        }
        orphans = [
            ref for ref in reference_entries
            if ref.ref_id not in cited_ref_ids
        ]

        # Sinh cảnh báo chi tiết
        warnings = self._generate_warnings(ghosts, orphans)

        # Tính mapping rate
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
        """
        Ghép cặp trực tiếp IEEE: số trong ngoặc vuông → ref_id.

        Deterministic, không cần fuzzy matching.
        [1] → ref_id "1", [3] → ref_id "3".
        """
        mapped: List[InTextCitation] = []
        ghosts: List[InTextCitation] = []

        for info in parsed:
            cit = info.citation.model_copy()
            ref_num = info.ieee_ref_number
            ref_id_str = str(ref_num) if ref_num is not None else cit.matched_ref_id

            if ref_id_str and ref_id_str in ref_index:
                # ✅ Match thành công
                cit.matched_ref_id = ref_id_str
                cit.confidence = 1.0
                mapped.append(cit)
            else:
                # ❌ Ghost citation (forward): marker tồn tại nhưng ref không có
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
        """
        Ghép cặp APA bằng Fuzzy Matching: so khớp (author_key, year)
        với danh sách tác giả và năm xuất bản của từng reference.

        Thuật toán:
        1. Với mỗi in-text citation, tính điểm so khớp với TẤT CẢ references.
        2. Chọn reference có điểm cao nhất (nếu vượt ngưỡng threshold).
        3. Cho phép nhiều in-text citation cùng trỏ đến một reference (N:1 mapping).
        """
        mapped: List[InTextCitation] = []
        ghosts: List[InTextCitation] = []

        for info in parsed:
            cit = info.citation.model_copy()
            author_key = info.apa_author_key
            year_str = info.apa_year

            if not author_key:
                # Không có author key → ghost
                cit.matched_ref_id = None
                cit.confidence = 0.0
                ghosts.append(cit)
                continue

            # Tính điểm so khớp với từng reference
            best_ref_id: Optional[str] = None
            best_score: float = 0.0

            for ref in references:
                score = self._compute_apa_match_score(
                    author_key, year_str, ref
                )
                if score > best_score:
                    best_score = score
                    best_ref_id = ref.ref_id

            if best_ref_id and best_score >= self.APA_MATCH_THRESHOLD:
                cit.matched_ref_id = best_ref_id
                cit.confidence = round(best_score, 3)
                mapped.append(cit)
            else:
                cit.matched_ref_id = None
                cit.confidence = round(best_score, 3) if best_score > 0 else 0.0
                ghosts.append(cit)

        return mapped, ghosts

    def _compute_apa_match_score(
        self,
        in_text_author: str,
        in_text_year: Optional[str],
        ref: ReferenceEntry,
    ) -> float:
        """
        Tính điểm so khớp giữa in-text citation (author, year) và một ReferenceEntry.

        Hệ số:
        - Khớp họ tác giả đầu tiên (exact):     0.55
        - Khớp họ tác giả đầu tiên (substring):  0.35
        - Khớp năm xuất bản:                      0.35
        - Khớp ref_id (cho trường hợp APA ref_id kiểu "Vaswani2017"): 0.10

        Tổng tối đa: 1.0
        """
        score = 0.0

        # --- 1. So khớp tác giả ---
        if ref.authors:
            first_ref_author = ref.authors[0]
            ref_surname = self._extract_surname(first_ref_author)

            if ref_surname and in_text_author:
                in_lower = in_text_author.lower()
                ref_lower = ref_surname.lower()

                in_folded = self._fold_diacritics(in_lower)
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

                # Nếu cả in-text và reference đều là họ tên đầy đủ kiểu Việt (>= 2 từ, không dấu phẩy),
                # chỉ coi cùng họ là exact nếu khớp họ tên đầy đủ hoặc cùng tên chính cuối;
                # tránh nhầm "Nguyễn Thị Thanh Vân (2023)" với "Nguyễn Quốc Hoàng (2023)".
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
                    score += 0.55   # Exact match
                elif same_vn_family_only:
                    score += 0.20   # Cùng họ Việt nhưng khác tên đệm/tên chính
                elif in_lower in ref_lower or ref_lower in in_lower:
                    score += 0.35   # Substring match (ví dụ: "Berg" trong "van der Berg")
                elif self._levenshtein_ratio(in_lower, ref_lower) >= 0.8:
                    score += 0.30   # Fuzzy match (cho phép typo nhỏ)

        # --- 2. So khớp năm ---
        if in_text_year and ref.year:
            # Lấy 4 chữ số từ year string (bỏ suffix như 'a', 'b')
            in_year_digits = re.match(r'(\d{4})', in_text_year)
            if in_year_digits and int(in_year_digits.group(1)) == ref.year:
                score += 0.35

        # --- 3. Bonus: khớp ref_id ---
        if in_text_author and ref.ref_id:
            if in_text_author.lower() in ref.ref_id.lower() or self._fold_diacritics(in_text_author) in self._fold_diacritics(ref.ref_id):
                score += 0.10

        return min(score, 1.0)

    # =========================================================================
    # SURNAME EXTRACTION
    # =========================================================================

    @staticmethod
    def _extract_surname(author_str: str) -> Optional[str]:
        """
        Trích xuất họ (surname) từ chuỗi tên tác giả trong reference.

        Hỗ trợ nhiều format:
        - 'Vaswani, A.'       → 'Vaswani'
        - 'A. Vaswani'        → 'Vaswani'
        - 'Ashish Vaswani'    → 'Vaswani'
        - 'van der Berg, J.'  → 'van der Berg'
        """
        if not author_str or not author_str.strip():
            return None

        author = author_str.strip()

        # Format "Lastname, FirstInitial" (phổ biến nhất)
        if ',' in author:
            surname = author.split(',')[0].strip()
            return surname if surname else None

        # Format "F. Lastname" hoặc "Firstname Lastname"
        parts = author.split()
        if not parts:
            return None

        # Nếu phần đầu chỉ là chữ cái viết tắt (A., J.K.)
        # → surname là phần cuối
        if len(parts) >= 2 and all(
            len(p.rstrip('.')) <= 2 and p[0].isupper()
            for p in parts[:-1]
        ):
            return parts[-1]

        # Nếu phần đầu là lowercase prefix (van, de, von, el)
        # → surname bao gồm cả prefix
        lowercase_prefixes = {'van', 'von', 'de', 'del', 'der', 'den', 'el', 'al', 'la', 'le'}
        if parts[0].lower() in lowercase_prefixes:
            return ' '.join(parts)

        # Default: surname là từ cuối cùng
        return parts[-1]

    # =========================================================================
    # FUZZY STRING MATCHING
    # =========================================================================

    @staticmethod
    def _fold_diacritics(text: str) -> str:
        """Chuẩn hóa bỏ dấu tiếng Việt / Unicode để đối sánh bất biến dấu (Nguyễn <-> Nguyen, Đặng <-> Dang)."""
        from backend.app.core.text_utils import fold_diacritics
        return fold_diacritics(text).lower()

    @staticmethod
    def _levenshtein_ratio(s1: str, s2: str) -> float:
        """
        Tính tỉ lệ tương đồng Levenshtein giữa hai chuỗi.
        Trả về giá trị từ 0.0 (hoàn toàn khác) đến 1.0 (giống hệt).

        Sử dụng thuật toán dynamic programming O(n*m).
        """
        if s1 == s2:
            return 1.0
        if not s1 or not s2:
            return 0.0

        len1, len2 = len(s1), len(s2)

        # Tối ưu: dùng 2 hàng thay vì ma trận đầy đủ
        prev = list(range(len2 + 1))
        curr = [0] * (len2 + 1)

        for i in range(1, len1 + 1):
            curr[0] = i
            for j in range(1, len2 + 1):
                cost = 0 if s1[i - 1] == s2[j - 1] else 1
                curr[j] = min(
                    prev[j] + 1,       # deletion
                    curr[j - 1] + 1,    # insertion
                    prev[j - 1] + cost  # substitution
                )
            prev, curr = curr, prev

        distance = prev[len2]
        max_len = max(len1, len2)

        return 1.0 - (distance / max_len)

    # =========================================================================
    # GHOST CITATION WARNINGS
    # =========================================================================

    def _generate_warnings(
        self,
        ghost_citations: List[InTextCitation],
        orphan_references: List[ReferenceEntry],
    ) -> List[GhostCitationWarning]:
        """
        Sinh danh sách cảnh báo chi tiết cho tất cả ghost citation (Type 4).
        """
        warnings: List[GhostCitationWarning] = []

        # --- Forward ghosts: in-text citation không có reference ---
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

        # --- Backward ghosts: reference không bao giờ được trích dẫn ---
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

    # =========================================================================
    # HELPERS
    # =========================================================================

    @staticmethod
    def _build_ref_index(references: List[ReferenceEntry]) -> Dict[str, ReferenceEntry]:
        """
        Xây dựng dictionary tra cứu nhanh: ref_id → ReferenceEntry.
        """
        index: Dict[str, ReferenceEntry] = {}
        for ref in references:
            index[ref.ref_id] = ref
            # Cho IEEE: đôi khi ref_id có padding ("01" vs "1")
            stripped = ref.ref_id.lstrip("0")
            if stripped and stripped != ref.ref_id:
                index[stripped] = ref
        return index

    @staticmethod
    def _infer_style(parsed: List[ParsedCitationInfo]) -> CitationStyle:
        """
        Suy luận citation style từ metadata đã parse.
        """
        ieee_count = sum(1 for p in parsed if p.ieee_ref_number is not None)
        apa_count = sum(1 for p in parsed if p.apa_author_key is not None)

        if ieee_count > apa_count:
            return CitationStyle.IEEE
        elif apa_count > 0:
            return CitationStyle.APA

        return CitationStyle.UNKNOWN
