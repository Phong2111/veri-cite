"""
Semantic Scholar API Client — tra cứu paper qua Academic Graph API.

Semantic Scholar có dữ liệu abstract phong phú (quan trọng cho Tầng 3)
và hỗ trợ tra cứu theo DOI, title, paperId.

Endpoints chính:
- Paper by ID:  GET /graph/v1/paper/{paper_id}
- Paper search: GET /graph/v1/paper/search?query=...

Rate limit: 1 req/s (free), 10 req/s (with API key).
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

logger = get_logger(__name__)

_BASE_URL = "https://api.semanticscholar.org/graph/v1"

# Fields cần lấy — bao gồm abstract cho Tầng 3
_PAPER_FIELDS = "title,authors,year,abstract,venue,externalIds,url,citationCount"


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
        self._rate_limit = self._settings.semantic_scholar_rate
        self._last_request_time: float = 0.0
        self._rate_lock = threading.Lock()

        self.reconfigure()

    def reconfigure(self) -> None:
        """Áp dụng lại API key / rate limit từ settings khi admin đổi cấu hình."""
        self._rate_limit = self._settings.semantic_scholar_rate
        self._headers: Dict[str, str] = {
            "Accept": "application/json",
        }

        api_key = self._settings.SEMANTIC_SCHOLAR_API_KEY
        if api_key:
            self._headers["x-api-key"] = api_key
            logger.info(
                "Semantic Scholar client initialized with API key (rate=%.1f req/s)",
                self._rate_limit,
            )
        else:
            logger.info(
                "Semantic Scholar client initialized without API key (rate=%.1f req/s)",
                self._rate_limit,
            )

    @property
    def source_name(self) -> APISource:
        return APISource.SEMANTIC_SCHOLAR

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
        """Gọi API với retry + exponential backoff."""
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
                    return resp.json()

                if resp.status_code == 404:
                    logger.debug("S2 404 | url=%s", url)
                    return None

                if resp.status_code == 429:
                    # Kiểm tra Retry-After header hoặc dùng backoff ngắn hơn tránh kẹt lâu
                    retry_after_hdr = resp.headers.get("Retry-After")
                    if retry_after_hdr:
                        try:
                            wait = max(1.0, float(retry_after_hdr))
                        except ValueError:
                            wait = max(1.5, self._backoff_factor * (1.5 ** attempt))
                    else:
                        wait = max(1.5, min(4.0, self._backoff_factor * (1.5 ** attempt)))

                    logger.warning(
                        "S2 rate limited (429), retrying in %.1fs (attempt %d/%d)",
                        wait, attempt, self._max_retries,
                    )
                    time.sleep(wait)
                    with self._rate_lock:
                        self._last_request_time = time.monotonic()
                    continue

                logger.warning(
                    "S2 HTTP %d | url=%s | attempt=%d",
                    resp.status_code, url, attempt,
                )

            except requests.exceptions.Timeout:
                logger.warning("S2 timeout | url=%s | attempt=%d", url, attempt)
            except requests.exceptions.RequestException as exc:
                logger.error("S2 request error: %s", exc)
                return None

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
        Tra cứu paper bằng DOI.

        Endpoint: GET /graph/v1/paper/DOI:{doi}?fields=...
        """
        doi = doi.strip()
        doi = re.sub(r"^https?://doi\.org/", "", doi)
        doi = re.sub(r"^doi:", "", doi, flags=re.IGNORECASE)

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

        # Thêm tên tác giả vào query để tăng precision
        query = title.strip()
        if authors and len(authors) > 0:
            first_author_last = authors[0].split(",")[0].strip()
            if first_author_last and len(first_author_last) > 1:
                query = f"{query} {first_author_last}"

        params = {
            "query": query,
            "fields": _PAPER_FIELDS,
            "limit": 3,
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

        # Lấy kết quả đầu tiên (highest relevance)
        record = self._parse_paper(results[0])
        logger.info(
            "S2 title found: '%s' (%s) | total results=%d",
            record.title[:60],
            record.year,
            data.get("total", 0),
        )
        return record
