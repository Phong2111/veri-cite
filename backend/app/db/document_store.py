"""
DocumentStore — lưu trữ bền vững Documents và Reports bằng SQLite.

Thay thế in-memory ``_report_store`` và ``_document_list`` trong deps.py,
đảm bảo dữ liệu tồn tại qua các lần restart backend / container.

Pattern: Singleton thread-safe, giống CacheManager.
"""

import json
import sqlite3
import threading
from pathlib import Path
from typing import List, Optional

from backend.app.core.config import Settings, get_settings
from backend.app.core.logging import get_logger
from backend.app.schemas.api_response import AnalysisReportResponse, DocumentListItem

logger = get_logger(__name__)

# ─── DDL ─────────────────────────────────────────────────────────────────────

_DDL_DOCUMENTS = """
CREATE TABLE IF NOT EXISTS documents (
    id              TEXT PRIMARY KEY,
    filename        TEXT NOT NULL,
    file_size       TEXT NOT NULL,
    upload_date     TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'COMPLETED',
    total_citations INTEGER NOT NULL DEFAULT 0,
    verified        INTEGER NOT NULL DEFAULT 0,
    suspicious      INTEGER NOT NULL DEFAULT 0,
    hallucinated    INTEGER NOT NULL DEFAULT 0,
    integrity_score INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_REPORTS = """
CREATE TABLE IF NOT EXISTS reports (
    id          TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    report_json TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
);
"""

_DDL_IDX_DOC_CREATED = """
CREATE INDEX IF NOT EXISTS idx_doc_created ON documents(created_at DESC);
"""

_DDL_IDX_REPORT_DOC = """
CREATE INDEX IF NOT EXISTS idx_report_doc ON reports(document_id);
"""

_ALL_DDL = [_DDL_DOCUMENTS, _DDL_REPORTS, _DDL_IDX_DOC_CREATED, _DDL_IDX_REPORT_DOC]


# ─── DocumentStore ────────────────────────────────────────────────────────────


class DocumentStore:
    """
    Singleton SQLite store cho Documents và Reports.

    Sử dụng:
        store = DocumentStore()
        store.save_document(doc_item)
        store.save_report(report_resp)
        docs = store.list_documents()
        report = store.get_report("rep-abc123")
    """

    _instance: Optional["DocumentStore"] = None
    _lock = threading.Lock()

    def __new__(cls, settings: Optional[Settings] = None) -> "DocumentStore":
        with cls._lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._initialized = False
                cls._instance = instance
            return cls._instance

    def __init__(self, settings: Optional[Settings] = None) -> None:
        if self._initialized:
            return

        self._settings = settings or get_settings()
        self._db_path = self._settings.docs_db_path
        self._conn_lock = threading.Lock()

        self._init_db()
        self._initialized = True
        logger.info("DocumentStore initialized | db=%s", self._db_path)

    # ─── Internal ─────────────────────────────────────────────────────────

    def _init_db(self) -> None:
        """Tạo file DB và các bảng nếu chưa tồn tại."""
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self._db_path))
        try:
            conn.execute("PRAGMA journal_mode=WAL;")  # better concurrent reads
            conn.execute("PRAGMA foreign_keys=ON;")
            for ddl in _ALL_DDL:
                conn.execute(ddl)
            conn.commit()
        finally:
            conn.close()

    def _connect(self) -> sqlite3.Connection:
        """Tạo connection mới với row_factory."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    # ─── Documents ────────────────────────────────────────────────────────

    def save_document(self, item: DocumentListItem) -> None:
        """
        Lưu hoặc cập nhật DocumentListItem.

        Dùng INSERT OR REPLACE để idempotent (re-analyze cùng doc_id thì update).
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO documents
                        (id, filename, file_size, upload_date, status,
                         total_citations, verified, suspicious, hallucinated, integrity_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.id,
                        item.filename,
                        item.fileSize,
                        item.uploadDate,
                        item.status,
                        item.totalCitations,
                        item.verified,
                        item.suspicious,
                        item.hallucinated,
                        item.integrityScore,
                    ),
                )
                conn.commit()
                logger.debug("DocumentStore: saved document id=%s", item.id)
            finally:
                conn.close()

    def get_document(self, doc_id: str) -> Optional[DocumentListItem]:
        """Lấy một DocumentListItem theo ID. Trả về None nếu không có."""
        with self._conn_lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM documents WHERE id = ?", (doc_id,)
                ).fetchone()
                if row is None:
                    return None
                return self._row_to_doc_item(row)
            finally:
                conn.close()

    def list_documents(self, limit: int = 200) -> List[DocumentListItem]:
        """
        Trả về danh sách tài liệu, mới nhất trước.

        Args:
            limit: Số lượng tối đa. Mặc định 200.
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT * FROM documents ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
                return [self._row_to_doc_item(r) for r in rows]
            finally:
                conn.close()

    @staticmethod
    def _row_to_doc_item(row: sqlite3.Row) -> DocumentListItem:
        return DocumentListItem(
            id=row["id"],
            filename=row["filename"],
            fileSize=row["file_size"],
            uploadDate=row["upload_date"],
            status=row["status"],
            totalCitations=row["total_citations"],
            verified=row["verified"],
            suspicious=row["suspicious"],
            hallucinated=row["hallucinated"],
            integrityScore=row["integrity_score"],
        )

    # ─── Reports ──────────────────────────────────────────────────────────

    def save_report(self, report: AnalysisReportResponse) -> None:
        """
        Lưu hoặc cập nhật AnalysisReportResponse dưới dạng JSON blob.

        Toàn bộ object được serialize; không có schema migration cần thiết
        vì chỉ dùng trong thesis scope.
        """
        report_json = report.model_dump_json()
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO reports (id, document_id, report_json)
                    VALUES (?, ?, ?)
                    """,
                    (report.id, report.documentId, report_json),
                )
                conn.commit()
                logger.debug("DocumentStore: saved report id=%s", report.id)
            finally:
                conn.close()

    def get_report(self, report_id: str) -> Optional[AnalysisReportResponse]:
        """
        Lấy AnalysisReportResponse theo report ID hoặc document ID.

        Tìm theo id trước, nếu không thấy thì thử document_id.
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                # Match by primary report id
                row = conn.execute(
                    "SELECT report_json FROM reports WHERE id = ?", (report_id,)
                ).fetchone()

                # Fallback: match by document_id (frontend may use either)
                if row is None:
                    row = conn.execute(
                        "SELECT report_json FROM reports WHERE document_id = ?",
                        (report_id,),
                    ).fetchone()

                if row is None:
                    return None

                return AnalysisReportResponse.model_validate_json(row["report_json"])
            finally:
                conn.close()

    def list_history(self, limit: int = 200) -> List[DocumentListItem]:
        """Alias cho list_documents — dùng cho History endpoint."""
        return self.list_documents(limit=limit)

    # ─── Maintenance ──────────────────────────────────────────────────────

    def count(self) -> dict:
        """Thống kê nhanh số lượng documents và reports đang lưu."""
        with self._conn_lock:
            conn = self._connect()
            try:
                n_docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
                n_reports = conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
                return {"documents": n_docs, "reports": n_reports}
            finally:
                conn.close()

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (chỉ dùng trong testing)."""
        with cls._lock:
            cls._instance = None
