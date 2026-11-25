"""CORE API v3 Client — optional academic repository search gated by CORE_API_KEY."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import APISource
from backend.app.core.logging import get_logger
from backend.app.core.text_utils import normalize_doi
from backend.app.modules.validator.base import (
    AcademicAPIClient,
    ExternalPaperRecord,
)
from backend.app.modules.validator.client_helpers import (
    RateLimitedJsonClient,
    extract_search_surname,
    pick_best_record_candidate,
)

logger = get_logger(__name__)

_CORE_SEARCH_URL = "https://api.core.ac.uk/v3/search/works"


class COREClient(RateLimitedJsonClient, AcademicAPIClient):
    """AcademicAPIClient for CORE v3 (automatically inactive when CORE_API_KEY is empty)."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        super().__init__(
            rate_limit=getattr(self._settings, "CORE_RATE_LIMIT", 1.0),
            timeout=self._settings.HTTP_TIMEOUT,
            max_retries=self._settings.HTTP_MAX_RETRIES,
            backoff_factor=self._settings.HTTP_BACKOFF_FACTOR,
        )
        self.reconfigure()

    def reconfigure(self) -> None:
        self._reset_cooldown()
        self._api_key = (getattr(self._settings, "CORE_API_KEY", "") or "").strip()
        self._rate_limit = getattr(self._settings, "CORE_RATE_LIMIT", 1.0)
        self._headers = {
            "Accept": "application/json",
            "User-Agent": "VeriCite/1.0 (https://github.com/veri-cite)",
        }
        if self._api_key:
            self._headers["Authorization"] = f"Bearer {self._api_key}"

    @property
    def is_configured(self) -> bool:
        return bool(self._api_key)

    @property
    def source_name(self) -> APISource:
        return APISource.CORE

    def _parse_work(self, item: Dict[str, Any]) -> Optional[ExternalPaperRecord]:
        title = (item.get("title") or "").strip()
        if not title:
            return None

        authors: List[str] = []
        for a in item.get("authors") or []:
            if isinstance(a, dict) and str(a.get("name") or "").strip():
                authors.append(str(a["name"]).strip())
            elif isinstance(a, str) and a.strip():
                authors.append(a.strip())

        year: Optional[int] = None
        raw_year = item.get("yearPublished")
        if raw_year is not None:
            try:
                year = int(str(raw_year)[:4])
            except ValueError:
                year = None

        venue = None
        journals = item.get("journals") or []
        if journals and isinstance(journals[0], dict):
            venue = (journals[0].get("title") or "").strip() or None
        elif item.get("publisher"):
            venue = str(item["publisher"]).strip() or None

        urls = item.get("sourceFulltextUrls") or []
        url = (item.get("downloadUrl") or (urls[0] if urls else None) or None)
        if isinstance(url, str):
            url = url.strip() or None

        return ExternalPaperRecord(
            source=APISource.CORE,
            title=title,
            authors=authors,
            year=year,
            doi=normalize_doi(str(item.get("doi") or "")) or None,
            venue=venue,
            abstract=(item.get("abstract") or "").strip() or None,
            url=url,
            external_id=str(item.get("id") or "") or None,
            attribution="CORE Aggregated Open Research",
            raw_response=item,
        )

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        if not self.is_configured:
            return None
        norm_doi = normalize_doi(doi)
        if not norm_doi:
            return None
        data = self._request_json(
            _CORE_SEARCH_URL,
            params={"q": f'doi:"{norm_doi}"', "limit": 3},
            source_label="CORE",
        )
        for item in (data or {}).get("results") or []:
            rec = self._parse_work(item)
            if rec is not None:
                return rec
        return None

    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        if not self.is_configured or not title or len(title.strip()) < 5:
            return None
        clean_title = title.replace('"', " ").strip()
        q = f'title:"{clean_title}"'
        if authors:
            surname = extract_search_surname(authors[0])
            if surname:
                q = f'{q} AND authors:"{surname}"'

        data = self._request_json(
            _CORE_SEARCH_URL,
            params={"q": q, "limit": 5},
            source_label="CORE",
        )
        results = (data or {}).get("results") or []
        if not results and authors:
            data = self._request_json(
                _CORE_SEARCH_URL,
                params={"q": f'title:"{clean_title}"', "limit": 5},
                source_label="CORE",
            )
            results = (data or {}).get("results") or []

        records = [rec for item in results if (rec := self._parse_work(item)) is not None]
        if not records:
            return None

        best_rec, _ = pick_best_record_candidate(title, records, lambda r: r.title)
        return best_rec
