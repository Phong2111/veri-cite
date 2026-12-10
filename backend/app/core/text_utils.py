"""Shared Unicode, diacritic-folding, and language/DOI helpers.

Centralized across parser, local VN SQLite index, and Tier 2/3 validators
so diacritic normalization and Vietnamese text detection stay consistent
without circular imports.
"""

from __future__ import annotations

import re
import unicodedata

_SPECIAL_CHAR_MAP = {
    "đ": "d",
    "Đ": "D",
    "ø": "o",
    "Ø": "O",
    "ł": "l",
    "Ł": "L",
    "ß": "ss",
    "æ": "ae",
    "Æ": "AE",
    "œ": "oe",
    "Œ": "OE",
    "ı": "i",
    "İ": "I",
}

_SPACING_DIACRITICS = frozenset({"\u02c7", "\u00b4", "\u00a8", "\u02dc", "\u02c6"})

# Distinct Vietnamese characters outside plain ASCII / common Western diacritics
_VI_SPECIFIC_RE = re.compile(
    r"[ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệ"
    r"ìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"
    r"ÀÁẢÃẠẰẮẲẴẶẦẤẨẪẬÈÉẺẼẸỀẾỂỄỆÌÍỈĨỊ"
    r"ÒÓỎÕỌỒỐỔỖỘỜỚỞỠỢÙÚỦŨỤỪỨỬỮỰỲÝỶỸỴ]"
)

_VI_COMMON_WORDS_RE = re.compile(
    r"\b(?:của|và|trong|cho|về|với|các|những|một|được|nghiên|cứu|"
    r"phân|tích|ứng|dụng|hệ|thống|luận|văn|tạp|chí|khoa|học|"
    r"việt|nam|nguyễn|trần|phạm|huỳnh|hoàng|phan|đặng|bùi|vũ|võ)\b",
    re.IGNORECASE,
)

_DOI_EXTRACT_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)", re.IGNORECASE)


def fold_diacritics(text: str) -> str:
    """Strip combining diacritics and fold special Latin letters (e.g. 'đ' -> 'd').

    Used strictly for canonical indexing and matching keys; display metadata
    retains its original UTF-8 text.
    """
    if not text:
        return ""
    s = text
    for ch, rep in _SPECIAL_CHAR_MAP.items():
        if ch in s:
            s = s.replace(ch, rep)
    decomposed = unicodedata.normalize("NFD", s)
    return "".join(
        c for c in decomposed
        if unicodedata.category(c) != "Mn" and c not in _SPACING_DIACRITICS
    )


def has_vietnamese_diacritics(text: str) -> bool:
    """Return True when text contains Vietnamese-specific accented characters."""
    return bool(text and _VI_SPECIFIC_RE.search(text))


def is_vietnamese_text(text: str) -> bool:
    """Heuristically detect Vietnamese scholarly text (citations, titles, claims)."""
    if not text or not text.strip():
        return False
    if _VI_SPECIFIC_RE.search(text):
        return True
    # Catch unaccented or lightly accented Vietnamese citations via distinct common tokens
    return len(_VI_COMMON_WORDS_RE.findall(text)) >= 2


def normalize_doi(raw: str) -> str:
    """Extract and lowercase bare DOI identifier (e.g. '10.1234/abc')."""
    if not raw:
        return ""
    cleaned = raw.strip()
    match = _DOI_EXTRACT_RE.search(cleaned)
    if not match:
        return ""
    doi = match.group(1).rstrip(".,;)]>\"' ")
    return doi.lower()
