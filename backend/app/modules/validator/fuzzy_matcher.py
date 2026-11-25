"""
Fuzzy String Matching Module — so khớp siêu dữ liệu citation.

Sử dụng Jaro-Winkler (ưu tiên) và Levenshtein (fallback)
để đối soát tiêu đề, tác giả, năm giữa citation trong bài
và kết quả tra cứu từ API.

Phân biệt rõ:
- FULL_MATCH: metadata khớp hoàn toàn
- PARTIAL_MATCH → Type 2 (sai lệch siêu dữ liệu)
- NO_MATCH → tiếp tục tìm nguồn khác hoặc → Type 1
"""

import re
import unicodedata
from typing import List, Optional, Tuple

from pydantic import BaseModel, Field
from rapidfuzz import fuzz
from rapidfuzz.distance import JaroWinkler

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import MatchLevel
from backend.app.core.logging import get_logger
from backend.app.core.text_utils import fold_diacritics

logger = get_logger(__name__)


# ─── Data Models ──────────────────────────────────────────────────────────────


class MatchResult(BaseModel):
    """Kết quả so khớp cho một trường metadata."""

    field_name: str = Field(..., description="Tên trường (title, authors, year)")
    score: float = Field(..., description="Điểm tương đồng 0.0 – 1.0")
    is_match: bool = Field(..., description="Có khớp ngưỡng hay không")
    local_value: str = Field(default="", description="Giá trị trong bài")
    external_value: str = Field(default="", description="Giá trị từ API")
    details: str = Field(default="", description="Chi tiết so khớp")


class MetadataComparisonResult(BaseModel):
    """Kết quả tổng hợp so khớp metadata giữa citation và API record."""

    match_level: MatchLevel = Field(
        ..., description="Mức độ khớp tổng thể"
    )
    title_match: MatchResult
    author_match: MatchResult
    year_match: MatchResult
    overall_score: float = Field(
        ..., description="Điểm tổng hợp 0.0 – 1.0"
    )
    summary: str = Field(
        default="", description="Tóm tắt kết quả so khớp"
    )


# ─── Text Normalization Helpers ───────────────────────────────────────────────


_SURNAME_PARTICLES = frozenset({
    "van", "von", "de", "del", "della", "der", "den", "da", "di", "du",
    "la", "le", "el", "al", "bin", "ibn", "st", "san",
})

_ET_AL_NOISE_RE = re.compile(
    r"(?:,?\s*\b(?:and|&|en|und|et|và)\s+(?:others|andere|cs\.?|cộng\s+sự)\.?|\b(?:et\s+all?\.?|et\s+alii\.?|u\.\s*a\.?))\b",
    flags=re.IGNORECASE,
)


def _fold_diacritics(text: str) -> str:
    """Re-export shared diacritic folding helper for backward compatibility."""
    return fold_diacritics(text)


def _strip_author_noise(name: str) -> str:
    """Loại bỏ bullet, et al./et all, en/and others, và liên từ thừa ở đầu tên."""
    raw = (name or "").strip()
    raw = re.sub(r"^[•▪●○◦\-\–—\*]+\s*", "", raw)
    raw = _ET_AL_NOISE_RE.sub("", raw).strip()
    raw = re.sub(r"^(?:and|&|và)\s+", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"^(?:en|und)\s+", "", raw)
    return raw.strip().rstrip(".,; ")


def _clean_name_tokens(text: str) -> List[str]:
    """Tách và chuẩn hóa các token của tên (bỏ dấu, giữ liền dấu nháy trong O'Connor, bỏ dấu câu)."""
    if not text:
        return []
    s = _fold_diacritics(text).lower()
    # Giữ liền họ có dấu nháy đơn: O'Connor -> oconnor, O’Neill -> oneill
    s = re.sub(r"['’`´]", "", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return [t for t in s.split() if t]


def _clean_given_tokens(text: str) -> List[str]:
    """Tách token tên đệm/tên riêng, mở rộng cụm viết tắt IN HOA dính liền như 'MW', 'JA', 'SR'."""
    if not text:
        return []
    folded = _fold_diacritics(text)
    folded = re.sub(r"['’`´]", "", folded)
    folded = re.sub(r"[^\w\s]", " ", folded)
    tokens: List[str] = []
    for raw_tok in folded.split():
        # Chỉ tách cụm 2-3 ký tự toàn chữ IN HOA (VD: 'Chang, MW' -> ['m', 'w']), không tách 'Li', 'An', 'Bo'
        if 2 <= len(raw_tok) <= 3 and raw_tok.isalpha() and raw_tok.isupper():
            tokens.extend(ch.lower() for ch in raw_tok)
        else:
            tokens.append(raw_tok.lower())
    return [t for t in tokens if t]


def _normalize_text(text: str) -> str:
    """
    Chuẩn hóa text cho so khớp:
    1. Unicode NFC normalization
    2. Lowercase
    3. Remove common articles và punctuation
    4. Collapse whitespace
    """
    if not text:
        return ""

    # Unicode normalize
    text = unicodedata.normalize("NFC", text)

    # Lowercase
    text = text.lower()

    # Remove HTML tags (nếu còn sót)
    text = re.sub(r"<[^>]+>", "", text)

    # Remove punctuation (giữ alphanumeric và whitespace)
    text = re.sub(r"[^\w\s]", " ", text)

    # Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def _normalize_title(title: str) -> str:
    """Chuẩn hóa tiêu đề: loại bỏ articles đầu câu và gấp dấu Unicode cho so khớp."""
    if not title:
        return ""
    text = _fold_diacritics(title)
    text = _normalize_text(text)

    # Remove leading articles
    text = re.sub(r"^(a|an|the)\s+", "", text)

    return text


def _get_author_hypotheses(name: str) -> List[Tuple[List[str], List[str], bool]]:
    """
    Phân tích tên tác giả thành danh sách các giả thiết (family_tokens, given_tokens, is_asian).
    Xử lý:
    - 'Vaswani, Ashish' / 'Vaswani, A.' / 'Chang, MW' (Last, First)
    - 'Ashish Vaswani' / 'J. Diaz-Montes' / 'R. O’Connor' / 'W. M. P. van der Aalst' (First Last)
    - 'Nguyễn Văn An' (hỗ trợ cả chuẩn gia tộc Á Đông và chuẩn phương Tây)
    - Loại bỏ 'et al.', 'et all', 'and/en others', bullet, liên từ thừa.
    """
    raw = _strip_author_noise(name)
    if not raw:
        return [([], [], False)]

    if "," in raw:
        parts = raw.split(",", 1)
        family = _clean_name_tokens(parts[0])
        given = _clean_given_tokens(parts[1]) if len(parts) > 1 else []
        return [(family, given, False)]

    raw_words = [w for w in raw.split() if w]
    if not raw_words:
        return [([], [], False)]
    if len(raw_words) == 1:
        toks = _clean_name_tokens(raw_words[0])
        return [(toks, [], False)] if toks else [([], [], False)]

    # Western hypothesis: giữ nguyên họ gạch nối (Diaz-Montes) và kéo tiền tố họ (van der Aalst) vào family
    fam_start = len(raw_words) - 1
    while fam_start > 1:
        prev_clean = _clean_name_tokens(raw_words[fam_start - 1])
        if len(prev_clean) == 1 and prev_clean[0] in _SURNAME_PARTICLES:
            fam_start -= 1
        else:
            break

    w_family = _clean_name_tokens(" ".join(raw_words[fam_start:]))
    w_given = _clean_given_tokens(" ".join(raw_words[:fam_start]))
    hypo_western = (w_family, w_given, False)

    # Asian hypothesis: token đầu là họ (VD: 'Nguyễn Văn An' -> family=['nguyen'], given=['van', 'an'])
    a_family = _clean_name_tokens(raw_words[0])
    a_given = _clean_given_tokens(" ".join(raw_words[1:]))
    hypo_asian = (a_family, a_given, True)
    return [hypo_western, hypo_asian]


def _family_names_match(f1: List[str], f2: List[str]) -> bool:
    """So khớp họ an toàn — không khớp nhầm chỉ vì trùng tiền tố như 'van', 'de'."""
    fam1_str = " ".join(f1)
    fam2_str = " ".join(f2)
    if not fam1_str or not fam2_str:
        return False
    if fam1_str == fam2_str or fuzz.ratio(fam1_str, fam2_str) >= 88:
        return True

    core1 = [t for t in f1 if t not in _SURNAME_PARTICLES] or f1
    core2 = [t for t in f2 if t not in _SURNAME_PARTICLES] or f2
    c1_str = " ".join(core1)
    c2_str = " ".join(core2)
    if c1_str == c2_str or fuzz.ratio(c1_str, c2_str) >= 88:
        return True

    shared = set(core1) & set(core2)
    if shared and (len(core1) == 1 or len(core2) == 1):
        longest = max(shared, key=len)
        if len(longest) >= 4:
            return True
    return False


def match_single_author(name1: str, name2: str) -> Tuple[bool, float]:
    """
    So khớp hai tên tác giả đơn lẻ:
    - Nhận diện tương đương khi khác thứ tự ('Ashish Vaswani' ↔ 'Vaswani, Ashish').
    - Nhận diện tương đương khi khác dấu ('Tomas Mikolov' ↔ 'Tomáš Mikolov').
    - Xử lý họ có dấu nháy ('O’Connor'), gạch nối ('Diaz-Montes'), tiền tố ('van der Aalst').
    - Hỗ trợ tên đệm bỏ qua/viết tắt, viết tắt dính liền ('Chang, MW') và biến thể tên tiếng Việt.
    - TUYỆT ĐỐI KHÔNG coi hai người là trùng nếu khác surname ('John Smith' vs 'John Doe')
      hoặc khác given name đầy đủ ('John Smith' vs 'James Smith').
    """
    clean1 = _strip_author_noise(name1)
    clean2 = _strip_author_noise(name2)
    t1 = set(_clean_name_tokens(clean1))
    t2 = set(_clean_name_tokens(clean2))
    if not t1 or not t2:
        return False, 0.0

    # 1. Exact token set match (handles reordering, accents, apostrophes, et all)
    if t1 == t2:
        return True, 1.0

    hypos1 = _get_author_hypotheses(clean1)
    hypos2 = _get_author_hypotheses(clean2)

    best_match = False
    best_score = 0.0

    for f1, g1, is_asian1 in hypos1:
        for f2, g2, is_asian2 in hypos2:
            if not _family_names_match(f1, f2):
                continue

            # If either side only has family name (e.g. 'Mikolov et al.')
            if not g1 or not g2:
                score = 0.85
                if score > best_score:
                    best_score = score
                    best_match = True
                continue

            # Full given names comparison (exact, fuzzy, or reordered given+middle token set)
            g1_str = " ".join(g1)
            g2_str = " ".join(g2)
            if g1_str == g2_str or fuzz.ratio(g1_str, g2_str) >= 85 or set(g1) == set(g2):
                score = 0.98
                if score > best_score:
                    best_score = score
                    best_match = True
                continue

            # Primary given-name match with middle-name/initial tolerance
            # (e.g. 'Ian J.' <-> 'Ian', 'Ian James' <-> 'Ian', 'Ian J.' <-> 'Ian James')
            if g1[0] == g2[0] or (len(g1[0]) > 1 and len(g2[0]) > 1 and fuzz.ratio(g1[0], g2[0]) >= 85):
                common_len = min(len(g1), len(g2))
                tails_ok = all(
                    tok1 == tok2
                    or (len(tok1) > 1 and len(tok2) > 1 and fuzz.ratio(tok1, tok2) >= 85)
                    or (min(len(tok1), len(tok2)) == 1 and tok1[0] == tok2[0])
                    for tok1, tok2 in zip(g1[1:common_len], g2[1:common_len])
                )
                if tails_ok:
                    extra_tokens = g1[common_len:] + g2[common_len:]
                    score = 0.96 if all(len(t) == 1 for t in extra_tokens) else 0.95
                    if score > best_score:
                        best_score = score
                        best_match = True
                    continue

            # Asian / Vietnamese dropped middle name (e.g. 'Nguyễn Văn An' <-> 'An Nguyen')
            if (
                is_asian1
                and len(g1) >= 2
                and len(g2) == 1
                and len(g2[0]) >= 2
                and (g1[-1] == g2[0] or fuzz.ratio(g1[-1], g2[0]) >= 88)
            ) or (
                is_asian2
                and len(g2) >= 2
                and len(g1) == 1
                and len(g1[0]) >= 2
                and (g2[-1] == g1[0] or fuzz.ratio(g2[-1], g1[0]) >= 88)
            ):
                score = 0.94
                if score > best_score:
                    best_score = score
                    best_match = True
                continue

            # Initials matching check:
            g1_initials = "".join(t[0] for t in g1 if t)
            g2_initials = "".join(t[0] for t in g2 if t)
            is_g1_initials = all(len(t) == 1 for t in g1)
            is_g2_initials = all(len(t) == 1 for t in g2)

            if is_g1_initials or is_g2_initials:
                if g1_initials.startswith(g2_initials) or g2_initials.startswith(g1_initials):
                    score = 0.92
                    if score > best_score:
                        best_score = score
                        best_match = True
                    continue

                # Asian / Vietnamese initial order variations ('Nguyễn Văn An' <-> 'Nguyen, A. V.' / 'A. Nguyen')
                if (is_asian1 and len(g1) >= 2) or (is_asian2 and len(g2) >= 2):
                    if (
                        len(g1_initials) == len(g2_initials) >= 2
                        and sorted(g1_initials) == sorted(g2_initials)
                    ) or (
                        is_asian1 and is_g2_initials and len(g2_initials) == 1 and g2_initials == g1[-1][0]
                    ) or (
                        is_asian2 and is_g1_initials and len(g1_initials) == 1 and g1_initials == g2[-1][0]
                    ):
                        score = 0.90
                        if score > best_score:
                            best_score = score
                            best_match = True

    return best_match, best_score


def _normalize_author_name(name: str) -> str:
    """
    Chuẩn hóa tên tác giả phục vụ logging hoặc fallback hiển thị.
    Giữ họ và tên đã gập dấu, không cắt bỏ tên khi có đầy đủ.
    """
    if not name:
        return ""
    hypos = _get_author_hypotheses(name)
    if hypos:
        f, g, _ = hypos[0]
        fam = " ".join(f)
        given = " ".join(g)
        return f"{fam} {given}".strip()
    return " ".join(_clean_name_tokens(name))


# ─── FuzzyMatcher ─────────────────────────────────────────────────────────────


class FuzzyMatcher:
    """
    So khớp siêu dữ liệu citation với kết quả tra cứu API.

    Sử dụng:
        matcher = FuzzyMatcher()
        result = matcher.compare_metadata(reference_entry, external_record)
        if result.match_level == MatchLevel.FULL_MATCH:
            ...  # Nguồn xác thực
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        self._title_threshold = self._settings.TITLE_MATCH_THRESHOLD
        self._author_threshold = self._settings.AUTHOR_MATCH_THRESHOLD
        self._year_tolerance = self._settings.YEAR_TOLERANCE

    # ─── Individual Field Comparisons ─────────────────────────────────

    def compare_titles(self, local: str, external: str) -> MatchResult:
        """
        So khớp tiêu đề sử dụng Jaro-Winkler (ưu tiên prefix).

        Jaro-Winkler phù hợp cho tiêu đề vì:
        - Ưu tiên ký tự đầu khớp (prefix bonus)
        - Robust với typo nhỏ
        - Hiệu quả với chuỗi độ dài trung bình

        Khi tiêu đề dài (>100 ký tự), bổ sung token sort ratio
        từ rapidfuzz để handle thứ tự từ khác nhau.
        """
        norm_local = _normalize_title(local)
        norm_external = _normalize_title(external)

        if not norm_local or not norm_external:
            return MatchResult(
                field_name="title",
                score=0.0,
                is_match=False,
                local_value=local,
                external_value=external,
                details="Empty title(s)",
            )

        # 1. Jaro-Winkler similarity (0-1)
        jw_score = JaroWinkler.normalized_similarity(norm_local, norm_external)

        # 2. Token sort ratio (handle trường hợp thứ tự từ khác nhau)
        token_sort = fuzz.token_sort_ratio(norm_local, norm_external) / 100.0

        # 3. Token set ratio + Partial ratio (handle trường hợp một bên chứa phụ đề / edition / subtitle)
        # Chỉ áp dụng khi bên ngắn hơn có ít nhất 12 ký tự, >= 2 từ, VÀ là prefix thật sự hoặc tỷ lệ độ dài >= 0.75
        short_len = min(len(norm_local), len(norm_external))
        long_len = max(len(norm_local), len(norm_external))
        shorter, longer = (
            (norm_local, norm_external)
            if len(norm_local) <= len(norm_external)
            else (norm_external, norm_local)
        )
        words_count = min(len(norm_local.split()), len(norm_external.split()))
        if short_len >= 12 and words_count >= 2:
            token_set = fuzz.token_set_ratio(norm_local, norm_external) / 100.0
            partial = fuzz.partial_ratio(norm_local, norm_external) / 100.0
        else:
            token_set = 0.0
            partial = 0.0

        length_ratio = short_len / max(1, long_len)
        is_prefix_or_close_len = longer.startswith(shorter) or length_ratio >= 0.75

        # Nếu một bên là cụm từ con thực sự (prefix hoặc tương đương độ dài) trong bên kia (subtitle / edition)
        if (
            token_set >= 0.90
            and partial >= 0.85
            and short_len >= 12
            and words_count >= 2
            and is_prefix_or_close_len
        ):
            final_score = token_set
            method = f"TokenSet={token_set:.3f} (partial={partial:.2f})"
        else:
            # Nếu token_sort quá thấp (<0.7), không tin cậy hoàn toàn vào JW prefix bonus
            if token_sort < 0.70 and words_count >= 3:
                final_score = token_sort
                method = f"TokenSort={token_sort:.3f}"
            else:
                final_score = max(jw_score, token_sort)
                method = f"max(JW={jw_score:.3f}, TokenSort={token_sort:.3f})"

        is_match = final_score >= self._title_threshold

        return MatchResult(
            field_name="title",
            score=final_score,
            is_match=is_match,
            local_value=local,
            external_value=external,
            details=f"{method} | threshold={self._title_threshold}",
        )

    def compare_authors(
        self, local: List[str], external: List[str]
    ) -> MatchResult:
        """
        So khớp danh sách tác giả.

        Thuật toán:
        1. Phân tích từng cặp tác giả qua match_single_author (order-agnostic, accent-agnostic).
        2. So khớp đầy đủ given name và family name; hỗ trợ viết tắt có kiểm soát.
        3. Greedy bipartite matching: với mỗi local author, tìm best match trong external.
        4. Tính overlap ratio = số tên matched / len(local).
        """
        if not local and not external:
            return MatchResult(
                field_name="authors",
                score=1.0,
                is_match=True,
                local_value="",
                external_value="",
                details="Both empty",
            )

        if not local or not external:
            return MatchResult(
                field_name="authors",
                score=0.0,
                is_match=False,
                local_value=", ".join(local),
                external_value=", ".join(external),
                details="One side empty",
            )

        clean_local = [a.strip() for a in local if a and a.strip()]
        clean_external = [a.strip() for a in external if a and a.strip()]

        if not clean_local or not clean_external:
            return MatchResult(
                field_name="authors",
                score=0.0,
                is_match=False,
                local_value=", ".join(local),
                external_value=", ".join(external),
                details="Empty author list after stripping",
            )

        matched_count = 0
        match_details: List[str] = []
        used_external = set()

        for loc_author in clean_local:
            best_score = 0.0
            best_idx = -1
            best_matched = False

            for idx, ext_author in enumerate(clean_external):
                if idx in used_external:
                    continue
                is_m, score = match_single_author(loc_author, ext_author)
                if score > best_score:
                    best_score = score
                    best_idx = idx
                    best_matched = is_m

            # Coi là khớp nếu match_single_author xác nhận khớp và đạt ngưỡng tác giả
            if best_matched and best_score >= self._author_threshold and best_idx >= 0:
                matched_count += 1
                used_external.add(best_idx)
                match_details.append(
                    f"{loc_author}↔{clean_external[best_idx]}={best_score:.2f}"
                )

        if len(clean_local) <= len(clean_external):
            overlap_ratio = matched_count / len(clean_local) if clean_local else 0.0
            is_match = overlap_ratio >= 0.5
            denom_desc = f"{matched_count}/{len(clean_local)} local"
        else:
            overlap_ratio = matched_count / len(clean_local) if clean_local else 0.0
            is_match = (matched_count / len(clean_external) >= 0.5) and (overlap_ratio >= 0.5)
            denom_desc = f"{matched_count}/{len(clean_local)} local (ext={len(clean_external)})"

        return MatchResult(
            field_name="authors",
            score=overlap_ratio,
            is_match=is_match,
            local_value=", ".join(local),
            external_value=", ".join(external),
            details=(
                f"matched={denom_desc} | "
                f"pairs: {'; '.join(match_details[:5])}"
            ),
        )

    def compare_year(
        self, local: Optional[int], external: Optional[int]
    ) -> MatchResult:
        """
        So khớp năm xuất bản.

        Cho phép tolerance ±1 năm (pre-print vs published version).
        """
        local_str = str(local) if local else "N/A"
        external_str = str(external) if external else "N/A"

        if local is None or external is None:
            # Không có dữ liệu năm → neutral (không phạt)
            return MatchResult(
                field_name="year",
                score=0.5,
                is_match=True,
                local_value=local_str,
                external_value=external_str,
                details="Year unavailable — neutral",
            )

        diff = abs(local - external)

        if diff == 0:
            score = 1.0
            details = "Exact match"
        elif diff <= self._year_tolerance:
            score = 0.8
            details = f"Within tolerance (±{self._year_tolerance})"
        else:
            score = 0.0
            details = f"Difference={diff} > tolerance={self._year_tolerance}"

        return MatchResult(
            field_name="year",
            score=score,
            is_match=diff <= self._year_tolerance,
            local_value=local_str,
            external_value=external_str,
            details=details,
        )

    # ─── Aggregate Comparison ─────────────────────────────────────────

    def compare_metadata(
        self,
        local_title: str,
        local_authors: List[str],
        local_year: Optional[int],
        external_title: str,
        external_authors: List[str],
        external_year: Optional[int],
    ) -> MetadataComparisonResult:
        """
        Tổng hợp so khớp tất cả trường metadata.

        Phân loại:
        - FULL_MATCH:    title + authors + year đều khớp
        - PARTIAL_MATCH: title khớp nhưng authors hoặc year lệch (→ Type 2)
        - WEAK_MATCH:    title khớp ở mức thấp
        - NO_MATCH:      title không khớp → đây không phải paper đúng
        """
        title_result = self.compare_titles(local_title, external_title)
        author_result = self.compare_authors(local_authors, external_authors)
        year_result = self.compare_year(local_year, external_year)

        # Tính overall score: title chiếm trọng số cao nhất
        overall = (
            title_result.score * 0.55
            + author_result.score * 0.30
            + year_result.score * 0.15
        )

        # Phân loại match level
        if title_result.is_match and author_result.is_match and year_result.is_match:
            match_level = MatchLevel.FULL_MATCH
            summary = "✅ Metadata khớp hoàn toàn"
        elif (
            title_result.is_match
            and author_result.is_match
            and not year_result.is_match
            and title_result.score >= 0.95
            and author_result.score >= 0.95
            and len([a for a in local_authors if a and a.strip()]) >= 2
        ):
            match_level = MatchLevel.FULL_MATCH
            summary = "✅ Title và toàn bộ tác giả khớp chính xác (ấn bản/tái bản khác năm)"
        elif title_result.is_match and (author_result.is_match or year_result.is_match):
            match_level = MatchLevel.PARTIAL_MATCH
            mismatches = []
            if not author_result.is_match:
                mismatches.append("tác giả")
            if not year_result.is_match:
                mismatches.append("năm")
            summary = f"⚠️ Title khớp nhưng {', '.join(mismatches)} bị lệch"
        elif title_result.score >= 0.7 and (
            author_result.is_match or year_result.is_match or title_result.score >= 0.92
        ):
            match_level = MatchLevel.WEAK_MATCH
            summary = f"❓ Title khớp yếu (score={title_result.score:.2f})"
        else:
            match_level = MatchLevel.NO_MATCH
            summary = f"❌ Title không khớp (score={title_result.score:.2f})"

        logger.debug(
            "Metadata comparison: %s | title=%.2f authors=%.2f year=%.2f → overall=%.2f",
            match_level.value,
            title_result.score,
            author_result.score,
            year_result.score,
            overall,
        )

        return MetadataComparisonResult(
            match_level=match_level,
            title_match=title_result,
            author_match=author_result,
            year_match=year_result,
            overall_score=overall,
            summary=summary,
        )
