"""
OpenAlex API Client — tra cứu paper trong OpenAlex Works.

OpenAlex là CSDL học thuật mở lớn nhất, bao phủ >250M works.
API miễn phí, rate limit generous (~10 req/s với mailto).

Endpoints chính:
- Paper by DOI:  GET https://api.openalex.org/works/doi:{doi}
- Search:        GET https://api.openalex.org/works?filter=title.search:{title}

Đặc biệt: OpenAlex lưu abstract dạng ``abstract_inverted_index``
(inverted index) → cần reconstruct thành plain text.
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

_BASE_URL = "https://api.openalex.org"


class OpenAlexClient(AcademicAPIClient):
    """
    Client cho OpenAlex REST API.

    Bổ sung coverage: OpenAlex index rất rộng, hữu ích khi CrossRef
    và Semantic Scholar không tìm thấy.
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        self._timeout = self._settings.HTTP_TIMEOUT
        self._max_retries = self._settings.HTTP_MAX_RETRIES
        self._rate_limit = self._settings.OPENALEX_RATE_LIMIT
        self._last_request_time: float = 0.0
        self._cooldown_until: float = 0.0
        self._rate_lock = threading.Lock()
        self.last_error: Optional[str] = None
        self.reconfigure()

    def reconfigure(self) -> None:
        """Áp dụng lại mailto / API key / rate limit từ settings (gọi khi admin đổi cấu hình)."""
        with self._rate_lock:
            self._cooldown_until = 0.0
        self._rate_limit = self._settings.OPENALEX_RATE_LIMIT
        self._mailto = self._settings.OPENALEX_MAILTO
        self._api_key = self._settings.OPENALEX_API_KEY
        self._headers: Dict[str, str] = {
            "Accept": "application/json",
            "User-Agent": (
                f"VeriCite/1.0 (mailto:{self._mailto})"
                if self._mailto
                else "VeriCite/1.0 (https://github.com/veri-cite)"
            ),
        }
        if self._api_key:
            self._headers["Authorization"] = f"Bearer {self._api_key}"
            logger.info("OpenAlex client initialized with API key (rate=%.0f req/s)", self._rate_limit)
        elif self._mailto:
            logger.info(
                "OpenAlex client initialized with polite mailto=%s (rate=%.0f req/s)",
                self._mailto,
                self._rate_limit,
            )
        else:
            logger.warning(
                "OpenAlex client initialized WITHOUT mailto or api_key — using anonymous pool (rate limited to 1 req/s)."
            )
            # Downgrade rate to safe anonymous floor
            self._rate_limit = min(self._rate_limit, 1.0)

    @property
    def source_name(self) -> APISource:
        return APISource.OPENALEX

    # ─── Rate Limiting ────────────────────────────────────────────────

    def _wait_for_rate_limit(self) -> None:
        """Tuân thủ rate limit an toàn đa luồng."""
        if self._rate_limit <= 0:
            return
        min_interval = 1.0 / self._rate_limit
        with self._rate_lock:
            elapsed = time.monotonic() - self._last_request_time
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            self._last_request_time = time.monotonic()

    # ─── HTTP Helper ──────────────────────────────────────────────────

    def _request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """Gọi API với retry và backoff."""
        if params is None:
            params = {}

        # Thêm mailto vào mọi request nếu chưa có API key (backward-compatible)
        if self._mailto and not self._api_key and "mailto" not in params:
            params["mailto"] = self._mailto

        self.last_error = None
        now = time.monotonic()
        if now < self._cooldown_until:
            remaining = self._cooldown_until - now
            self.last_error = f"OpenAlex HTTP 429 quota cooldown ({remaining:.0f}s remaining)"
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
                    logger.debug("OpenAlex 404 | url=%s", url)
                    self.last_error = None
                    return None

                if resp.status_code == 429:
                    retry_after = parse_retry_after_seconds(resp.headers.get("Retry-After"))
                    if retry_after is not None and retry_after > QUOTA_ABORT_THRESHOLD_SECONDS:
                        cooldown = min(retry_after, QUOTA_COOLDOWN_SECONDS)
                        with self._rate_lock:
                            self._cooldown_until = time.monotonic() + cooldown
                        self.last_error = (
                            f"OpenAlex HTTP 429 quota exhausted (Retry-After={retry_after:.0f}s)"
                        )
                        logger.warning(
                            "OpenAlex daily quota exhausted (Retry-After=%.0fs); failing fast and cooling down %.0fs",
                            retry_after, cooldown,
                        )
                        return None
                    last_err = "OpenAlex HTTP 429 rate limited"
                    wait = (
                        min(max(retry_after, 1.0), MAX_RETRY_AFTER_WAIT_SECONDS)
                        if retry_after is not None
                        else min(float(2 ** attempt), MAX_RETRY_AFTER_WAIT_SECONDS)
                    )
                    logger.warning(
                        "OpenAlex rate limited (429), retrying in %.1fs (attempt %d/%d)",
                        wait, attempt, self._max_retries,
                    )
                    if attempt < self._max_retries:
                        time.sleep(wait)
                        with self._rate_lock:
                            self._last_request_time = time.monotonic()
                        continue
                    break

                last_err = f"OpenAlex HTTP {resp.status_code}"
                logger.warning(
                    "OpenAlex HTTP %d | url=%s | attempt=%d",
                    resp.status_code, url, attempt,
                )

            except requests.exceptions.Timeout:
                last_err = f"OpenAlex timeout after {self._timeout}s"
                logger.warning("OpenAlex timeout | url=%s | attempt=%d", url, attempt)
            except requests.exceptions.RequestException as exc:
                self.last_error = f"OpenAlex request error: {exc}"
                logger.error("OpenAlex request error: %s", exc)
                return None

        self.last_error = last_err or f"OpenAlex exhausted {self._max_retries} retries"
        logger.error(
            "OpenAlex: all %d retries exhausted for %s", self._max_retries, url
        )
        return None

    # ─── Abstract Reconstruction ──────────────────────────────────────

    @staticmethod
    def _reconstruct_abstract(inverted_index: Optional[Dict[str, List[int]]]) -> Optional[str]:
        """
        Reconstruct abstract từ OpenAlex ``abstract_inverted_index``.

        OpenAlex lưu abstract dạng: {"word": [pos1, pos2, ...], ...}
        Cần sắp xếp lại theo position để tạo plain text.

        Ví dụ:
            {"We": [0], "study": [1], "the": [2, 5], "impact": [3]}
            → "We study the impact ... the ..."
        """
        if not inverted_index:
            return None

        try:
            word_positions: List[tuple] = []
            for word, positions in inverted_index.items():
                for pos in positions:
                    word_positions.append((pos, word))

            word_positions.sort(key=lambda x: x[0])
            return " ".join(word for _, word in word_positions)
        except (TypeError, ValueError, AttributeError) as exc:
            logger.debug("Failed to reconstruct abstract: %s", exc)
            return None

    # ─── Response Parsing ─────────────────────────────────────────────

    def _parse_work(self, data: Dict[str, Any]) -> ExternalPaperRecord:
        """Chuyển đổi OpenAlex work → ExternalPaperRecord."""

        title = data.get("title", "") or ""

        # Authors — từ authorships
        authors: List[str] = []
        for authorship in data.get("authorships", []):
            author_info = authorship.get("author", {})
            name = author_info.get("display_name", "")
            if name:
                authors.append(name)

        year = data.get("publication_year")

        # DOI — OpenAlex lưu dạng URL https://doi.org/10.xxx
        doi_url = data.get("doi") or ""
        doi = re.sub(r"^https?://doi\.org/", "", doi_url) if doi_url else None

        # Venue — từ primary_location hoặc host_venue
        venue: Optional[str] = None
        primary_location = data.get("primary_location") or {}
        source = primary_location.get("source") or {}
        venue = source.get("display_name")

        # Abstract
        abstract = self._reconstruct_abstract(
            data.get("abstract_inverted_index")
        )

        # URL
        url = data.get("doi") or data.get("id")

        # OpenAlex ID
        openalex_id = data.get("id", "")

        return ExternalPaperRecord(
            source=APISource.OPENALEX,
            title=title,
            authors=authors,
            year=year,
            doi=doi if doi else None,
            venue=venue,
            abstract=abstract,
            url=url,
            external_id=openalex_id,
            attribution="OpenAlex (Catalog Data CC0)",
            raw_response=data,
        )

    # ─── Public Interface ─────────────────────────────────────────────

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng DOI.

        Endpoint: GET /works/doi:{doi}
        """
        doi = doi.strip()
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
        doi = re.sub(r"^doi:", "", doi, flags=re.IGNORECASE).strip()

        if doi.lower().startswith("10.5555/"):
            self.last_error = None
            logger.debug("OpenAlex skipping non-DOI ACM handle prefix: %s", doi)
            return None

        url = f"{_BASE_URL}/works/doi:{doi}"
        logger.info("OpenAlex DOI lookup: %s", doi)

        params = {
            "select": (
                "id,doi,title,authorships,publication_year,"
                "primary_location,abstract_inverted_index"
            )
        }
        data = self._request(url, params=params)
        if data is None:
            return None

        if "id" not in data:
            return None

        record = self._parse_work(data)
        logger.info(
            "OpenAlex DOI found: '%s' by %s (%s)",
            record.title[:60],
            ", ".join(record.authors[:2]),
            record.year,
        )
        return record

    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng title.

        Endpoint: GET /works?filter=title.search:{title}

        OpenAlex hỗ trợ author filter qua:
        ``filter=title.search:{title},author.search:{author}``
        """
        if not title or len(title.strip()) < 5:
            logger.debug("OpenAlex: title quá ngắn, bỏ qua")
            return None

        # Clean title for search: remove commas and special punctuation
        # OpenAlex uses commas to separate filters, so removing literal commas avoids HTTP 400
        clean_title = re.sub(r"[,;:\'\"()\[\]]+", " ", title).strip()
        clean_title = re.sub(r"\s+", " ", clean_title)
        filter_parts = [f"title.search:{clean_title}"]

        if authors and len(authors) > 0:
            surname = extract_search_surname(authors[0])
            if len(surname) > 1:
                filter_parts.append(f"raw_author_name.search:{surname}")

        params: Dict[str, Any] = {
            "filter": ",".join(filter_parts),
            "per_page": 5,
            "select": (
                "id,doi,title,authorships,publication_year,"
                "primary_location,abstract_inverted_index"
            ),
        }

        logger.info(
            "OpenAlex title search: '%s' | filter=%s",
            title[:60],
            params["filter"][:100],
        )

        url = f"{_BASE_URL}/works"
        data = self._request(url, params=params)
        results = (data or {}).get("results", [])

        # Fallback to title-only if author filter returned no results
        if not results and len(filter_parts) > 1:
            logger.info("OpenAlex: 0 results with author filter, retrying with title only")
            fallback_params = {**params, "filter": f"title.search:{clean_title}"}
            data = self._request(url, params=fallback_params)
            results = (data or {}).get("results", [])

        if not results:
            logger.info("OpenAlex: no results for title '%s'", title[:60])
            return None

        # Choose best candidate by token overlap
        query_norm = self._quick_normalize(title)
        best_record = None
        best_score = -1.0

        for item in results:
            rec = self._parse_work(item)
            cand_norm = self._quick_normalize(rec.title)
            score = self._token_overlap(query_norm, cand_norm)
            if score > best_score:
                best_score = score
                best_record = rec

        # Fallback: nếu score thấp (< 0.6) và title có subtitle / edition
        if (best_record is None or best_score < 0.6) and (" - " in title or ": " in title or "–" in title or "Edition" in title):
            cleaned_t = re.sub(r"\s*[-–,]\s*\d+\w*\s+Edition.*$", "", title, flags=re.I).strip()
            main_title = re.split(r"\s+[-–:]\s+", cleaned_t)[0].strip()
            if main_title and len(main_title) >= 8 and main_title != title:
                logger.info("OpenAlex: retry search with main title '%s'", main_title[:60])
                clean_main = re.sub(r"[,;:\'\"()\[\]]+", " ", main_title).strip()
                clean_main = re.sub(r"\s+", " ", clean_main)
                params["filter"] = f"title.search:{clean_main}"
                data = self._request(url, params=params)
                if data:
                    retry_items = data.get("results", [])
                    main_norm = self._quick_normalize(main_title)
                    for item in retry_items:
                        rec = self._parse_work(item)
                        cand_norm = self._quick_normalize(rec.title)
                        score = self._token_overlap(main_norm, cand_norm)
                        if score > best_score:
                            best_score = score
                            best_record = rec

        if best_record is None:
            return None

        logger.info(
            "OpenAlex title found: '%s' (%s, match_score=%.2f) | total=%d",
            best_record.title[:60],
            best_record.year,
            best_score,
            data.get("meta", {}).get("count", 0) if data else 0,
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

