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

LOWERCASE_PARTICLE_RE_STR = r"(?:(?:van|von|de|del|der|den|da|di|la|le|el|al|bin|ibn)\s+){0,2}"

# Vietnamese & English reference section headings
REF_HEADER_PATTERN = re.compile(
    r"^(?:(?:\d+\.?|[A-Z]\.?|[IVXLCDM]+\.?)[^\S\r\n]+)?"
    r"(?:REFERENCES|BIBLIOGRAPHY|LITERATURE[^\S\r\n]+CITED|CITED[^\S\r\n]+LITERATURE"
    r"|WORKS[^\S\r\n]+CITED|SOURCES|REFERENCE[^\S\r\n]+LIST"
    r"|DANH[^\S\r\n]+MỤC[^\S\r\n]+TÀI[^\S\r\n]+LIỆU[^\S\r\n]+THAM[^\S\r\n]+KHẢO"
    r"|DANH[^\S\r\n]+SÁCH[^\S\r\n]+TÀI[^\S\r\n]+LIỆU[^\S\r\n]+THAM[^\S\r\n]+KHẢO"
    r"|DANH[^\S\r\n]+MỤC[^\S\r\n]+THAM[^\S\r\n]+KHẢO|TÀI[^\S\r\n]+LIỆU[^\S\r\n]+THAM[^\S\r\n]+KHẢO(?:[^\S\r\n]+CHÍNH)?"
    r"|TÀI[^\S\r\n]+LIỆU[^\S\r\n]+TRÍCH[^\S\r\n]+DẪN|NGUỒN[^\S\r\n]+THAM[^\S\r\n]+KHẢO)[^\S\r\n]*:?[^\S\r\n]*$",
    re.IGNORECASE | re.MULTILINE,
)

# Standalone trailing section headings after References (Appendices, Author Notes, Acknowledgments)
TRAILING_SECTION_HEADER_RE = re.compile(
    r"^[^\S\r\n]*(?:(?:\d+\.?|[A-Z]\.?|[IVXLCDM]+\.?)[^\S\r\n]+)?"
    r"(?:APPENDIX(?:[^\S\r\n]+[§A-Z0-9\.]+)?|APPENDICES"
    r"|SUPPLEMENTARY[^\S\r\n]+(?:MATERIALS?|INFORMATION|DATA)"
    r"|PHỤ[^\S\r\n]+LỤC(?:[^\S\r\n]+[A-Z0-9]+)?"
    r"|AUTHOR[^\S\r\n]+NOTES?|ABOUT[^\S\r\n]+THE[^\S\r\n]+AUTHORS?"
    r"|LỜI[^\S\r\n]+CẢM[^\S\r\n]+ƠN|ACKNOWLEDGMENTS?|ACKNOWLEDGEMENTS?)"
    r"(?:[^\S\r\n]*[:\.\-–—][^\S\r\n]*[^\n]{0,80})?[^\S\r\n]*$",
    re.IGNORECASE | re.MULTILINE,
)

# Standalone sub-section dividers inside Vietnamese/English academic reference lists
_SUBGROUP_HEADER_RE = re.compile(
    r"^\s*(?:(?:[IVXLCDM]+|[A-Z]|\d{1,2})[\.\)]\s*)?"
    r"(?:Tài\s+liệu\s+(?:tham\s+khảo\s+)?(?:tiếng\s+Việt|tiếng\s+Anh|nước\s+ngoài|trực\s+tuyến|mạng|Internet|điện\s+tử|web(?:site)?)"
    r"|Tiếng\s+Việt|Tiếng\s+Anh|Trang\s+web|Website"
    r"|(?:Vietnamese|English|Foreign|Online)\s+(?:References|Sources))\s*:?\s*$",
    re.IGNORECASE,
)

APA_INTEXT_MARKER_RE = re.compile(
    rf"\((?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\-\&\'\,]{{1,120}}?(?:19|20)\d{{2}}[a-z]?\)"
)

APA_REF_LINE_MARKER_RE = re.compile(
    rf"(?:^|\n)\s*(?:\d{{1,3}}\.\s+)?(?:[•▪●○◦\-\–—\*\+]\s+)?"
    rf"(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\'\-&\;\/]{{1,400}}?\s*\(((?:19|20)\d{{2}}[a-z]?|n\.\s*d\.)\)"
)

APA_ENTRY_START_RE = re.compile(
    rf"^\s*(?:\d{{1,3}}\.\s+)?(?:[•▪●○◦\-\–—\*\+]\s+)?"
    rf"(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_ALPHA_CHARS}\s\.\,\'\-&\;\/]{{1,400}}?\s*\(((?:19|20)\d{{2}}[a-z]?|n\.\s*d\.)"
    rf"(?:,\s*[A-Za-z]+\.?(?:\s+\d{{1,2}}(?:[\-\–]\d{{1,2}})?)?)?\)"
)

APA_AUTHOR_LINE_START_RE = re.compile(
    rf"^(?:{LOWERCASE_PARTICLE_RE_STR})[{LATIN_UPPER_CHARS}][{LATIN_LOWER_CHARS}\'\-]+,\s+[{LATIN_UPPER_CHARS}]\."
)

APA_TITLE_VENUE_SPLIT_RE = re.compile(
    rf"^(.*?)(?<!\b[{LATIN_UPPER_CHARS}])\.\s+((?:[{LATIN_UPPER_CHARS}]|arXiv\b|in\s+[{LATIN_UPPER_CHARS}]).*)$"
)

DOT_NUMBERED_START_RE = re.compile(
    rf"^\s*(\d{{1,3}})\.\s+(?=[{LATIN_ALPHA_CHARS}\[\"'•\-\+\*])"
)

PAREN_NUMBERED_START_RE = re.compile(
    rf"^\s*(?:(\d{{1,3}})\)|\((\d{{1,3}})\))\s+(?=[{LATIN_ALPHA_CHARS}\[\"'•\-\+\*])"
)

BULLET_START_RE = re.compile(r"^\s*([•▪●○◦\+\*]|-(?=\s+))\s+")

_LIGATURE_MAP = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
}

_LATEX_SPACING_ACCENT_MAP: dict[str, dict[str, str]] = {
    "\u00a8": {  # diaeresis ¨
        "a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü", "y": "ÿ", "ı": "ï",
        "A": "Ä", "E": "Ë", "I": "Ï", "O": "Ö", "U": "Ü", "Y": "Ÿ",
    },
    "\u00b4": {  # acute ´
        "a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "y": "ý", "c": "ć", "n": "ń", "s": "ś", "z": "ź", "ı": "í",
        "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú", "Y": "Ý", "C": "Ć", "N": "Ń", "S": "Ś", "Z": "Ź",
    },
    "\u02c7": {  # caron ˇ
        "c": "č", "s": "š", "z": "ž", "r": "ř", "e": "ě", "d": "ď", "t": "ť", "n": "ň",
        "C": "Č", "S": "Š", "Z": "Ž", "R": "Ř", "E": "Ě", "D": "Ď", "T": "Ť", "N": "Ň",
    },
    "\u02dc": {"a": "ã", "n": "ñ", "o": "õ", "A": "Ã", "N": "Ñ", "O": "Õ"},
    "\u02c6": {"a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û", "A": "Â", "E": "Ê", "I": "Î", "O": "Ô", "U": "Û"},
    "\u02cb": {"a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù", "A": "À", "E": "È", "I": "Ì", "O": "Ò", "U": "Ù"},
}

_LATEX_ACCENT_RE = re.compile(r"([\u00a8\u00b4\u02c7\u02dc\u02c6\u02cb])([A-Za-zı])")
_HYPHEN_LINEBREAK_RE = re.compile(
    rf"([{LATIN_ALPHA_CHARS}]{{2,}})-\s*\n+\s*([{LATIN_LOWER_CHARS}]{{2,}})"
)
_NUM_RANGE_LINEBREAK_RE = re.compile(r"(\d+)-\s*\n+\s*(\d+)")


def normalize_latex_diacritics(text: str) -> str:
    """Replace PDF ligatures and compose LaTeX spacing diacritics into standard UTF-8 letters."""
    if not text:
        return ""
    out = text
    for lig, rep in _LIGATURE_MAP.items():
        if lig in out:
            out = out.replace(lig, rep)

    def _compose(match: re.Match[str]) -> str:
        accent, base = match.group(1), match.group(2)
        return _LATEX_SPACING_ACCENT_MAP.get(accent, {}).get(base, base)

    return _LATEX_ACCENT_RE.sub(_compose, out)


def normalize_academic_text(text: str, join_hyphens: bool = True) -> str:
    """Normalize LaTeX spacing diacritics, ligatures, and optionally cross-line word hyphenation."""
    if not text:
        return ""
    out = normalize_latex_diacritics(text)
    if join_hyphens:
        out = _HYPHEN_LINEBREAK_RE.sub(r"\1\2", out)
        out = _NUM_RANGE_LINEBREAK_RE.sub(r"\1-\2", out)
    return out


def is_ref_subgroup_header(line: str) -> bool:
    """Return True if a standalone line is a Vietnamese/English reference sub-group heading."""
    stripped = (line or "").strip()
    if not stripped or len(stripped) > 70:
        return False
    # Exclude lines that actually look like bibliographic citations with a year or URL
    if re.search(r"\b(?:19|20)\d{2}\b", stripped) or "http" in stripped.lower():
        return False
    return bool(_SUBGROUP_HEADER_RE.match(stripped))
