"""SQLite + FTS5 local store for harvested Vietnamese scholarly metadata (OAI-PMH).

Stores normalized bibliographic records from VJOL and Vietnamese university
OJS/DSpace repositories inside ``backend/data/vn_index.db`` (persisted via Docker
volume ``vericite_data``) with sub-20ms FTS5 and DOI lookups.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
import threading
from typing import Any, Dict, List, Optional, Sequence, Tuple

from pydantic import BaseModel, Field

from backend.app.core.logging import get_logger
from backend.app.core.text_utils import fold_diacritics, normalize_doi

logger = get_logger(__name__)

_FTS_STOPWORDS = frozenset({
    "va", "cua", "trong", "cho", "ve", "voi", "cac", "nhung", "mot", "tai", "tu",
    "tren", "duoi", "sau", "truoc", "nhu", "the", "and", "for", "with", "from", "in", "on", "of",
})


class VNIndexRecord(BaseModel):
    """Bibliographic record stored inside the local Vietnamese scholarly index."""

    oai_identifier: str = Field(..., min_length=1)
    source_repo: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    alt_title: str = Field(default="")
    authors: List[str] = Field(default_factory=list)
    year: Optional[int] = Field(default=None)
    doi: str = Field(default="")
    journal: str = Field(default="")
    abstract: str = Field(default="")
    url: str = Field(default="")
    language: str = Field(default="")
    datestamp: str = Field(default="")
    set_spec: str = Field(default="")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _extract_fts_tokens(text: str, max_tokens: int = 12) -> List[str]:
    """Fold diacritics and return safe quoted-ready alphanumeric tokens for FTS5."""
    folded = fold_diacritics(text or "").lower()
    raw_tokens = re.findall(r"[a-z0-9]{2,}", folded)
    filtered = [t for t in raw_tokens if t not in _FTS_STOPWORDS]
    tokens = filtered if filtered else raw_tokens
    if not tokens:
        tokens = re.findall(r"[a-z0-9]+", folded)
    # Deduplicate preserving order, preferring longer/discriminative terms up to max_tokens
    seen = set()
    unique: List[str] = []
    for tok in tokens:
        if tok not in seen:
            seen.add(tok)
            unique.append(tok)
    return unique[:max_tokens]


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert an indexed sqlite3.Row into a Python dict with parsed authors."""
    try:
        authors = json.loads(row["authors_json"] or "[]")
        if not isinstance(authors, list):
            authors = []
    except Exception:
        authors = []
    return {
        "id": row["id"],
        "oai_identifier": row["oai_identifier"],
        "source_repo": row["source_repo"],
        "title": row["title"],
        "alt_title": row["alt_title"] or "",
        "authors": authors,
        "year": row["year"],
        "doi": row["doi"] or "",
        "journal": row["journal"] or "",
        "abstract": row["abstract"] or "",
        "url": row["url"] or "",
        "language": row["language"] or "",
        "datestamp": row["datestamp"] or "",
        "set_spec": row["set_spec"] or "",
        "indexed_at": row["indexed_at"],
    }


class VNIndexStore:
    """Thread-safe SQLite FTS5 store for Vietnamese OAI-PMH metadata."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        return conn

    def _init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS vn_papers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    oai_identifier TEXT UNIQUE NOT NULL,
                    source_repo TEXT NOT NULL,
                    title TEXT NOT NULL,
                    alt_title TEXT NOT NULL DEFAULT '',
                    title_folded TEXT NOT NULL,
                    authors_json TEXT NOT NULL DEFAULT '[]',
                    authors_folded TEXT NOT NULL DEFAULT '',
                    year INTEGER,
                    doi TEXT NOT NULL DEFAULT '',
                    journal TEXT NOT NULL DEFAULT '',
                    abstract TEXT NOT NULL DEFAULT '',
                    abstract_folded TEXT NOT NULL DEFAULT '',
                    url TEXT NOT NULL DEFAULT '',
                    language TEXT NOT NULL DEFAULT '',
                    datestamp TEXT NOT NULL DEFAULT '',
                    set_spec TEXT NOT NULL DEFAULT '',
                    indexed_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_vn_papers_doi
                    ON vn_papers(doi) WHERE doi != '';

                CREATE INDEX IF NOT EXISTS idx_vn_papers_source
                    ON vn_papers(source_repo);

                CREATE VIRTUAL TABLE IF NOT EXISTS vn_papers_fts USING fts5(
                    title_folded,
                    authors_folded,
                    abstract_folded,
                    journal,
                    content='vn_papers',
                    content_rowid='id',
                    tokenize='unicode61'
                );

                CREATE TRIGGER IF NOT EXISTS vn_papers_ai AFTER INSERT ON vn_papers BEGIN
                    INSERT INTO vn_papers_fts(rowid, title_folded, authors_folded, abstract_folded, journal)
                    VALUES (new.id, new.title_folded, new.authors_folded, new.abstract_folded, new.journal);
                END;

                CREATE TRIGGER IF NOT EXISTS vn_papers_ad AFTER DELETE ON vn_papers BEGIN
                    INSERT INTO vn_papers_fts(vn_papers_fts, rowid, title_folded, authors_folded, abstract_folded, journal)
                    VALUES ('delete', old.id, old.title_folded, old.authors_folded, old.abstract_folded, old.journal);
                END;

                CREATE TRIGGER IF NOT EXISTS vn_papers_au AFTER UPDATE ON vn_papers BEGIN
                    INSERT INTO vn_papers_fts(vn_papers_fts, rowid, title_folded, authors_folded, abstract_folded, journal)
                    VALUES ('delete', old.id, old.title_folded, old.authors_folded, old.abstract_folded, old.journal);
                    INSERT INTO vn_papers_fts(rowid, title_folded, authors_folded, abstract_folded, journal)
                    VALUES (new.id, new.title_folded, new.authors_folded, new.abstract_folded, new.journal);
                END;

                CREATE TABLE IF NOT EXISTS harvest_state (
                    source_repo TEXT PRIMARY KEY,
                    oai_base_url TEXT NOT NULL,
                    last_datestamp TEXT NOT NULL DEFAULT '',
                    resumption_token TEXT NOT NULL DEFAULT '',
                    records_count INTEGER NOT NULL DEFAULT 0,
                    last_status TEXT NOT NULL DEFAULT 'idle',
                    last_error TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                );
                """
            )
            conn.commit()

    def upsert_records(self, records: Sequence[VNIndexRecord]) -> int:
        """Insert or update metadata records atomically; return affected row count."""
        if not records:
            return 0
        now_iso = _utc_now_iso()
        params: List[Tuple[Any, ...]] = []
        for rec in records:
            combined_title = f"{rec.title} {rec.alt_title}".strip()
            authors_clean = [a.strip() for a in rec.authors if a and a.strip()]
            authors_joined = "; ".join(authors_clean)
            params.append((
                rec.oai_identifier.strip(),
                rec.source_repo.strip(),
                rec.title.strip(),
                rec.alt_title.strip(),
                fold_diacritics(combined_title).lower(),
                json.dumps(authors_clean, ensure_ascii=False),
                fold_diacritics(authors_joined).lower(),
                rec.year,
                normalize_doi(rec.doi),
                rec.journal.strip(),
                rec.abstract.strip(),
                fold_diacritics(rec.abstract).lower(),
                rec.url.strip(),
                rec.language.strip(),
                rec.datestamp.strip(),
                rec.set_spec.strip(),
                now_iso,
            ))

        sql = """
            INSERT INTO vn_papers (
                oai_identifier, source_repo, title, alt_title, title_folded,
                authors_json, authors_folded, year, doi, journal,
                abstract, abstract_folded, url, language, datestamp, set_spec, indexed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(oai_identifier) DO UPDATE SET
                source_repo = excluded.source_repo,
                title = excluded.title,
                alt_title = excluded.alt_title,
                title_folded = excluded.title_folded,
                authors_json = excluded.authors_json,
                authors_folded = excluded.authors_folded,
                year = excluded.year,
                doi = excluded.doi,
                journal = excluded.journal,
                abstract = excluded.abstract,
                abstract_folded = excluded.abstract_folded,
                url = excluded.url,
                language = excluded.language,
                datestamp = excluded.datestamp,
                set_spec = excluded.set_spec,
                indexed_at = excluded.indexed_at
        """
        with self._lock, self._connect() as conn:
            conn.executemany(sql, params)
            conn.commit()
        return len(params)

    def delete_records(self, oai_identifiers: Sequence[str]) -> int:
        """Delete records corresponding to OAI-PMH deleted tombstones."""
        clean_ids = [i.strip() for i in oai_identifiers if i and i.strip()]
        if not clean_ids:
            return 0
        placeholders = ",".join("?" for _ in clean_ids)
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                f"DELETE FROM vn_papers WHERE oai_identifier IN ({placeholders})",
                clean_ids,
            )
            conn.commit()
            return cur.rowcount or 0

    def lookup_by_doi(self, doi: str) -> Optional[Dict[str, Any]]:
        """Exact normalized DOI lookup using B-Tree index (< 5ms)."""
        norm_doi = normalize_doi(doi)
        if not norm_doi:
            return None
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM vn_papers WHERE doi = ? LIMIT 1",
                (norm_doi,),
            ).fetchone()
            return _row_to_dict(row) if row else None

    def search_fts(
        self,
        title: str,
        authors: Optional[List[str]] = None,
        limit: int = 8,
    ) -> List[Dict[str, Any]]:
        """BM25 full-text search over diacritic-folded Vietnamese/English titles and authors."""
        title_tokens = _extract_fts_tokens(title, max_tokens=12)
        if not title_tokens:
            return []

        title_or = " OR ".join(f'"{t}"' for t in title_tokens)
        author_tokens: List[str] = []
        if authors:
            author_tokens = _extract_fts_tokens(" ".join(authors), max_tokens=6)

        if author_tokens:
            author_or = " OR ".join(f'"{t}"' for t in author_tokens)
            match_expr = f"title_folded : ({title_or}) OR (title_folded : ({title_or}) AND authors_folded : ({author_or}))"
        else:
            match_expr = f"title_folded : ({title_or})"

        fetch_limit = max(limit * 2, 16)
        sql = """
            SELECT p.*, bm25(vn_papers_fts, 10.0, 4.0, 1.0, 1.0) AS rank_score
            FROM vn_papers_fts
            JOIN vn_papers p ON p.id = vn_papers_fts.rowid
            WHERE vn_papers_fts MATCH ?
            ORDER BY rank_score ASC
            LIMIT ?
        """
        try:
            with self._connect() as conn:
                rows = conn.execute(sql, (match_expr, fetch_limit)).fetchall()
            return [_row_to_dict(r) for r in rows[:limit]]
        except sqlite3.OperationalError as exc:
            logger.warning("FTS5 query failed for %r: %s", match_expr, exc)
            return []

    def get_harvest_state(self, source_repo: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM harvest_state WHERE source_repo = ?",
                (source_repo.strip(),),
            ).fetchone()
            return dict(row) if row else None

    def update_harvest_state(
        self,
        source_repo: str,
        oai_base_url: str,
        last_datestamp: str = "",
        resumption_token: str = "",
        records_count: Optional[int] = None,
        last_status: str = "ok",
        last_error: str = "",
    ) -> None:
        now_iso = _utc_now_iso()
        actual_count = records_count if records_count is not None else self.count_records(source_repo)
        sql = """
            INSERT INTO harvest_state (
                source_repo, oai_base_url, last_datestamp, resumption_token,
                records_count, last_status, last_error, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(source_repo) DO UPDATE SET
                oai_base_url = excluded.oai_base_url,
                last_datestamp = excluded.last_datestamp,
                resumption_token = excluded.resumption_token,
                records_count = excluded.records_count,
                last_status = excluded.last_status,
                last_error = excluded.last_error,
                updated_at = excluded.updated_at
        """
        with self._lock, self._connect() as conn:
            conn.execute(
                sql,
                (
                    source_repo.strip(),
                    oai_base_url.strip(),
                    last_datestamp.strip(),
                    resumption_token.strip(),
                    actual_count,
                    last_status.strip(),
                    last_error.strip(),
                    now_iso,
                ),
            )
            conn.commit()

    def reset_harvest_state(self, source_repo: Optional[str] = None) -> None:
        with self._lock, self._connect() as conn:
            if source_repo:
                conn.execute(
                    "UPDATE harvest_state SET resumption_token = '', last_datestamp = '', updated_at = ? WHERE source_repo = ?",
                    (_utc_now_iso(), source_repo.strip()),
                )
            else:
                conn.execute(
                    "UPDATE harvest_state SET resumption_token = '', last_datestamp = '', updated_at = ?",
                    (_utc_now_iso(),),
                )
            conn.commit()

    def count_records(self, source_repo: Optional[str] = None) -> int:
        with self._connect() as conn:
            if source_repo:
                row = conn.execute(
                    "SELECT COUNT(*) AS cnt FROM vn_papers WHERE source_repo = ?",
                    (source_repo.strip(),),
                ).fetchone()
            else:
                row = conn.execute("SELECT COUNT(*) AS cnt FROM vn_papers").fetchone()
            return int(row["cnt"]) if row else 0

    def get_repo_stats(self) -> Dict[str, int]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT source_repo, COUNT(*) AS cnt FROM vn_papers GROUP BY source_repo"
            ).fetchall()
            return {row["source_repo"]: int(row["cnt"]) for row in rows}
