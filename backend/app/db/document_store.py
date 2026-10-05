"""
DocumentStore — lưu trữ bền vững Documents và Reports bằng SQLite.

Thay thế in-memory ``_report_store`` và ``_document_list`` trong deps.py,
đảm bảo dữ liệu tồn tại qua các lần restart backend / container.

Pattern: Singleton thread-safe, giống CacheManager.
"""

import json
import sqlite3
import threading
import urllib.parse
import uuid
from pathlib import Path
from typing import List, Optional

from backend.app.core.config import Settings, get_settings
from backend.app.core.logging import get_logger
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    DocumentListItem,
    DocumentStatsResponse,
    UserInDB,
    UserResponse,
)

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
    user_id         TEXT DEFAULT NULL,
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

_DDL_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id              TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE COLLATE NOCASE,
    hashed_password TEXT NOT NULL,
    avatar          TEXT,
    role            TEXT NOT NULL DEFAULT 'lecturer',
    department      TEXT NOT NULL DEFAULT 'Faculty of Information Technology',
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_IDX_DOC_CREATED = """
CREATE INDEX IF NOT EXISTS idx_doc_created ON documents(created_at DESC);
"""

_DDL_IDX_REPORT_DOC = """
CREATE INDEX IF NOT EXISTS idx_report_doc ON reports(document_id);
"""

_DDL_IDX_USERS_EMAIL = """
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
"""

_ALL_DDL = [
    _DDL_DOCUMENTS,
    _DDL_REPORTS,
    _DDL_USERS,
    _DDL_IDX_DOC_CREATED,
    _DDL_IDX_REPORT_DOC,
    _DDL_IDX_USERS_EMAIL,
]


# ─── DocumentStore ────────────────────────────────────────────────────────────


class DocumentStore:
    """
    Singleton SQLite store cho Documents, Reports và Users.

    Sử dụng:
        store = DocumentStore()
        store.save_document(doc_item)
        store.save_report(report_resp)
        user = store.get_user_by_email("phong.vo@university.edu")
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
        """Tạo file DB và các bảng nếu chưa tồn tại, kèm migration và seed mặc định."""
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self._db_path))
        try:
            conn.execute("PRAGMA journal_mode=WAL;")  # better concurrent reads
            conn.execute("PRAGMA foreign_keys=ON;")
            for ddl in _ALL_DDL:
                conn.execute(ddl)

            # Migration: Thêm cột user_id vào documents nếu chưa có
            try:
                conn.execute("ALTER TABLE documents ADD COLUMN user_id TEXT DEFAULT NULL;")
            except sqlite3.OperationalError:
                pass

            # Gán user_id mặc định cho các tài liệu cũ chưa có user_id
            conn.execute("UPDATE documents SET user_id = 'user-001' WHERE user_id IS NULL;")
            conn.commit()

            # Seed tài khoản mặc định (demo / testing / admin)
            from backend.app.core.security import hash_password

            default_users = [
                (
                    "user-001",
                    "Vo Hoang Phong",
                    "phong.vo@university.edu",
                    hash_password("password123"),
                    "https://ui-avatars.com/api/?name=Vo+Hoang+Phong&background=2563eb&color=fff&size=128",
                    "lecturer",
                    "Faculty of Information Technology",
                ),
                (
                    "user-002",
                    "Võ Thanh Phong",
                    "thanhphongvo21112005@gmail.com",
                    hash_password("password123"),
                    "https://ui-avatars.com/api/?name=Vo+Thanh+Phong&background=2563eb&color=fff&size=128",
                    "lecturer",
                    "Faculty of Information Technology",
                ),
            ]
            for u in default_users:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO users (id, name, email, hashed_password, avatar, role, department)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    u,
                )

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

    def save_document(
        self, item: DocumentListItem, user_id: Optional[str] = None
    ) -> None:
        """
        Lưu hoặc cập nhật DocumentListItem, hỗ trợ user_id cho multi-user.

        Dùng INSERT OR REPLACE để idempotent (re-analyze cùng doc_id thì update).
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO documents
                        (id, filename, file_size, upload_date, status,
                         total_citations, verified, suspicious, hallucinated, integrity_score, user_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                        user_id,
                    ),
                )
                conn.commit()
                logger.debug("DocumentStore: saved document id=%s user_id=%s", item.id, user_id)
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

    def list_documents(
        self, limit: int = 200, user_id: Optional[str] = None
    ) -> List[DocumentListItem]:
        """
        Trả về danh sách tài liệu, mới nhất trước.
        Nếu user_id được chỉ định, lọc tài liệu thuộc về user đó hoặc tài liệu chung.

        Args:
            limit: Số lượng tối đa. Mặc định 200.
            user_id: ID người dùng cần lọc.
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                if user_id:
                    rows = conn.execute(
                        "SELECT * FROM documents WHERE user_id = ? OR user_id IS NULL ORDER BY created_at DESC LIMIT ?",
                        (user_id, limit),
                    ).fetchall()
                else:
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

    # ─── Users ────────────────────────────────────────────────────────────

    def create_user(
        self,
        name: str,
        email: str,
        hashed_password: str,
        role: str = "lecturer",
        department: str = "Faculty of Information Technology",
        avatar: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> UserInDB:
        """Tạo người dùng mới trong SQLite. Báo lỗi ValueError nếu email trùng."""
        uid = user_id or f"user-{uuid.uuid4().hex[:12]}"
        clean_email = email.strip().lower()
        if not avatar:
            avatar = f"https://ui-avatars.com/api/?name={urllib.parse.quote(name)}&background=2563eb&color=fff&size=128"

        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO users (id, name, email, hashed_password, avatar, role, department)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (uid, name.strip(), clean_email, hashed_password, avatar, role, department),
                )
                conn.commit()
                logger.info("DocumentStore: created user id=%s email=%s", uid, clean_email)
                return UserInDB(
                    id=uid,
                    name=name.strip(),
                    email=clean_email,
                    hashed_password=hashed_password,
                    avatar=avatar,
                    role=role,
                    department=department,
                )
            except sqlite3.IntegrityError as e:
                raise ValueError(f"Email already registered: {email}") from e
            finally:
                conn.close()

    def get_user_by_id(self, user_id: str) -> Optional[UserInDB]:
        """Tìm người dùng theo ID."""
        with self._conn_lock:
            conn = self._connect()
            try:
                row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
                if row is None:
                    return None
                return self._row_to_user(row)
            finally:
                conn.close()

    def get_user_by_email(self, email: str) -> Optional[UserInDB]:
        """Tìm người dùng theo email (case-insensitive)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM users WHERE email = ? COLLATE NOCASE",
                    (email.strip(),),
                ).fetchone()
                if row is None:
                    return None
                return self._row_to_user(row)
            finally:
                conn.close()

    def list_users(self) -> List[UserInDB]:
        """Liệt kê danh sách người dùng."""
        with self._conn_lock:
            conn = self._connect()
            try:
                rows = conn.execute("SELECT * FROM users ORDER BY created_at ASC").fetchall()
                return [self._row_to_user(r) for r in rows]
            finally:
                conn.close()

    @staticmethod
    def _row_to_user(row: sqlite3.Row) -> UserInDB:
        keys = row.keys()
        return UserInDB(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            hashed_password=row["hashed_password"],
            avatar=row["avatar"] if "avatar" in keys else None,
            role=row["role"] if "role" in keys else "lecturer",
            department=row["department"] if "department" in keys else "Faculty of Information Technology",
            created_at=str(row["created_at"]) if "created_at" in keys else None,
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

    def list_history(
        self, limit: int = 200, user_id: Optional[str] = None
    ) -> List[DocumentListItem]:
        """Alias cho list_documents — dùng cho History endpoint."""
        return self.list_documents(limit=limit, user_id=user_id)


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

    def aggregate_stats(self, user_id: Optional[str] = None) -> DocumentStatsResponse:
        """
        Tính toán tổng hợp thống kê citations và documents từ SQLite.

        Dùng cho Overview StatCards trên Dashboard (DEF-01 FIX).
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                if user_id:
                    query = """
                    SELECT 
                        COUNT(id) AS total_documents,
                        COALESCE(SUM(total_citations), 0) AS total_citations,
                        COALESCE(SUM(verified), 0) AS verified,
                        COALESCE(SUM(suspicious), 0) AS suspicious,
                        COALESCE(SUM(hallucinated), 0) AS hallucinated,
                        COALESCE(AVG(integrity_score), 0.0) AS avg_integrity_score
                    FROM documents
                    WHERE user_id = ? OR user_id IS NULL
                    """
                    row = conn.execute(query, (user_id,)).fetchone()
                else:
                    query = """
                    SELECT 
                        COUNT(id) AS total_documents,
                        COALESCE(SUM(total_citations), 0) AS total_citations,
                        COALESCE(SUM(verified), 0) AS verified,
                        COALESCE(SUM(suspicious), 0) AS suspicious,
                        COALESCE(SUM(hallucinated), 0) AS hallucinated,
                        COALESCE(AVG(integrity_score), 0.0) AS avg_integrity_score
                    FROM documents
                    """
                    row = conn.execute(query).fetchone()

                if row is None:
                    return DocumentStatsResponse()

                return DocumentStatsResponse(
                    total_documents=int(row["total_documents"]),
                    total_citations=int(row["total_citations"]),
                    verified=int(row["verified"]),
                    suspicious=int(row["suspicious"]),
                    hallucinated=int(row["hallucinated"]),
                    avg_integrity_score=round(float(row["avg_integrity_score"]), 1),
                )
            finally:
                conn.close()

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (chỉ dùng trong testing)."""
        with cls._lock:
            cls._instance = None
