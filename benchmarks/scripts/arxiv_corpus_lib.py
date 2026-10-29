"""
Thư viện dựng corpus đánh giá Parser (Tầng 1) từ bài báo arXiv có giấy phép mở.

Nguyên tắc nhãn (đúng với DATASET_CARD.md): **không dùng LLM và không dùng output của VeriCite**
để tự phong nhãn. Ground truth được suy ra *xác định (deterministic)* từ chính mã nguồn LaTeX
của bài báo (file ``.bbl`` / ``thebibliography`` cho danh mục tham khảo, lệnh ``\\cite*`` cho
trích dẫn trong thân bài) và được đối chiếu chéo với PDF tương ứng.

Module này chỉ chứa hàm thuần (không gọi mạng ngoài ``HttpClient``) để dễ kiểm thử offline.
"""

from __future__ import annotations

import gzip
import hashlib
import io
import random
import re
import tarfile
import time
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ─────────────────────────────────────────────────────────────────────────────
# 1. Giấy phép & metadata (OAI-PMH)
# ─────────────────────────────────────────────────────────────────────────────

OAI_NS = {
    "oai": "http://www.openarchives.org/OAI/2.0/",
    "ax": "http://arxiv.org/OAI/arXiv/",
}

# Chỉ nhận giấy phép cho phép phân phối lại: CC BY, CC BY-SA, CC0.
_PERMISSIVE_RE = re.compile(
    r"creativecommons\.org/(?:licenses/by(?:-sa)?/\d\.\d|publicdomain/zero/1\.0)/?$"
)

_STUDENT_RE = re.compile(
    r"\b(students?|undergraduate|bachelor|master'?s thesis|term paper|course ?project|"
    r"class ?project|coursework|capstone|seminar|classroom|semester)\b",
    re.IGNORECASE,
)
_PAGES_RE = re.compile(r"(\d{1,3})\s*pages?", re.IGNORECASE)


def is_permissive_license(url: Optional[str]) -> bool:
    return bool(url and _PERMISSIVE_RE.search(url.strip()))


def short_license(url: str) -> str:
    m = re.search(r"licenses/(by(?:-sa)?)/(\d\.\d)", url)
    if m:
        return f"CC-{m.group(1).upper()}-{m.group(2)}"
    if "zero" in url:
        return "CC0-1.0"
    return url


def parse_pages(comments: Optional[str]) -> Optional[int]:
    if not comments:
        return None
    m = _PAGES_RE.search(comments)
    return int(m.group(1)) if m else None


def safe_id(arxiv_id: str) -> str:
    """cs/0601001 -> cs_0601001 (an toàn cho tên file)."""
    return arxiv_id.replace("/", "_")


def parse_oai_records(xml_bytes: bytes) -> Tuple[List[dict], Optional[str]]:
    """Parse một trang OAI-PMH (metadataPrefix=arXiv) -> (candidates, resumptionToken)."""
    root = ET.fromstring(xml_bytes)
    out: List[dict] = []
    for rec in root.iterfind(".//oai:record", OAI_NS):
        header = rec.find("oai:header", OAI_NS)
        if header is not None and header.get("status") == "deleted":
            continue
        meta = rec.find("oai:metadata/ax:arXiv", OAI_NS)
        if meta is None:
            continue

        def txt(tag: str) -> str:
            el = meta.find(f"ax:{tag}", OAI_NS)
            return " ".join((el.text or "").split()) if el is not None else ""

        authors = []
        for a in meta.iterfind("ax:authors/ax:author", OAI_NS):
            key = (a.findtext("ax:keyname", default="", namespaces=OAI_NS) or "").strip()
            fore = (a.findtext("ax:forenames", default="", namespaces=OAI_NS) or "").strip()
            name = f"{fore} {key}".strip()
            if name:
                authors.append(name)
        categories = txt("categories").split()
        title, comments, abstract = txt("title"), txt("comments"), txt("abstract")
        license_url = txt("license")
        out.append(
            {
                "arxiv_id": txt("id"),
                "title": title,
                "authors": authors,
                "categories": categories,
                "primary_category": categories[0] if categories else "",
                "created": txt("created"),
                "license_url": license_url,
                "license": short_license(license_url) if license_url else "",
                "comments": comments,
                "pages": parse_pages(comments),
                "doi": txt("doi") or None,
                "student_related": bool(_STUDENT_RE.search(f"{title} {abstract} {comments}")),
            }
        )
    token_el = root.find(".//oai:resumptionToken", OAI_NS)
    token = (token_el.text or "").strip() if token_el is not None else ""
    return out, (token or None)


def filter_candidates(
    cands: Iterable[dict],
    *,
    categories_prefix: str = "cs.",
    min_pages: int = 4,
    max_pages: int = 30,
) -> List[dict]:
    """Giữ bài cs.* có giấy phép mở; loại bài có số trang đã biết nằm ngoài khoảng."""
    seen, kept = set(), []
    for c in cands:
        if not c["arxiv_id"] or c["arxiv_id"] in seen:
            continue
        seen.add(c["arxiv_id"])
        if not is_permissive_license(c.get("license_url")):
            continue
        if not c["primary_category"].startswith(categories_prefix):
            continue
        p = c.get("pages")
        if p is not None and not (min_pages <= p <= max_pages):
            continue
        kept.append(c)
    return kept


def order_candidates(cands: Sequence[dict], seed: int = 42) -> List[dict]:
    """
    Thứ tự thu thập: bài liên quan sinh viên trước, rồi bài có số trang 'dạng essay' (5-25),
    cuối cùng là bài chưa rõ số trang. Trong mỗi tầng xoay vòng theo chuyên ngành để đa dạng.
    """
    rng = random.Random(seed)

    def tier(c: dict) -> int:
        if c.get("student_related"):
            return 0
        p = c.get("pages")
        return 1 if p is not None and 5 <= p <= 25 else 2

    ordered: List[dict] = []
    for t in (0, 1, 2):
        buckets: Dict[str, List[dict]] = defaultdict(list)
        for c in cands:
            if tier(c) == t:
                buckets[c["primary_category"]].append(c)
        for b in buckets.values():
            b.sort(key=lambda c: c["arxiv_id"])
            rng.shuffle(b)
        keys = sorted(buckets)
        while any(buckets[k] for k in keys):
            for k in keys:
                if buckets[k]:
                    ordered.append(buckets[k].pop())
    return ordered


# ─────────────────────────────────────────────────────────────────────────────
# 2. HTTP lịch sự (throttle >= 3s theo khuyến nghị của arXiv)
# ─────────────────────────────────────────────────────────────────────────────


class HttpClient:
    def __init__(self, user_agent: str, min_interval: float = 3.0, timeout: float = 60.0):
        self.user_agent = user_agent
        self.min_interval = min_interval
        self.timeout = timeout
        self._last = 0.0
        self.requests = 0

    def _wait(self) -> None:
        delta = time.monotonic() - self._last
        if delta < self.min_interval:
            time.sleep(self.min_interval - delta)
        self._last = time.monotonic()

    def get(self, url: str, max_bytes: Optional[int] = None, retries: int = 4) -> Optional[bytes]:
        """Trả bytes, hoặc None nếu 404/quá lớn. Ném lỗi sau khi hết số lần thử."""
        last_err: Optional[Exception] = None
        for attempt in range(retries):
            self._wait()
            self.requests += 1
            req = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    declared = resp.headers.get("Content-Length")
                    if max_bytes and declared and int(declared) > max_bytes:
                        return None
                    buf = io.BytesIO()
                    while True:
                        chunk = resp.read(1 << 16)
                        if not chunk:
                            break
                        buf.write(chunk)
                        if max_bytes and buf.tell() > max_bytes:
                            return None
                    return buf.getvalue()
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                last_err = e
                wait = 5 * (2**attempt)
                if e.code in (429, 503):
                    try:
                        wait = max(wait, min(int(e.headers.get("Retry-After", "0")), 180))
                    except ValueError:
                        pass
                time.sleep(wait)
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last_err = e
                time.sleep(5 * (2**attempt))
        raise RuntimeError(f"GET {url} thất bại sau {retries} lần: {last_err}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. LaTeX -> text
# ─────────────────────────────────────────────────────────────────────────────

_SYM_ACCENT = {
    "'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308",
    "~": "\u0303", "=": "\u0304", ".": "\u0307",
}
_LET_ACCENT = {
    "u": "\u0306", "v": "\u030c", "H": "\u030b", "c": "\u0327",
    "k": "\u0328", "r": "\u030a", "d": "\u0323", "b": "\u0331",
}
_SPECIAL = {
    "ss": "ß", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ", "aa": "å", "AA": "Å",
    "o": "ø", "O": "Ø", "l": "ł", "L": "Ł", "i": "i", "j": "j",
}

_RE_HREF = re.compile(r"\\href\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
_RE_URL = re.compile(r"\\url\s*\{([^{}]*)\}")
_RE_ACC_SYM = re.compile(r"\\(['`^\"~=.])\s*(?:\{\s*\\?([A-Za-z])\s*\}|\\?([A-Za-z]))")
_RE_ACC_LET_BRACE = re.compile(r"\\([uvHckrdb])\s*\{\s*([A-Za-z])\s*\}")
_RE_ACC_LET_SPACE = re.compile(r"\\([uvHckrdb])\s+([A-Za-z])(?![A-Za-z])")
_RE_SPECIAL = re.compile(r"\\(ss|ae|AE|oe|OE|aa|AA|o|O|l|L|i|j)(?![A-Za-z])\s*(?:\{\})?")
_RE_FONT_ARG = re.compile(
    r"\\(?:emph|textit|textbf|textsc|textrm|textsf|texttt|text|mbox|underline|textsl|textup|"
    r"mathrm|mathbf|mathit|mathcal|textnormal|enquote|bibnamefont|bibfnamefont)\s*\{([^{}]*)\}"
)
_RE_FONT_DECL = re.compile(r"\\(?:em|it|bf|sc|sl|rm|sf|tt|normalfont|itshape|bfseries)(?![A-Za-z])")
_RE_BIBINFO = re.compile(r"\\bib(?:info|field)\s*\{[^{}]*\}")
_RE_ANY_CMD = re.compile(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?")


def latex_to_text(s: str) -> str:
    """Chuyển đoạn LaTeX ngắn (một mục tham khảo / một câu) sang văn bản thuần."""
    s = _RE_HREF.sub(r"\2 \1", s)
    s = _RE_URL.sub(r"\1", s)
    s = _RE_ACC_SYM.sub(
        lambda m: unicodedata.normalize("NFC", (m.group(2) or m.group(3)) + _SYM_ACCENT[m.group(1)]), s
    )
    s = _RE_ACC_LET_BRACE.sub(
        lambda m: unicodedata.normalize("NFC", m.group(2) + _LET_ACCENT[m.group(1)]), s
    )
    s = _RE_ACC_LET_SPACE.sub(
        lambda m: unicodedata.normalize("NFC", m.group(2) + _LET_ACCENT[m.group(1)]), s
    )
    s = _RE_SPECIAL.sub(lambda m: _SPECIAL[m.group(1)], s)
    s = _RE_BIBINFO.sub("", s)
    s = s.replace("``", '"').replace("''", '"')
    for esc, lit in ((r"\&", "&"), (r"\%", "%"), (r"\_", "_"), (r"\$", "$"), (r"\#", "#")):
        s = s.replace(esc, lit)
    s = s.replace("\\\\", " ").replace("\\{", "").replace("\\}", "")
    for _ in range(4):  # lồng nhau vài tầng
        s2 = _RE_FONT_ARG.sub(r"\1", s)
        if s2 == s:
            break
        s = s2
    s = _RE_FONT_DECL.sub("", s)
    s = re.sub(r"\\newblock\b", " ", s)
    s = re.sub(r"\\-", "", s)
    s = re.sub(r"\\[,;:!@/ ]", " ", s)
    s = _RE_ANY_CMD.sub("", s)
    s = s.replace("~", " ").replace("---", "—").replace("--", "–")
    s = s.replace("{", "").replace("}", "").replace("$", "")
    return re.sub(r"\s+", " ", s).strip()


# ─────────────────────────────────────────────────────────────────────────────
# 4. Đọc mã nguồn LaTeX (không giải nén xuống đĩa -> không có path traversal)
# ─────────────────────────────────────────────────────────────────────────────

MAX_SRC_FILE_BYTES = 6 * 1024 * 1024
MAX_SRC_MEMBERS = 3000
_TEXT_EXT = (".tex", ".bbl")


def read_eprint(blob: bytes) -> Dict[str, str]:
    """
    Đọc gói e-print (tar.gz hoặc gzip một file .tex) -> {tên_file: nội dung} chỉ gồm .tex/.bbl.
    Ném ``Reject`` nếu nguồn chỉ có PDF hoặc không đọc được.
    """
    if blob[:4] == b"%PDF":
        raise Reject("pdf_only_source")
    files: Dict[str, str] = {}

    def decode(b: bytes) -> str:
        for enc in ("utf-8", "latin-1"):
            try:
                return b.decode(enc)
            except UnicodeDecodeError:
                continue
        return b.decode("utf-8", errors="ignore")

    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as tf:
            for i, m in enumerate(tf):
                if i > MAX_SRC_MEMBERS:
                    raise Reject("too_many_source_files")
                if not m.isfile() or m.size > MAX_SRC_FILE_BYTES:
                    continue
                name = m.name.replace("\\", "/").lstrip("./")
                if name.lower().endswith(_TEXT_EXT):
                    f = tf.extractfile(m)
                    if f is not None:
                        files[name] = decode(f.read())
        if files:
            return files
        raise Reject("no_tex_in_archive")
    except tarfile.TarError:
        pass
    try:
        raw = gzip.decompress(blob)
    except (OSError, EOFError):
        raise Reject("unreadable_source_archive")
    if len(raw) > MAX_SRC_FILE_BYTES or b"\\begin{document}" not in raw:
        raise Reject("not_latex_source")
    return {"main.tex": decode(raw)}


_RE_COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
_RE_COMMENT_ENV = re.compile(r"\\begin\{comment\}.*?\\end\{comment\}", re.DOTALL)


def strip_comments(tex: str) -> str:
    tex = _RE_COMMENT_ENV.sub("", tex)
    return "\n".join(_RE_COMMENT.sub(r"\1", line) for line in tex.split("\n"))


_RE_INPUT = re.compile(r"\\(?:input|include)\s*\{([^{}]+)\}")


def _resolve_file(name: str, files: Dict[str, str], cwd: str = "") -> Optional[str]:
    name = name.strip().replace("\\", "/").lstrip("./")
    cands = [name, name + ".tex"]
    if cwd:
        cands += [f"{cwd}/{name}", f"{cwd}/{name}.tex"]
    for c in cands:
        if c in files:
            return c
    base = name.rsplit("/", 1)[-1]
    for k in files:
        if k.rsplit("/", 1)[-1] in (base, base + ".tex"):
            return k
    return None


def flatten_tex(files: Dict[str, str], main: str, depth: int = 6) -> Tuple[str, int]:
    """Gộp \\input/\\include đệ quy -> (văn bản đã bỏ comment, số tham chiếu không tìm thấy)."""
    unresolved = 0

    def rec(name: str, d: int) -> str:
        nonlocal unresolved
        text = strip_comments(files[name])
        if d <= 0:
            return text

        def sub(m: re.Match) -> str:
            nonlocal unresolved
            target = _resolve_file(m.group(1), files, name.rsplit("/", 1)[0] if "/" in name else "")
            if target is None:
                if not re.search(r"\.(?:pdf|png|jpg|eps|sty|cls|bbl)$", m.group(1)):
                    unresolved += 1
                return " "
            return "\n" + rec(target, d - 1) + "\n"

        return _RE_INPUT.sub(sub, text)

    return rec(main, depth), unresolved


def find_main_tex(files: Dict[str, str]) -> Optional[str]:
    cands = []
    for name, raw in files.items():
        if not name.lower().endswith(".tex"):
            continue
        t = strip_comments(raw)
        if r"\documentclass" in t and r"\begin{document}" in t:
            has_bib = (r"\bibliography{" in t) or (r"thebibliography" in t)
            cands.append((has_bib, len(raw), name))
    if not cands:
        return None
    cands.sort(reverse=True)
    return cands[0][2]


# ─────────────────────────────────────────────────────────────────────────────
# 5. Danh mục tài liệu tham khảo (.bbl / thebibliography)
# ─────────────────────────────────────────────────────────────────────────────


class Reject(Exception):
    """Tài liệu không đủ chuẩn để dùng làm ground truth (kèm lý do)."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


_RE_BIBITEM = re.compile(
    r"\\bibitem\s*(?:\[((?:[^\[\]]|\[[^\]]*\])*)\])?\s*\{([^{}]*)\}", re.DOTALL
)
_RE_THEBIB = re.compile(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", re.DOTALL)


def parse_bibitems(block: str) -> List[dict]:
    """Tách các \\bibitem -> [{key, natbib_label, raw_text}] theo thứ tự xuất hiện (bỏ khóa trùng)."""
    block = re.sub(r"\\end\{thebibliography\}.*", "", block, flags=re.DOTALL)
    matches = list(_RE_BIBITEM.finditer(block))
    items, seen = [], set()
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(block)
        key = m.group(2).strip()
        if not key or key in seen:
            continue
        seen.add(key)
        text = latex_to_text(block[m.end():end])
        label = latex_to_text(m.group(1)) if m.group(1) else None
        items.append({"key": key, "natbib_label": label, "raw_text": text})
    return items


def extract_bibliography(files: Dict[str, str], main: str, flat: str) -> Tuple[List[dict], str]:
    """Trả (bibitems, nguồn) với nguồn ∈ {'inline','bbl'}; ném Reject nếu không dùng được."""
    m = _RE_THEBIB.search(flat)
    if m:
        items = parse_bibitems(m.group(0))
        if items:
            return items, "inline"
    if r"\printbibliography" in flat:
        raise Reject("biblatex_bibliography")
    if r"\bibliography{" not in flat and "thebibliography" not in flat:
        raise Reject("no_bibliography_command")

    bbls = {k: v for k, v in files.items() if k.lower().endswith(".bbl")}
    if not bbls:
        raise Reject("no_bbl")
    stem = main.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    pick = next((k for k in bbls if k.rsplit("/", 1)[-1].rsplit(".", 1)[0] == stem), None)
    if pick is None:
        pick = max(bbls, key=lambda k: bbls[k].count(r"\bibitem"))
    text = strip_comments(bbls[pick])
    if re.search(r"\\entry\{", text) and r"\bibitem" not in text:
        raise Reject("biblatex_bibliography")
    items = parse_bibitems(text)
    if not items:
        raise Reject("bbl_empty")
    return items, "bbl"


# ─────────────────────────────────────────────────────────────────────────────
# 6. Trích dẫn trong thân bài + câu ngữ cảnh
# ─────────────────────────────────────────────────────────────────────────────

_RE_CITE = re.compile(
    r"\\(?P<cmd>[A-Za-z]*cite[A-Za-z]*)\*?\s*(?:\[[^\]]*\]\s*)*\{(?P<keys>[^{}]*)\}"
)
_NOT_CITATIONS = {"citestyle", "citeindextrue", "citeindexfalse", "citetext", "citation", "bibcite"}
_DROP_ENVS = (
    "figure", "figure*", "table", "table*", "tikzpicture", "equation", "equation*", "align",
    "align*", "eqnarray", "eqnarray*", "algorithm", "algorithm*", "algorithmic", "lstlisting",
    "verbatim", "minted", "tabular", "tabular*", "wrapfigure", "multline", "multline*",
    "gather", "gather*",
)
_ABBREV = {"al", "e.g", "i.e", "cf", "vs", "fig", "figs", "etc", "eq", "eqs", "sec", "no", "approx", "resp"}


def _split_sentences(par: str) -> List[str]:
    out, start = [], 0
    for m in re.finditer(r"[.!?]+[\"')\]]*\s+", par):
        prev = re.search(r"([A-Za-z.]+)$", par[start:m.start()])
        if prev and prev.group(1).lower().rstrip(".") in _ABBREV:
            continue
        nxt = par[m.end():m.end() + 1]
        if nxt and not (nxt.isupper() or nxt in "⟦([\"'"):
            continue
        out.append(par[start:m.end()].strip())
        start = m.end()
    tail = par[start:].strip()
    if tail:
        out.append(tail)
    return out


def extract_citations(flat: str) -> Tuple[List[dict], bool]:
    """
    Trả ([{id, cmd, keys, sentence}], nocite_star).
    ``sentence`` là câu chứa lệnh cite (đã chuyển sang text, các cite khác thay bằng [CITE]);
    None nếu cite nằm trong float (figure/table/equation...).
    """
    start = flat.find(r"\begin{document}")
    body = flat[start + len(r"\begin{document}"):] if start >= 0 else flat
    body = _RE_THEBIB.sub(" ", body)

    occurrences: List[dict] = []
    nocite_star = False

    def repl(m: re.Match) -> str:
        nonlocal nocite_star
        cmd = m.group("cmd")
        if cmd.lower() in _NOT_CITATIONS:
            return m.group(0)
        line_start = body.rfind("\n", 0, m.start()) + 1
        if re.search(r"\\(?:re)?newcommand|\\def\b|\\providecommand", body[line_start:m.start()]):
            return m.group(0)
        keys = [k.strip() for k in m.group("keys").split(",") if k.strip()]
        if cmd == "nocite":
            if "*" in keys:
                nocite_star = True
            return " "
        if not keys:
            return m.group(0)
        idx = len(occurrences)
        occurrences.append({"id": idx, "cmd": cmd, "keys": keys, "sentence": None})
        return f"⟦{idx}⟧"

    marked = _RE_CITE.sub(repl, body)

    for env in _DROP_ENVS:
        e = re.escape(env)
        marked = re.sub(rf"\\begin\{{{e}\}}.*?\\end\{{{e}\}}", " ", marked, flags=re.DOTALL)
    marked = re.sub(r"\\\[.*?\\\]|\$\$.*?\$\$", " ", marked, flags=re.DOTALL)
    marked = re.sub(
        r"\\(?:part|chapter|(?:sub)*section|paragraph|subparagraph)\*?\s*(?:\[[^\]]*\])?\s*\{([^{}]*)\}",
        r"\n\n\1.\n\n", marked,
    )
    marked = re.sub(r"\\item\b", "\n\n", marked)
    marked = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?", " ", marked)
    marked = re.sub(r"\\(?:label|vspace|hspace)\*?\{[^}]*\}", " ", marked)
    marked = re.sub(r"\\(?:ref|eqref|autoref|cref|Cref|pageref)\*?\{[^}]*\}", "X", marked)
    marked = re.sub(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{[^}]*\}", " ", marked)

    for par in re.split(r"\n\s*\n", marked):
        if "⟦" not in par:
            continue
        text = latex_to_text(par)
        for sent in _split_sentences(text):
            ids = [int(i) for i in re.findall(r"⟦(\d+)⟧", sent)]
            if not ids:
                continue
            clean = re.sub(r"\s*⟦\d+⟧", " [CITE]", sent)
            clean = re.sub(r"(\[CITE\])(\s*\[CITE\])+", r"\1", clean)
            clean = re.sub(r"\s+([,.;:])", r"\1", clean).strip()[:600]
            for i in ids:
                if occurrences[i]["sentence"] is None:
                    occurrences[i]["sentence"] = clean
    return occurrences, nocite_star


# ─────────────────────────────────────────────────────────────────────────────
# 7. Ground truth
# ─────────────────────────────────────────────────────────────────────────────

MIN_REFS, MAX_REFS, MIN_CITES = 5, 150, 5
MAX_GHOST_RATIO, MAX_ORPHAN_RATIO, MAX_UNRESOLVED_INPUTS = 0.15, 0.25, 3


def build_ground_truth(files: Dict[str, str]) -> dict:
    """Từ mã nguồn LaTeX -> ground truth parser. Ném ``Reject`` nếu không đủ tin cậy."""
    main = find_main_tex(files)
    if main is None:
        raise Reject("no_main_tex")
    flat, unresolved = flatten_tex(files, main)
    if unresolved > MAX_UNRESOLVED_INPUTS:
        raise Reject("unresolved_inputs")
    bib, bib_source = extract_bibliography(files, main, flat)
    if len(bib) < MIN_REFS:
        raise Reject("too_few_refs")
    if len(bib) > MAX_REFS:
        raise Reject("too_many_refs")

    occ, nocite_star = extract_citations(flat)
    if nocite_star:
        raise Reject("nocite_star")
    if len(occ) < MIN_CITES:
        raise Reject("too_few_cites")

    index = {b["key"]: i + 1 for i, b in enumerate(bib)}
    cited_counts: Counter = Counter()
    first_sentence: Dict[str, Optional[str]] = {}
    for o in occ:
        o["ref_indices"] = [index[k] for k in o["keys"] if k in index]
        for k in o["keys"]:
            cited_counts[k] += 1
            if first_sentence.get(k) is None:
                first_sentence[k] = o["sentence"]

    unique_cited = set(cited_counts)
    ghost = sorted(k for k in unique_cited if k not in index)
    orphan = [b["key"] for b in bib if b["key"] not in unique_cited]
    if unique_cited and len(ghost) / len(unique_cited) > MAX_GHOST_RATIO:
        raise Reject("ghost_ratio_high")
    if len(orphan) / len(bib) > MAX_ORPHAN_RATIO:
        raise Reject("orphan_ratio_high")

    references = [
        {
            "index": i + 1,
            "key": b["key"],
            "natbib_label": b["natbib_label"],
            "raw_text": b["raw_text"],
            "cited_count": cited_counts.get(b["key"], 0),
            "first_sentence": first_sentence.get(b["key"]),
        }
        for i, b in enumerate(bib)
    ]
    for r in references:
        if len(r["raw_text"]) < 15:
            raise Reject("reference_text_too_short")
    return {
        "bibliography_source": bib_source,
        "references": references,
        "in_text_citations": occ,
        "ghost_keys": ghost,
        "orphan_keys": orphan,
        "stats": {
            "n_references": len(bib),
            "n_in_text_citations": len(occ),
            "n_unique_cited": len(unique_cited),
            "n_ghost": len(ghost),
            "n_orphan": len(orphan),
        },
    }


# ─────────────────────────────────────────────────────────────────────────────
# 8. Đối chiếu với PDF
# ─────────────────────────────────────────────────────────────────────────────

MIN_REF_MATCH_RATIO = 0.70


def _norm_words(s: str) -> List[str]:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).split()


def pdf_text(pdf_bytes: bytes) -> Tuple[str, int]:
    """Trả (văn bản toàn bộ PDF, số trang) bằng PyMuPDF."""
    try:
        import pymupdf as fitz  # type: ignore
    except ImportError:  # pragma: no cover
        import fitz  # type: ignore
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        n = doc.page_count
        text = "\n".join(page.get_text("text") for page in doc)
    return text, n


def ref_match_ratio(references: Sequence[dict], pdf_full_text: str) -> float:
    """Tỉ lệ tham khảo có ≥ 1 cụm 6 từ liên tiếp xuất hiện trong PDF (chịu lỗi xuống dòng/gạch nối)."""
    joined = re.sub(r"-\s*\n\s*", "", pdf_full_text)
    hay = " " + " ".join(_norm_words(joined)) + " "
    if not references:
        return 0.0
    hits = 0
    for r in references:
        w = _norm_words(r["raw_text"])
        if len(w) < 6:
            probes = [" ".join(w)] if w else []
        else:
            mid = len(w) // 3
            probes = [" ".join(w[mid:mid + 6]), " ".join(w[1:7])]
        if any(p and (" " + p + " ") in hay for p in probes):
            hits += 1
    return hits / len(references)


_NUM_MARK = re.compile(r"\[\s*\d{1,3}(?:\s*[,–\-]\s*\d{1,3})*\s*\]")
_AY_MARK = re.compile(r"\([A-Z][A-Za-z\-']+(?: et al\.?| and [A-Z][A-Za-z\-']+)?,? (?:19|20)\d\d[a-z]?[;,)]")


def detect_marker_style(pdf_full_text: str) -> str:
    n, ay = len(_NUM_MARK.findall(pdf_full_text)), len(_AY_MARK.findall(pdf_full_text))
    if n >= 5 and n > 1.5 * ay:
        return "numeric"
    if ay >= 5 and ay > 1.5 * n:
        return "author_year"
    return "mixed_or_unknown"


def has_reference_heading(pdf_full_text: str) -> bool:
    return bool(re.search(r"^\s*(?:\d+\.?\s*)?(references|bibliography)\s*$", pdf_full_text, re.I | re.M))


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# 9. Chia Train / Dev / Test chống rò rỉ ở cấp tài liệu
# ─────────────────────────────────────────────────────────────────────────────


def _norm_title(t: str) -> str:
    return " ".join(_norm_words(t))


def _norm_author(a: str) -> Optional[str]:
    w = _norm_words(a)
    return " ".join(w) if len(w) >= 2 else None  # bỏ tên chỉ có 1 token (tránh gộp nhầm)


class _DSU:
    def __init__(self, n: int):
        self.p = list(range(n))

    def find(self, x: int) -> int:
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def build_clusters(docs: Sequence[dict]) -> List[List[int]]:
    """Gộp tài liệu chung tiêu đề chuẩn hóa hoặc chung tác giả (họ tên đầy đủ) vào một cụm."""
    dsu = _DSU(len(docs))
    owner: Dict[str, int] = {}
    for i, d in enumerate(docs):
        keys = ["t:" + _norm_title(d["title"])]
        keys += ["a:" + a for a in filter(None, (_norm_author(x) for x in d["authors"]))]
        for k in keys:
            if k in owner:
                dsu.union(owner[k], i)
            else:
                owner[k] = i
    groups: Dict[int, List[int]] = defaultdict(list)
    for i in range(len(docs)):
        groups[dsu.find(i)].append(i)
    return list(groups.values())


def split_documents(
    docs: Sequence[dict],
    seed: int = 42,
    ratios: Tuple[float, float, float] = (0.70, 0.15, 0.15),
) -> Dict[str, List[int]]:
    """
    Gán *cụm* tài liệu vào train/dev/test sao cho tỉ lệ gần mục tiêu, kèm cân bằng chuyên ngành.
    Cụm lớn xếp trước; mỗi cụm vào split đang thiếu nhiều nhất (theo tổng và theo chuyên ngành).
    """
    names = ("train", "dev", "test")
    total = len(docs)
    targets = [r * total for r in ratios]
    rng = random.Random(seed)
    clusters = build_clusters(docs)
    clusters.sort(key=lambda c: (-len(c), min(docs[i]["arxiv_id"] for i in c)))
    rng.shuffle(clusters)
    clusters.sort(key=lambda c: -len(c))  # ổn định: lớn trước, ngẫu nhiên có seed khi bằng nhau

    out: Dict[str, List[int]] = {n: [] for n in names}
    counts = [0, 0, 0]
    cat_counts: List[Counter] = [Counter(), Counter(), Counter()]
    cat_total = Counter(d["primary_category"] for d in docs)
    for c in clusters:
        cats = Counter(docs[i]["primary_category"] for i in c)
        best, best_score = 0, None
        for s in range(3):
            if counts[s] + len(c) > targets[s] + max(1.0, 0.02 * total) and any(
                counts[o] + len(c) <= targets[o] + max(1.0, 0.02 * total) for o in range(3)
            ):
                continue
            deficit = (targets[s] - counts[s]) / max(targets[s], 1e-9)
            cat_def = sum(
                cats[k] * (ratios[s] - cat_counts[s][k] / max(cat_total[k], 1)) for k in cats
            )
            score = deficit + 0.3 * cat_def
            if best_score is None or score > best_score:
                best, best_score = s, score
        out[names[best]].extend(c)
        counts[best] += len(c)
        for k, v in cats.items():
            cat_counts[best][k] += v
    for n in names:
        out[n].sort(key=lambda i: docs[i]["arxiv_id"])
    return out
