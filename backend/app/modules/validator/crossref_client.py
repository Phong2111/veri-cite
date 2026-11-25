"""
CrossRef API Client — tra cứu DOI và bibliographic metadata.

CrossRef là nguồn ưu tiên cao nhất cho DOI lookup vì đây là cơ quan
đăng ký DOI chính thức. API miễn phí, không cần key.

Endpoints chính:
- DOI lookup: GET https://api.crossref.org/works/{doi}
- Search:     GET https://api.crossref.org/works?query.bibliographic=...

Rate limit: ~50 req/s cho polite pool (có mailto), ~1 req/s cho anonymous.
"""

import re
import threading
import time
from typing import Any, Dict, List, Optional

import requests

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import APISource
from backend.app.core.logging import get_logger
from backend.app.modules.validator.base import (
    AcademicAPIClient,
    ExternalPaperRecord,
)
from backend.app.modules.validator.client_helpers import (
    MAX_RETRY_AFTER_WAIT_SECONDS,
    QUOTA_ABORT_THRESHOLD_SECONDS,
    QUOTA_COOLDOWN_SECONDS,
    extract_search_surname,
    parse_retry_after_seconds,
    quick_normalize_tokens,
    token_overlap_score,
)

logger = get_logger(__name__)

_BASE_URL = "https://api.crossref.org"


class CrossRefClient(AcademicAPIClient):
    """
    Client cho CrossRef REST API.

    Ưu tiên sử dụng cho DOI lookup. Hỗ trợ cả search theo
    title + author thông qua ``query.bibliographic``.
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        self._timeout = self._settings.HTTP_TIMEOUT
        self._max_retries = self._settings.HTTP_MAX_RETRIES
        self._rate_limit = self._settings.CROSSREF_RATE_LIMIT
        self._last_request_time: float = 0.0
        self._cooldown_until: float = 0.0
        self._rate_lock = threading.Lock()
        self.last_error: Optional[str] = None

        self.reconfigure()

    def reconfigure(self) -> None:
        """Áp dụng lại mailto (polite pool) từ settings khi admin đổi cấu hình."""
        with self._rate_lock:
            self._cooldown_until = 0.0
        # Polite pool: thêm mailto vào User-Agent
        mailto = self._settings.CROSSREF_MAILTO
        self._headers: Dict[str, str] = {
            "Accept": "application/json",
        }
        if mailto:
            self._headers["User-Agent"] = (
                f"VeriCite/1.0 (https://github.com/veri-cite; mailto:{mailto})"
            )
            logger.info("CrossRef client initialized with polite pool (mailto=%s)", mailto)
        else:
            logger.warning(
                "CrossRef client initialized WITHOUT mailto — rate limit sẽ thấp hơn"
            )

    @property
    def source_name(self) -> APISource:
        return APISource.CROSSREF

    # ─── Rate Limiting ────────────────────────────────────────────────

    def _wait_for_rate_limit(self) -> None:
        """Đảm bảo tuân thủ rate limit an toàn đa luồng."""
        if self._rate_limit <= 0:
            return
        min_interval = 1.0 / self._rate_limit
        with self._rate_lock:
            elapsed = time.monotonic() - self._last_request_time
            if elapsed < min_interval:
                sleep_time = min_interval - elapsed
                time.sleep(sleep_time)
            self._last_request_time = time.monotonic()

    # ─── HTTP Helper ──────────────────────────────────────────────────

    def _request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """
        Gọi API với retry và rate limiting.

        Returns:
            JSON response dict nếu thành công, None nếu thất bại.
        """
        self.last_error = None
        now = time.monotonic()
        if now < self._cooldown_until:
            remaining = self._cooldown_until - now
            self.last_error = f"CrossRef HTTP 429 quota cooldown ({remaining:.0f}s remaining)"
            return None

        last_err: Optional[str] = None
        for attempt in range(1, self._max_retries + 1):
            self._wait_for_rate_limit()
            try:
                resp = requests.get(
                    url,
                    params=params,
                    headers=self._headers,
                    timeout=self._timeout,
                )

                if resp.status_code == 200:
                    self.last_error = None
                    return resp.json()

                if resp.status_code == 404:
                    logger.debug("CrossRef 404 | url=%s", url)
                    self.last_error = None
                    return None

                if resp.status_code == 429:
                    retry_after = parse_retry_after_seconds(resp.headers.get("Retry-After"))
                    if retry_after is not None and retry_after > QUOTA_ABORT_THRESHOLD_SECONDS:
                        cooldown = min(retry_after, QUOTA_COOLDOWN_SECONDS)
                        with self._rate_lock:
                            self._cooldown_until = time.monotonic() + cooldown
                        self.last_error = (
                            f"CrossRef HTTP 429 quota exhausted (Retry-After={retry_after:.0f}s)"
                        )
                        logger.warning(
                            "CrossRef quota exhausted (Retry-After=%.0fs); failing fast and cooling down %.0fs",
                            retry_after, cooldown,
                        )
                        return None
                    last_err = "CrossRef HTTP 429 rate limited"
                    wait = (
                        min(max(retry_after, 1.0), MAX_RETRY_AFTER_WAIT_SECONDS)
                        if retry_after is not None
                        else min(float(2 ** attempt), MAX_RETRY_AFTER_WAIT_SECONDS)
                    )
                    logger.warning(
                        "CrossRef rate limited (429), retrying in %.1fs (attempt %d/%d)",
                        wait, attempt, self._max_retries,
                    )
                    if attempt < self._max_retries:
                        time.sleep(wait)
                        with self._rate_lock:
                            self._last_request_time = time.monotonic()
                        continue
                    break

                last_err = f"CrossRef HTTP {resp.status_code}"
                logger.warning(
                    "CrossRef HTTP %d | url=%s | attempt=%d",
                    resp.status_code, url, attempt,
                )

            except requests.exceptions.Timeout:
                last_err = f"CrossRef timeout after {self._timeout}s"
                logger.warning("CrossRef timeout | url=%s | attempt=%d", url, attempt)
            except requests.exceptions.RequestException as exc:
                self.last_error = f"CrossRef request error: {exc}"
                logger.error("CrossRef request error: %s", exc)
                return None

        self.last_error = last_err or f"CrossRef exhausted {self._max_retries} retries"
        logger.error("CrossRef: all %d retries exhausted for %s", self._max_retries, url)
        return None

    # ─── Response Parsing ─────────────────────────────────────────────

    @staticmethod
    def _parse_work(item: Dict[str, Any]) -> ExternalPaperRecord:
        """Chuyển đổi CrossRef work item → ExternalPaperRecord."""

        # Title (+ subtitle when present and not duplicated in title)
        title_list = item.get("title", [])
        title = title_list[0].strip() if title_list and isinstance(title_list[0], str) else ""
        subtitles = item.get("subtitle") or []
        if title and subtitles and isinstance(subtitles[0], str):
            sub = subtitles[0].strip()
            if sub and sub.lower() not in title.lower():
                title = f"{title}: {sub}"

        # Authors
        authors: List[str] = []
        for author in item.get("author", []):
            family = author.get("family", "")
            given = author.get("given", "")
            if family:
                name = f"{family}, {given}".strip(", ") if given else family
                authors.append(name)

        # Year — từ published-print hoặc published-online hoặc issued
        year: Optional[int] = None
        for date_field in ("published-print", "published-online", "issued", "created"):
            date_parts = item.get(date_field, {}).get("date-parts", [[]])
            if date_parts and date_parts[0] and date_parts[0][0]:
                year = int(date_parts[0][0])
                break

        # DOI
        doi = item.get("DOI", "")

        # Venue
        venue_list = item.get("container-title", [])
        venue = venue_list[0] if venue_list else None

        # Abstract (CrossRef sometimes has it, with JATS tags)
        abstract_raw = item.get("abstract", "")
        abstract = re.sub(r"<[^>]+>", "", abstract_raw).strip() if abstract_raw else None

        # URL
        url = item.get("URL") or (f"https://doi.org/{doi}" if doi else None)

        return ExternalPaperRecord(
            source=APISource.CROSSREF,
            title=title,
            authors=authors,
            year=year,
            doi=doi if doi else None,
            venue=venue,
            abstract=abstract,
            url=url,
            external_id=doi,
            attribution="Crossref (Metadata CC0)",
            raw_response=item,
        )

    # ─── Public Interface ─────────────────────────────────────────────

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng DOI trực tiếp.

        Endpoint: GET /works/{doi}
        Đây là phương thức chính xác nhất — DOI là định danh duy nhất.
        """
        # Normalize DOI: remove URL prefix
        doi = doi.strip()
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
        doi = re.sub(r"^doi:", "", doi, flags=re.IGNORECASE).strip()

        lower_doi = doi.lower()
        if lower_doi.startswith("10.48550/arxiv.") or lower_doi.startswith("10.5555/"):
            self.last_error = None
            logger.debug("CrossRef skipping non-CrossRef DOI prefix: %s", doi)
            return None

        url = f"{_BASE_URL}/works/{doi}"
        logger.info("CrossRef DOI lookup: %s", doi)

        data = self._request(url)
        if data is None:
            return None

        message = data.get("message")
        if not message:
            return None

        record = self._parse_work(message)
        logger.info(
            "CrossRef DOI found: '%s' by %s (%s)",
            record.title[:60],
            ", ".join(record.authors[:2]),
            record.year,
        )
        return record

    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng title (+ author tùy chọn).

        Endpoint: GET /works?query.bibliographic={title}&query.author={author}

        So khớp sơ bộ title trong danh sách kết quả để chọn candidate
        phù hợp nhất thay vì luôn lấy items[0].
        """
        if not title or len(title.strip()) < 5:
            logger.debug("CrossRef: title quá ngắn, bỏ qua")
            return None

        params: Dict[str, Any] = {
            "query.bibliographic": title.strip(),
            "rows": 5,
            "select": (
                "DOI,title,subtitle,author,published-print,published-online,"
                "issued,container-title,abstract,URL"
            ),
        }

        # Thêm author filter nếu có (extract family surname properly for Western and Vietnamese names)
        target_surname = ""
        if authors:
            first_author = extract_search_surname(authors[0])
            if first_author:
                params["query.author"] = first_author
                target_surname = first_author.lower()

        logger.info(
            "CrossRef title search: '%s' | author=%s",
            title[:60],
            params.get("query.author", "N/A"),
        )

        url = f"{_BASE_URL}/works"
        data = self._request(url, params=params)
        if data is None:
            return None

        items = data.get("message", {}).get("items", [])
        if not items:
            logger.info("CrossRef: no results for title '%s'", title[:60])
            return None

        # Chọn candidate có title + author khớp nhất và ưu tiên ấn bản gốc năm sớm hơn khi trùng khít
        query_norm = self._quick_normalize(title)
        best_record = None
        best_key = (-1.0, 0)
        best_score = -1.0

        def _score_candidate(q_norm: set, rec: ExternalPaperRecord) -> tuple[float, tuple[float, int]]:
            cand_norm = self._quick_normalize(rec.title)
            base_score = self._token_overlap(q_norm, cand_norm)
            author_bonus = 0.0
            if target_surname and rec.authors:
                cand_surnames = {extract_search_surname(a).lower() for a in rec.authors if a}
                if target_surname in cand_surnames:
                    author_bonus = 0.03
            total_score = base_score + author_bonus
            # When title overlap is exact/near-exact (>= 0.95), prefer the earliest original year over reprints
            year_tiebreak = -(rec.year if rec.year is not None else 9999) if base_score >= 0.95 else 0
            return total_score, (round(total_score, 4), year_tiebreak)

        for item in items:
            record = self._parse_work(item)
            score, key = _score_candidate(query_norm, record)
            logger.debug(
                "CrossRef candidate: '%s' (%s) → score=%.2f",
                record.title[:60], record.year, score,
            )
            if key > best_key:
                best_key = key
                best_score = score
                best_record = record

        # Fallback: nếu score thấp (< 0.6) và title có subtitle / edition, thử tìm theo main title
        if (best_record is None or best_score < 0.6) and (" - " in title or ": " in title or "–" in title or "Edition" in title):
            cleaned_title = re.sub(r"\s*[-–,]\s*\d+\w*\s+Edition.*$", "", title, flags=re.I).strip()
            main_title = re.split(r"\s+[-–:]\s+", cleaned_title)[0].strip()
            if main_title and len(main_title) >= 8 and main_title != title:
                logger.info("CrossRef: retry search with main title '%s'", main_title[:60])
                params["query.bibliographic"] = main_title
                data = self._request(url, params=params)
                if data:
                    retry_items = data.get("message", {}).get("items", [])
                    main_norm = self._quick_normalize(main_title)
                    for item in retry_items:
                        record = self._parse_work(item)
                        score, key = _score_candidate(main_norm, record)
                        if key > best_key:
                            best_key = key
                            best_score = score
                            best_record = record

        if best_record is None:
            return None

        logger.info(
            "CrossRef title found: '%s' (match_score=%.2f) | candidates=%d",
            best_record.title[:60], best_score, len(items),
        )
        return best_record

    @staticmethod
    def _quick_normalize(text: str) -> set:
        """Normalize title to diacritic-folded token set via shared helper."""
        return quick_normalize_tokens(text)

    @staticmethod
    def _token_overlap(set_a: set, set_b: set) -> float:
        """Jaccard-like overlap between two token sets."""
        return token_overlap_score(set_a, set_b)

