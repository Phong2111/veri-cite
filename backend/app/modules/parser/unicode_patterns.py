"""Shared Unicode character classes and reference patterns for Vietnamese & multilingual parsers."""

from __future__ import annotations

import re
import unicodedata


def _build_latin_char_classes() -> tuple[str, str]:
    """Build exact Unicode uppercase and lowercase Latin letter strings cleanly."""
    uppers: list[str] = []
    lowers: list[str] = []
    ranges = (range(0x0041, 0x0250), range(0x1E00, 0x1F00))
    for r in ranges:
        for cp in r:
            ch = chr(cp)
            cat = unicodedata.category(ch)
            if cat == "Lu":
                uppers.append(ch)
            elif cat == "Ll":
                lowers.append(ch)
    return "".join(uppers), "".join(lowers)


LATIN_UPPER_CHARS, LATIN_LOWER_CHARS = _build_latin_char_classes()
LATIN_ALPHA_CHARS = f"{LATIN_UPPER_CHARS}{LATIN_LOWER_CHARS}"

# Vietnamese & English reference section headings
REF_HEADER_PATTERN = re.compile(
    r"^(?:(?:\d+\.?|[A-Z]\.?|[IVXLCDM]+\.?)\s*)?"
    r"(?:REFERENCES|BIBLIOGRAPHY|LITERATURE\s+CITED"
    r"|DANH\s+MỤC\s+TÀI\s+LIỆU\s+THAM\s+KHẢO|TÀI\s+LIỆU\s+THAM\s+KHẢO(?:\s+CHÍNH)?)\s*:?\s*$",
    re.IGNORECASE | re.MULTILINE,
)

# Standalone sub-section dividers inside Vietnamese academic reference lists
_SUBGROUP_HEADER_RE = re.compile(
    r"^\s*(?:(?:[IVXLCDM]+|[A-Z]|\d{1,2})[\.\)]\s*)?"
    r"(?:Tài\s+liệu\s+(?:tham\s+khảo\s+)?(?:tiếng\s+Việt|tiếng\s+Anh|nước\s+ngoài)"
    r"|Tiếng\s+Việt|Tiếng\s+Anh"
    r"|(?:Vietnamese|English|Foreign)\s+References)\s*:?\s*$",
    re.IGNORECASE,
)

APA_INTEXT_MARKER_RE = re.compile(
    rf"\([{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\-\&\'\,]{{1,120}}?(?:19|20)\d{{2}}[a-z]?\)"
)

APA_REF_LINE_MARKER_RE = re.compile(
    rf"(?:^|\n)\s*(?:\d{{1,3}}\.\s+)?[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\'\-&]{{1,150}}?\s*\(((?:19|20)\d{{2}}[a-z]?)\)"
)

APA_ENTRY_START_RE = re.compile(
    rf"^\s*(?:\d{{1,3}}\.\s+)?[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\'\-&]{{1,150}}?\s*\(((?:19|20)\d{{2}}[a-z]?)\)"
)

APA_AUTHOR_LINE_START_RE = re.compile(
    rf"^[{LATIN_UPPER_CHARS}][{LATIN_LOWER_CHARS}\-]+,\s+[{LATIN_UPPER_CHARS}]\."
)

APA_TITLE_VENUE_SPLIT_RE = re.compile(
    rf"^(.*?)(?<!\b[{LATIN_UPPER_CHARS}])\.\s+((?:[{LATIN_UPPER_CHARS}]|arXiv\b).*)$"
)

DOT_NUMBERED_START_RE = re.compile(
    rf"^\s*(\d{{1,3}})\.\s+(?=[{LATIN_UPPER_CHARS}\[\"])"
)


def is_ref_subgroup_header(line: str) -> bool:
    """Return True if a standalone line is a Vietnamese/English reference sub-group heading."""
    stripped = (line or "").strip()
    if not stripped or len(stripped) > 70:
        return False
    # Exclude lines that actually look like bibliographic citations with a year or URL
    if re.search(r"\b(?:19|20)\d{2}\b", stripped) or "http" in stripped.lower():
        return False
    return bool(_SUBGROUP_HEADER_RE.match(stripped))
