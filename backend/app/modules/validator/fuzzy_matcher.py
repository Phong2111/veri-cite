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
from typing import List, Optional

from pydantic import BaseModel, Field
from rapidfuzz import fuzz
from rapidfuzz.distance import JaroWinkler

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import MatchLevel
from backend.app.core.logging import get_logger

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
    """Chuẩn hóa tiêu đề: loại bỏ articles đầu câu."""
    text = _normalize_text(title)

    # Remove leading articles
    text = re.sub(r"^(a|an|the)\s+", "", text)

    return text


def _normalize_author_name(name: str) -> str:
    """
    Chuẩn hóa tên tác giả về dạng 'lastname firstinitial'.

    Ví dụ:
        "Vaswani, Ashish"   → "vaswani a"
        "Ashish Vaswani"    → "vaswani a"
        "A. Vaswani"        → "vaswani a"
        "Mikolov et al."    → "mikolov"
        "Hastie, T. et al." → "hastie t"
    """
    if not name:
        return ""

    raw_lower = name.strip().lower()
    # Loại bỏ "et al." và các biến thể tương tự trước khi phân tích họ tên
    raw_lower = re.sub(r"\b(et\s+al\.?|and\s+others)\b", "", raw_lower).strip().rstrip(".,; ")
    if not raw_lower:
        return ""

    has_comma = "," in raw_lower

    # Normalize (loại bỏ punctuation, collapse whitespace)
    cleaned = _normalize_text(raw_lower)
    if not cleaned:
        return ""

    if has_comma:
        # Format "Last, First" — split trên raw (trước normalize)
        raw_parts = raw_lower.split(",", 1)
        last = _normalize_text(raw_parts[0])
        first = _normalize_text(raw_parts[1]) if len(raw_parts) > 1 else ""
    else:
        # Format "First Last" hoặc "F. Last" hoặc "First M. Last"
        parts = cleaned.split()
        if len(parts) >= 2:
            last = parts[-1]
            first = parts[0]
        elif len(parts) == 1:
            return parts[0]
        else:
            return cleaned

    # First initial
    first_initial = first[0] if first else ""

    return f"{last} {first_initial}".strip()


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
        # Chỉ áp dụng khi bên ngắn hơn có ít nhất 12 ký tự và >= 2 từ
        short_len = min(len(norm_local), len(norm_external))
        words_count = min(len(norm_local.split()), len(norm_external.split()))
        if short_len >= 12 and words_count >= 2:
            token_set = fuzz.token_set_ratio(norm_local, norm_external) / 100.0
            partial = fuzz.partial_ratio(norm_local, norm_external) / 100.0
        else:
            token_set = 0.0
            partial = 0.0

        # Nếu một bên là cụm từ con thực sự xuất hiện trong bên kia (subtitle / edition)
        if token_set >= 0.90 and partial >= 0.85 and short_len >= 12 and words_count >= 2:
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
        1. Normalize tất cả tên → "lastname firstinitial"
        2. Với mỗi tên local, tìm best match trong external (Jaro-Winkler)
        3. Tính overlap ratio = số tên matched / max(len_local, len_external)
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

        norm_local = [_normalize_author_name(a) for a in local]
        norm_external = [_normalize_author_name(a) for a in external]

        # Filter out empty strings
        norm_local = [a for a in norm_local if a]
        norm_external = [a for a in norm_external if a]

        if not norm_local or not norm_external:
            return MatchResult(
                field_name="authors",
                score=0.0,
                is_match=False,
                local_value=", ".join(local),
                external_value=", ".join(external),
                details="Normalization resulted in empty lists",
            )

        # Greedy matching: với mỗi local author, tìm best match
        matched_count = 0
        match_details: List[str] = []

        used_external = set()
        for loc_name in norm_local:
            best_score = 0.0
            best_idx = -1

            for idx, ext_name in enumerate(norm_external):
                if idx in used_external:
                    continue
                score = JaroWinkler.normalized_similarity(loc_name, ext_name)
                if score > best_score:
                    best_score = score
                    best_idx = idx

            if best_score >= self._author_threshold and best_idx >= 0:
                matched_count += 1
                used_external.add(best_idx)
                match_details.append(
                    f"{loc_name}↔{norm_external[best_idx]}={best_score:.2f}"
                )

        # Trong thực tế học thuật, trích dẫn thường chỉ ghi 1-3 tác giả chính (hoặc et al.),
        # trong khi cơ sở dữ liệu học thuật lưu toàn bộ danh sách tác giả (có thể 10-20 người).
        # Nếu local ít tác giả hơn external, ta đánh giá dựa trên tỷ lệ tác giả local được tìm thấy.
        if len(norm_local) <= len(norm_external):
            overlap_ratio = matched_count / len(norm_local) if norm_local else 0.0
            is_match = overlap_ratio >= 0.5
            denom_desc = f"{matched_count}/{len(norm_local)} local"
        else:
            overlap_ratio = matched_count / len(norm_local) if norm_local else 0.0
            is_match = (matched_count / len(norm_external) >= 0.5) and (overlap_ratio >= 0.5)
            denom_desc = f"{matched_count}/{len(norm_local)} local (ext={len(norm_external)})"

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
        elif title_result.is_match and (author_result.is_match or year_result.is_match):
            match_level = MatchLevel.PARTIAL_MATCH
            mismatches = []
            if not author_result.is_match:
                mismatches.append("tác giả")
            if not year_result.is_match:
                mismatches.append("năm")
            summary = f"⚠️ Title khớp nhưng {', '.join(mismatches)} bị lệch"
        elif title_result.score >= 0.7:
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
