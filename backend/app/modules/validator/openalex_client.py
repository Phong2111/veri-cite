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
        self._mailto = self._settings.OPENALEX_MAILTO

        self._headers: Dict[str, str] = {
            "Accept": "application/json",
            "User-Agent": "VeriCite/1.0",
        }

        if self._mailto:
            logger.info("OpenAlex client initialized with mailto=%s", self._mailto)
        else:
            logger.warning("OpenAlex client initialized WITHOUT mailto")

    @property
    def source_name(self) -> APISource:
        return APISource.OPENALEX

    # ─── Rate Limiting ────────────────────────────────────────────────

    def _wait_for_rate_limit(self) -> None:
        if self._rate_limit <= 0:
            return
        min_interval = 1.0 / self._rate_limit
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
        self._last_request_time = time.monotonic()

    # ─── HTTP Helper ──────────────────────────────────────────────────

    def _request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """Gọi API với retry."""
        if params is None:
            params = {}

        # Thêm mailto vào mọi request
        if self._mailto:
            params["mailto"] = self._mailto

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
                    logger.debug("OpenAlex 404 | url=%s", url)
                    return None

                if resp.status_code == 429:
                    wait = 2 ** attempt
                    logger.warning(
                        "OpenAlex rate limited (429), retrying in %ds (attempt %d/%d)",
                        wait, attempt, self._max_retries,
                    )
                    time.sleep(wait)
                    continue

                logger.warning(
                    "OpenAlex HTTP %d | url=%s | attempt=%d",
                    resp.status_code, url, attempt,
                )

            except requests.exceptions.Timeout:
                logger.warning("OpenAlex timeout | url=%s | attempt=%d", url, attempt)
            except requests.exceptions.RequestException as exc:
                logger.error("OpenAlex request error: %s", exc)
                return None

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
            raw_response=data,
        )

    # ─── Public Interface ─────────────────────────────────────────────

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu paper bằng DOI.

        Endpoint: GET /works/doi:{doi}
        """
        doi = doi.strip()
        doi = re.sub(r"^https?://doi\.org/", "", doi)
        doi = re.sub(r"^doi:", "", doi, flags=re.IGNORECASE)

        url = f"{_BASE_URL}/works/doi:{doi}"
        logger.info("OpenAlex DOI lookup: %s", doi)

        data = self._request(url)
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

        # Build filter string
        filter_parts = [f"title.search:{title.strip()}"]

        if authors and len(authors) > 0:
            first_author = authors[0].split(",")[0].strip()
            if first_author and len(first_author) > 1:
                filter_parts.append(f"author.search:{first_author}")

        params: Dict[str, Any] = {
            "filter": ",".join(filter_parts),
            "per_page": 3,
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
        if data is None:
            return None

        results = data.get("results", [])
        if not results:
            logger.info("OpenAlex: no results for title '%s'", title[:60])
            return None

        record = self._parse_work(results[0])
        logger.info(
            "OpenAlex title found: '%s' (%s) | total=%d",
            record.title[:60],
            record.year,
            data.get("meta", {}).get("count", 0),
        )
        return record
