"""DOAJ API v3 Client — free keyless open-access journal article search."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from urllib.parse import quote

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
    pick_best_record_candidate,
)

logger = get_logger(__name__)

_DOAJ_BASE_URL = "https://doaj.org/api/search/articles"


class DOAJClient(RateLimitedJsonClient, AcademicAPIClient):
    """AcademicAPIClient querying DOAJ open-access journal metadata API (no API key required)."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        super().__init__(
            rate_limit=getattr(self._settings, "DOAJ_RATE_LIMIT", 2.0),
            timeout=self._settings.HTTP_TIMEOUT,
            max_retries=self._settings.HTTP_MAX_RETRIES,
            backoff_factor=self._settings.HTTP_BACKOFF_FACTOR,
        )
        self.reconfigure()

    def reconfigure(self) -> None:
        self._reset_cooldown()
        self._rate_limit = getattr(self._settings, "DOAJ_RATE_LIMIT", 2.0)
        self._headers = {
            "Accept": "application/json",
            "User-Agent": "VeriCite/1.0 (https://github.com/veri-cite)",
        }

    @property
    def source_name(self) -> APISource:
        return APISource.DOAJ

    def _parse_item(self, item: Dict[str, Any]) -> Optional[ExternalPaperRecord]:
        bib = item.get("bibjson") or {}
        title = (bib.get("title") or "").strip()
        if not title:
            return None

        authors = [
            str(a.get("name") or "").strip()
            for a in (bib.get("author") or [])
            if isinstance(a, dict) and str(a.get("name") or "").strip()
        ]

        year: Optional[int] = None
        raw_year = bib.get("year")
        if raw_year is not None:
            try:
                year = int(str(raw_year)[:4])
            except ValueError:
                year = None

        doi: Optional[str] = None
        for ident in bib.get("identifier") or []:
            if isinstance(ident, dict) and str(ident.get("type", "")).lower() == "doi":
                doi = normalize_doi(str(ident.get("id") or "")) or None
                if doi:
                    break

        venue = None
        journal = bib.get("journal")
        if isinstance(journal, dict):
            venue = (journal.get("title") or "").strip() or None

        url = None
        for link in bib.get("link") or []:
            if isinstance(link, dict) and link.get("url"):
                url = str(link["url"]).strip()
                if str(link.get("type", "")).lower() == "fulltext":
                    break

        abstract = (bib.get("abstract") or "").strip() or None

        return ExternalPaperRecord(
            source=APISource.DOAJ,
            title=title,
            authors=authors,
            year=year,
            doi=doi,
            venue=venue,
            abstract=abstract,
            url=url,
            external_id=str(item.get("id") or "") or None,
            attribution="DOAJ Open Access Metadata",
            raw_response=item,
        )

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        norm_doi = normalize_doi(doi)
        if not norm_doi:
            return None
        query_expr = f'doi:"{norm_doi}"'
        url = f"{_DOAJ_BASE_URL}/{quote(query_expr, safe='')}"
        data = self._request_json(url, params={"pageSize": 3}, source_label="DOAJ")
        results = (data or {}).get("results") or []
        for item in results:
            rec = self._parse_item(item)
            if rec is not None:
                return rec
        return None

    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        if not title or len(title.strip()) < 5:
            return None
        # Strip Lucene query syntax characters (?, :, /, (, ), [, ], etc.) to prevent DOAJ HTTP 400
        clean_title = re.sub(r'[+\-&|!(){}\[\]^"~*?:\\/]+', " ", title)
        clean_title = re.sub(r"\s+", " ", clean_title).strip()
        if len(clean_title) < 5:
            return None
        query_expr = f'bibjson.title:"{clean_title}"'
        url = f"{_DOAJ_BASE_URL}/{quote(query_expr, safe='')}"
        data = self._request_json(url, params={"pageSize": 5}, source_label="DOAJ")
        results = (data or {}).get("results") or []

        # Fallback broader keyword search if exact phrase title lookup yielded 0 hits
        if not results:
            url_broad = f"{_DOAJ_BASE_URL}/{quote(clean_title, safe='')}"
            data = self._request_json(url_broad, params={"pageSize": 5}, source_label="DOAJ")
            results = (data or {}).get("results") or []

        records = [rec for item in results if (rec := self._parse_item(item)) is not None]
        if not records:
            return None

        best_rec, _ = pick_best_record_candidate(title, records, lambda r: r.title)
        return best_rec
