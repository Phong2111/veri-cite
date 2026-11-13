"""Local AcademicAPIClient backed by SQLite FTS5 Vietnamese OAI-PMH index."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import APISource
from backend.app.core.logging import get_logger
from backend.app.db.vn_index_store import VNIndexStore
from backend.app.modules.validator.base import (
    AcademicAPIClient,
    ExternalPaperRecord,
)
from backend.app.modules.validator.fuzzy_matcher import FuzzyMatcher

logger = get_logger(__name__)


class VNLocalClient(AcademicAPIClient):
    """Fast local SQLite FTS5 lookup client for VJOL & Vietnamese university repos."""

    def __init__(
        self,
        settings: Optional[Settings] = None,
        store: Optional[VNIndexStore] = None,
        fuzzy_matcher: Optional[FuzzyMatcher] = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._store = store
        self._fuzzy = fuzzy_matcher or FuzzyMatcher(self._settings)
        self._db_path: Path = self._settings.vn_index_db_path

    def reconfigure(self) -> None:
        """Refresh DB path after runtime settings update."""
        self._db_path = self._settings.vn_index_db_path
        if self._store is not None and Path(self._store.db_path) != self._db_path:
            self._store = None

    def _get_store(self) -> Optional[VNIndexStore]:
        if self._store is not None:
            return self._store
        if not self._db_path.exists():
            return None
        self._store = VNIndexStore(self._db_path)
        return self._store

    @property
    def source_name(self) -> APISource:
        return APISource.VJOL_LOCAL

    def _row_to_record(
        self,
        row: Dict[str, Any],
        *,
        display_title: Optional[str] = None,
    ) -> ExternalPaperRecord:
        return ExternalPaperRecord(
            source=APISource.VJOL_LOCAL,
            title=display_title or row["title"],
            authors=list(row.get("authors") or []),
            year=row.get("year"),
            doi=row.get("doi") or None,
            venue=row.get("journal") or None,
            abstract=row.get("abstract") or None,
            url=row.get("url") or None,
            external_id=row.get("oai_identifier"),
            attribution=f"OAI-PMH:{row.get('source_repo', 'vjol')}",
            raw_response={
                "source_repo": row.get("source_repo"),
                "primary_title": row.get("title"),
                "alt_title": row.get("alt_title") or "",
            },
        )

    def search_by_doi(self, doi: str) -> Optional[ExternalPaperRecord]:
        if not doi or not doi.strip():
            return None
        store = self._get_store()
        if store is None:
            return None
        row = store.lookup_by_doi(doi)
        if not row:
            return None
        return self._row_to_record(row)

    def search_by_title_author(
        self, title: str, authors: Optional[List[str]] = None
    ) -> Optional[ExternalPaperRecord]:
        if not title or len(title.strip()) < 5:
            return None
        store = self._get_store()
        if store is None:
            return None

        candidates = store.search_fts(title=title, authors=authors, limit=8)
        if not candidates:
            return None

        best_row: Optional[Dict[str, Any]] = None
        best_title_variant: Optional[str] = None
        best_score = -1.0

        for row in candidates:
            variants = [row["title"]]
            if row.get("alt_title"):
                variants.extend([v.strip() for v in str(row["alt_title"]).split("|") if v.strip()])

            best_variant = row["title"]
            row_title_score = -1.0
            for var in variants:
                t_score = self._fuzzy.compare_titles(title, var).score
                if t_score > row_title_score:
                    row_title_score = t_score
                    best_variant = var

            # Give slight priority boost when author matches as well
            combined_score = row_title_score
            if authors and row.get("authors"):
                auth_score = self._fuzzy.compare_authors(authors, row["authors"]).score
                combined_score = (0.75 * row_title_score) + (0.25 * auth_score)

            if combined_score > best_score:
                best_score = combined_score
                best_row = row
                best_title_variant = best_variant

        if best_row is None:
            return None

        # Only return plausible candidates so negative lookups fall through cleanly to external APIs
        title_check = self._fuzzy.compare_titles(title, best_title_variant or best_row["title"])
        if title_check.score < 0.55:
            return None

        return self._row_to_record(best_row, display_title=best_title_variant)
