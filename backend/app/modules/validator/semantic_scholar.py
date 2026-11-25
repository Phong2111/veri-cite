"""
Semantic Scholar API Client — tra cứu paper qua Academic Graph API.

Semantic Scholar có dữ liệu abstract phong phú (quan trọng cho Tầng 3)
và hỗ trợ tra cứu theo DOI, title, paperId.

Endpoints chính:
- Paper by ID:  GET /graph/v1/paper/{paper_id}
- Paper search: GET /graph/v1/paper/search?query=...

Rate limit: 0.5 req/s (shared pool), 1.0 req/s (standard API key;
configurable via SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT), with adaptive step-down
and consecutive-429 circuit breaker.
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

_BASE_URL = "https://api.semanticscholar.org/graph/v1"

# Fields cần lấy — bao gồm abstract cho Tầng 3
_PAPER_FIELDS = "title,authors,year,abstract,venue,externalIds,url,citationCount"

# Adaptive throttling & burst circuit breaker cho Semantic Scholar (hay trả 429 không có Retry-After)
_CONSECUTIVE_429_CIRCUIT_THRESHOLD = 4
_BURST_COOLDOWN_SECONDS = 30.0
_MIN_ADAPTIVE_RATE = 0.35


class SemanticScholarClient(AcademicAPIClient):
    """
    Client cho Semantic Scholar Academic Graph API.

    Ưu tiên sử dụng khi cần abstract (cho Tầng 3 similarity check).
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        self._timeout = self._settings.HTTP_TIMEOUT
        self._max_retries = self._settings.HTTP_MAX_RETRIES
        self._backoff_factor = self._settings.HTTP_BACKOFF_FACTOR
        self._base_rate_limit = self._settings.semantic_scholar_rate
        self._rate_limit = self._base_rate_limit
        self._last_request_time: float = 0.0
        self._next_allowed_time: float = 0.0
        self._cooldown_until: float = 0.0
        self._consecutive_429: int = 0
        self._rate_lock = threading.Lock()
        self.last_error: Optional[str] = None

        self.reconfigure()

    def reconfigure(self) -> None:
        """Áp dụng lại API key / rate limit từ settings khi admin đổi cấu hình."""
        with self._rate_lock:
            self._cooldown_until = 0.0
            self._next_allowed_time = 0.0
            self._consecutive_429 = 0
            self._base_rate_limit = self._settings.semantic_scholar_rate
            self._rate_limit = self._base_rate_limit
        self._headers: Dict[str, str] = {
            "Accept": "application/json",
        }

        api_key = self._settings.SEMANTIC_SCHOLAR_API_KEY
        if api_key:
            self._headers["x-api-key"] = api_key
            logger.info(
                "Semantic Scholar client initialized with API key (rate=%.2f req/s)",
                self._rate_limit,
            )
        else:
            logger.info(
                "Semantic Scholar client initialized without API key (rate=%.2f req/s)",
                self._rate_limit,
            )

    @property
    def source_name(self) -> APISource:
        return APISource.SEMANTIC_SCHOLAR

    # ─── Rate Limiting ────────────────────────────────────────────────

    def _wait_for_rate_limit(self) -> None:
        """Tuân thủ rate limit + shared backoff gate an toàn đa luồng."""
        with self._rate_lock:
            now = time.monotonic()
            target = self._next_allowed_time
            if self._rate_limit > 0:
                min_interval = 1.0 / self._rate_limit
                target = max(target, self._last_request_time + min_interval)
            wait = target - now
            if wait > 0:
                time.sleep(wait)
                now = time.monotonic()
            self._last_request_time = now
            if self._next_allowed_time <= target:
                self._next_allowed_time = 0.0

    def _record_success(self) -> None:
        """Reset đếm 429 liên tiếp và phục hồi dần rate limit sau phản hồi thành công."""
        with self._rate_lock:
            self._consecutive_429 = 0
            if self._base_rate_limit > 0 and self._rate_limit > 0:
                self._rate_limit = min(self._base_rate_limit, self._rate_limit * 1.1)

    # ─── HTTP Helper ──────────────────────────────────────────────────

    def _request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """Gọi API với retry, shared backoff gate, adaptive throttling và circuit breaker."""
        self.last_error = None
        now = time.monotonic()
        if now < self._cooldown_until:
            remaining = self._cooldown_until - now
            self.last_error = f"S2 HTTP 429 quota cooldown ({remaining:.0f}s remaining)"
            return None

        last_err: Optional[str] = None
        for attempt in range(1, self._max_retries + 1):
            self._wait_for_rate_limit()
            # Kiểm tra lại cooldown sau khi chờ lock (tránh worker khác vừa mở circuit breaker)
            now = time.monotonic()
            if now < self._cooldown_until:
                remaining = self._cooldown_until - now
                self.last_error = f"S2 HTTP 429 quota cooldown ({remaining:.0f}s remaining)"
                return None

            try:
                resp = requests.get(
                    url,
                    params=params,
                    headers=self._headers,
                    timeout=self._timeout,
                )

                if resp.status_code == 200:
                    self._record_success()
                    self.last_error = None
                    return resp.json()

                if resp.status_code == 404:
                    self._record_success()
                    logger.debug("S2 404 | url=%s", url)
                    self.last_error = None
                    return None

                if resp.status_code == 429:
                    retry_after = parse_retry_after_seconds(resp.headers.get("Retry-After"))
                    if retry_after is not None and retry_after > QUOTA_ABORT_THRESHOLD_SECONDS:
                        cooldown = min(retry_after, QUOTA_COOLDOWN_SECONDS)
                        with self._rate_lock:
                            self._cooldown_until = time.monotonic() + cooldown
                            self._consecutive_429 = 0
                            self._next_allowed_time = 0.0
                        self.last_error = (
                            f"S2 HTTP 429 quota exhausted (Retry-After={retry_after:.0f}s)"
                        )
                        logger.warning(
                            "S2 quota exhausted (Retry-After=%.0fs); failing fast and cooling down %.0fs",
                            retry_after, cooldown,
                        )
                        return None

                    wait = (
                        min(max(retry_after, 1.0), MAX_RETRY_AFTER_WAIT_SECONDS)
                        if retry_after is not None
                        else min(
                            MAX_RETRY_AFTER_WAIT_SECONDS,
                            max(1.2, self._backoff_factor * (1.5 ** attempt)),
                        )
                    )
                    tripped = False
                    new_rate = self._rate_limit
                    with self._rate_lock:
                        self._consecutive_429 += 1
                        if self._rate_limit > 0:
                            self._rate_limit = max(_MIN_ADAPTIVE_RATE, self._rate_limit * 0.7)
                            new_rate = self._rate_limit
                        if self._consecutive_429 >= _CONSECUTIVE_429_CIRCUIT_THRESHOLD:
                            self._cooldown_until = time.monotonic() + _BURST_COOLDOWN_SECONDS
                            self._consecutive_429 = 0
                            self._next_allowed_time = 0.0
                            tripped = True
                        else:
                            self._next_allowed_time = max(
                                self._next_allowed_time, time.monotonic() + wait
                            )

                    if tripped:
                        self.last_error = (
                            f"S2 HTTP 429 consecutive rate limit cooldown "
                            f"({_BURST_COOLDOWN_SECONDS:.0f}s)"
                        )
                        logger.warning(
                            "S2 hit %d consecutive 429 responses; cooling down %.0fs (rate=%.2f req/s)",
                            _CONSECUTIVE_429_CIRCUIT_THRESHOLD,
                            _BURST_COOLDOWN_SECONDS,
                            new_rate,
                        )
                        return None

                    last_err = "S2 HTTP 429 rate limited"
                    logger.warning(
                        "S2 rate limited (429), backoff %.1fs (attempt %d/%d, rate=%.2f req/s)",
                        wait, attempt, self._max_retries, new_rate,
                    )
                    if attempt < self._max_retries:
                        continue
                    break

                last_err = f"S2 HTTP {resp.status_code}"
                logger.warning(
                    "S2 HTTP %d | url=%s | attempt=%d",
                    resp.status_code, url, attempt,
                )

            except requests.exceptions.Timeout:
                last_err = f"S2 timeout after {self._timeout}s"
                logger.warning("S2 timeout | url=%s | attempt=%d", url, attempt)
            except requests.exceptions.RequestException as exc:
                self.last_error = f"S2 request error: {exc}"
                logger.error("S2 request error: %s", exc)
                return None

        self.last_error = last_err or f"S2 exhausted {self._max_retries} retries"
        logger.error("S2: all %d retries exhausted for %s", self._max_retries, url)
        return None

    # ─── Response Parsing ─────────────────────────────────────────────

    @staticmethod
    def _parse_paper(data: Dict[str, Any]) -> ExternalPaperRecord:
        """Chuyển đổi S2 paper object → ExternalPaperRecord."""

        title = data.get("title", "")

        # Authors
        authors: List[str] = []
        for author_obj in data.get("authors", []):
            name = author_obj.get("name", "")
            if name:
                authors.append(name)

        year = data.get("year")
        abstract = data.get("abstract")
        venue = data.get("venue") or None

        # DOI từ externalIds
        external_ids = data.get("externalIds") or {}
        doi = external_ids.get("DOI")

        # URL with mandatory utm_source=api per Semantic Scholar API License
        url = data.get("url")
        if url:
            sep = "&" if "?" in url else "?"
            if "utm_source=" not in url:
                url = f"{url}{sep}utm_source=api"

        # S2 paperId
        paper_id = data.get("paperId", "")

        return ExternalPaperRecord(
            source=APISource.SEMANTIC_SCHOLAR,
            title=title,
            authors=authors,
            year=year,
            doi=doi,
            venue=venue,
            abstract=abstract,
            url=url,
            external_id=paper_id,
            attribution="Powered by Semantic Scholar (AI2)",
            raw_response=data,
        )

    # ─── Public Interface ─────────────────────────────────────────────

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng DOI (hoặc arXiv ID khi DOI là DataCite arXiv prefix).

        Endpoints:
        - GET /graph/v1/paper/DOI:{doi}?fields=...
        - GET /graph/v1/paper/ARXIV:{arxiv_id}?fields=...
        """
        doi = doi.strip()
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
        doi = re.sub(r"^doi:", "", doi, flags=re.IGNORECASE).strip()

        if doi.lower().startswith("10.5555/"):
            self.last_error = None
            logger.debug("S2 skipping non-DOI ACM handle prefix: %s", doi)
            return None

        arxiv_match = re.match(r"^(?:10\.48550/arxiv\.|arxiv:)(.+)$", doi, re.IGNORECASE)
        if arxiv_match:
            arxiv_id = re.sub(r"v\d+$", "", arxiv_match.group(1).strip(), flags=re.IGNORECASE)
            url = f"{_BASE_URL}/paper/ARXIV:{arxiv_id}"
            logger.info("S2 arXiv lookup (from %s): %s", doi, arxiv_id)
        else:
            url = f"{_BASE_URL}/paper/DOI:{doi}"
            logger.info("S2 DOI lookup: %s", doi)

        data = self._request(url, params={"fields": _PAPER_FIELDS})
        if data is None:
            return None

        # S2 trả 404 cho DOI không tồn tại, đã handle ở _request
        if "paperId" not in data:
            return None

        record = self._parse_paper(data)
        logger.info(
            "S2 DOI found: '%s' by %s (%s)",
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

        Endpoint: GET /graph/v1/paper/search?query={title}&fields=...

        Semantic Scholar search API không hỗ trợ author filter trực tiếp,
        nhưng author names trong query giúp tăng relevance.
        """
        if not title or len(title.strip()) < 5:
            logger.debug("S2: title quá ngắn, bỏ qua")
            return None

        # Thêm họ tác giả vào query để tăng precision
        query = title.strip()
        target_surname = ""
        if authors and len(authors) > 0:
            first_author_last = extract_search_surname(authors[0])
            if first_author_last and len(first_author_last) > 1:
                query = f"{query} {first_author_last}"
                target_surname = first_author_last.lower()

        params = {
            "query": query,
            "fields": _PAPER_FIELDS,
            "limit": 5,
        }

        logger.info("S2 title search: '%s'", query[:80])

        url = f"{_BASE_URL}/paper/search"
        data = self._request(url, params=params)
        if data is None:
            return None

        results = data.get("data", [])
        if not results:
            logger.info("S2: no results for query '%s'", query[:60])
            return None

        # Score all returned candidates by normalized title overlap + primary author surname match
        query_norm = quick_normalize_tokens(title)
        best_record: Optional[ExternalPaperRecord] = None
        best_score = -1.0
        for item in results:
            cand = self._parse_paper(item)
            score = token_overlap_score(query_norm, quick_normalize_tokens(cand.title))
            if target_surname and cand.authors:
                cand_surnames = {extract_search_surname(a).lower() for a in cand.authors if a}
                if target_surname in cand_surnames:
                    score += 0.03
            if score > best_score:
                best_score = score
                best_record = cand

        if best_record is None:
            return None

        logger.info(
            "S2 title found: '%s' (%s, score=%.2f) | total results=%d",
            best_record.title[:60],
            best_record.year,
            best_score,
            data.get("total", 0),
        )
        return best_record
