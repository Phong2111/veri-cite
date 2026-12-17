"""
DocumentStore — lưu trữ bền vững Documents và Reports bằng SQLite.

Thay thế in-memory ``_report_store`` và ``_document_list`` trong deps.py,
đảm bảo dữ liệu tồn tại qua các lần restart backend / container.

Pattern: Singleton thread-safe, giống CacheManager.
"""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sqlite3
import threading
from typing import Any, Dict, List, Optional, Tuple
import urllib.parse
import uuid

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
    status          TEXT NOT NULL DEFAULT 'active',
    last_login      TEXT DEFAULT NULL,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_SYSTEM_SETTINGS = """
CREATE TABLE IF NOT EXISTS system_settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_USER_SETTINGS = """
CREATE TABLE IF NOT EXISTS user_settings (
    user_id              TEXT PRIMARY KEY,
    citation_style       TEXT DEFAULT NULL,
    similarity_threshold REAL DEFAULT NULL,
    notify_on_complete   INTEGER DEFAULT NULL,
    email_notification   INTEGER DEFAULT NULL,
    language             TEXT DEFAULT 'vi',
    updated_at           TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_AUDIT_LOGS = """
CREATE TABLE IF NOT EXISTS audit_logs (
    id          TEXT PRIMARY KEY,
    user_id     TEXT DEFAULT NULL,
    user_name   TEXT DEFAULT NULL,
    action      TEXT NOT NULL,
    target_type TEXT DEFAULT NULL,
    target_id   TEXT DEFAULT NULL,
    target_label TEXT DEFAULT NULL,
    detail      TEXT DEFAULT NULL,
    ip          TEXT DEFAULT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_CITATION_OVERRIDES = """
CREATE TABLE IF NOT EXISTS citation_overrides (
    id                TEXT PRIMARY KEY,
    citation_id       TEXT NOT NULL UNIQUE,
    document_id       TEXT NOT NULL,
    document_filename TEXT NOT NULL,
    original_status   TEXT NOT NULL,
    new_status        TEXT NOT NULL,
    reason            TEXT NOT NULL,
    reviewer_id       TEXT NOT NULL,
    reviewer_name     TEXT NOT NULL,
    created_at        TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_JOBS = """
CREATE TABLE IF NOT EXISTS jobs (
    job_id       TEXT PRIMARY KEY,
    filename     TEXT NOT NULL,
    status       TEXT NOT NULL,
    step         TEXT NOT NULL DEFAULT 'extract',
    progress     INTEGER NOT NULL DEFAULT 0,
    message      TEXT NOT NULL DEFAULT '',
    error        TEXT,
    user_id      TEXT,
    document_id  TEXT,
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL,
    completed_at TEXT
);
"""

_DDL_NOTIFICATIONS = """
CREATE TABLE IF NOT EXISTS notifications (
    id          TEXT PRIMARY KEY,
    user_id     TEXT NOT NULL,
    type        TEXT NOT NULL,
    title       TEXT NOT NULL,
    message     TEXT NOT NULL,
    document_id TEXT,
    is_read     INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

_DDL_REFRESH_TOKENS = """
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id          TEXT PRIMARY KEY,
    user_id     TEXT NOT NULL,
    token_hash  TEXT NOT NULL UNIQUE,
    expires_at  TEXT NOT NULL,
    revoked_at  TEXT DEFAULT NULL,
    user_agent  TEXT DEFAULT NULL,
    ip          TEXT DEFAULT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""

_DDL_IDX_REFRESH_USER = """
CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user ON refresh_tokens(user_id);
"""

_DDL_IDX_REFRESH_HASH = """
CREATE INDEX IF NOT EXISTS idx_refresh_tokens_hash ON refresh_tokens(token_hash);
"""

_DDL_IDX_JOBS_CREATED = """
CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created_at DESC);
"""

_DDL_IDX_NOTIF_USER = """
CREATE INDEX IF NOT EXISTS idx_notif_user ON notifications(user_id, is_read, created_at DESC);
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

_DDL_IDX_AUDIT_CREATED = """
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_logs(created_at DESC);
"""

_DDL_IDX_AUDIT_USER = """
CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_logs(user_id);
"""

_DDL_IDX_OVERRIDE_CITATION = """
CREATE INDEX IF NOT EXISTS idx_override_citation ON citation_overrides(citation_id);
"""

_DDL_IDX_OVERRIDE_DOC = """
CREATE INDEX IF NOT EXISTS idx_override_doc ON citation_overrides(document_id);
"""

_DDL_IDX_DOC_USER = """
CREATE INDEX IF NOT EXISTS idx_doc_user ON documents(user_id);
"""

_DDL_IDX_DOC_STATUS = """
CREATE INDEX IF NOT EXISTS idx_doc_status ON documents(status);
"""

_DDL_IDX_USERS_ROLE = """
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
"""

_DDL_IDX_USERS_STATUS = """
CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);
"""

_DDL_IDX_AUDIT_ACTION = """
CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_logs(action);
"""

_TABLE_DDL = [
    _DDL_DOCUMENTS,
    _DDL_REPORTS,
    _DDL_USERS,
    _DDL_SYSTEM_SETTINGS,
    _DDL_USER_SETTINGS,
    _DDL_AUDIT_LOGS,
    _DDL_CITATION_OVERRIDES,
    _DDL_JOBS,
    _DDL_NOTIFICATIONS,
    _DDL_REFRESH_TOKENS,
]

_INDEX_DDL = [
    _DDL_IDX_DOC_CREATED,
    _DDL_IDX_REPORT_DOC,
    _DDL_IDX_USERS_EMAIL,
    _DDL_IDX_AUDIT_CREATED,
    _DDL_IDX_AUDIT_USER,
    _DDL_IDX_OVERRIDE_CITATION,
    _DDL_IDX_OVERRIDE_DOC,
    _DDL_IDX_DOC_USER,
    _DDL_IDX_DOC_STATUS,
    _DDL_IDX_USERS_ROLE,
    _DDL_IDX_USERS_STATUS,
    _DDL_IDX_AUDIT_ACTION,
    _DDL_IDX_JOBS_CREATED,
    _DDL_IDX_NOTIF_USER,
    _DDL_IDX_REFRESH_USER,
    _DDL_IDX_REFRESH_HASH,
]

_ALL_DDL = _TABLE_DDL + _INDEX_DDL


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
        self._conn_lock = threading.RLock()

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
            for ddl in _TABLE_DDL:
                conn.execute(ddl)

            # Migration: Thêm cột user_id vào documents nếu chưa có
            try:
                conn.execute("ALTER TABLE documents ADD COLUMN user_id TEXT DEFAULT NULL;")
            except sqlite3.OperationalError:
                pass

            # Migration: Thêm cột status và last_login vào users nếu chưa có
            try:
                conn.execute("ALTER TABLE users ADD COLUMN status TEXT NOT NULL DEFAULT 'active';")
            except sqlite3.OperationalError:
                pass
            try:
                conn.execute("ALTER TABLE users ADD COLUMN last_login TEXT DEFAULT NULL;")
            except sqlite3.OperationalError:
                pass
            try:
                conn.execute("ALTER TABLE user_settings ADD COLUMN language TEXT DEFAULT 'vi';")
            except sqlite3.OperationalError:
                pass

            for ddl in _INDEX_DDL:
                conn.execute(ddl)

            # Gán user_id mặc định cho các tài liệu cũ chưa có user_id
            conn.execute("UPDATE documents SET user_id = 'user-001' WHERE user_id IS NULL;")
            conn.commit()

            # Migration: chuyển tài khoản lecturer test từ email cá nhân cũ sang email ảo ví dụ
            conn.execute(
                """
                UPDATE users
                SET email = 'lecturer@university.edu',
                    name = 'Lecturer Test',
                    avatar = 'https://ui-avatars.com/api/?name=Lecturer+Test&background=2563eb&color=fff&size=128'
                WHERE id = 'user-002' AND email LIKE '%@gmail.com';
                """
            )

            # Seed tài khoản mặc định (demo / testing / admin)
            from backend.app.core.security import hash_password

            default_users = [
                (
                    "admin-001",
                    "System Administrator",
                    "admin@vericite.edu",
                    hash_password("admin123"),
                    "https://ui-avatars.com/api/?name=Admin&background=dc2626&color=fff&size=128",
                    "admin",
                    "System Administration",
                    "active",
                    None,
                ),
                (
                    "user-001",
                    "Vo Hoang Phong",
                    "phong.vo@university.edu",
                    hash_password("password123"),
                    "https://ui-avatars.com/api/?name=Vo+Hoang+Phong&background=2563eb&color=fff&size=128",
                    "admin",
                    "Faculty of Information Technology",
                    "active",
                    None,
                ),
                (
                    "user-002",
                    "Lecturer Test",
                    "lecturer@university.edu",
                    hash_password("password123"),
                    "https://ui-avatars.com/api/?name=Lecturer+Test&background=2563eb&color=fff&size=128",
                    "lecturer",
                    "Faculty of Information Technology",
                    "active",
                    None,
                ),
                (
                    "user-003",
                    "Nguyen Van A",
                    "student.a@university.edu",
                    hash_password("password123"),
                    "https://ui-avatars.com/api/?name=Nguyen+Van+A&background=10b981&color=fff&size=128",
                    "student",
                    "Faculty of Computer Science",
                    "active",
                    None,
                ),
            ]
            for u in default_users:
                conn.execute(
                    """
                    INSERT INTO users (id, name, email, hashed_password, avatar, role, department, status, last_login)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(email) DO UPDATE SET
                        role = CASE WHEN users.email = 'phong.vo@university.edu' THEN 'admin' ELSE users.role END,
                        status = COALESCE(users.status, 'active')
                    """,
                    u,
                )

            # Seed default system settings if empty
            settings_count = conn.execute("SELECT COUNT(*) FROM system_settings").fetchone()[0]
            if settings_count == 0:
                for k, v in self._default_system_settings().items():
                    conn.execute("INSERT OR REPLACE INTO system_settings (key, value) VALUES (?, ?)", (k, json.dumps(v)))

            # Migration: seed cũ (0.75 / APA / admin@vericite.edu) không khớp pipeline thật.
            # Chỉ chuyển khi giá trị còn y nguyên seed cũ (admin chưa chỉnh).
            row = conn.execute("SELECT value FROM system_settings WHERE key = 'analysisDefaults'").fetchone()
            if row:
                try:
                    cur = json.loads(row[0])
                    if cur.get("similarityThreshold") == 0.75 and cur.get("citationStyle") == "APA":
                        cur["similarityThreshold"] = 0.45
                        cur["citationStyle"] = "UNKNOWN"
                        conn.execute(
                            "UPDATE system_settings SET value = ? WHERE key = 'analysisDefaults'",
                            (json.dumps(cur),),
                        )
                except (ValueError, AttributeError):
                    pass
            row = conn.execute("SELECT value FROM system_settings WHERE key = 'integrations'").fetchone()
            if row:
                try:
                    cur = json.loads(row[0])
                    if cur.get("openAlexMailto") == "admin@vericite.edu":
                        cur["openAlexMailto"] = ""
                        conn.execute(
                            "UPDATE system_settings SET value = ? WHERE key = 'integrations'",
                            (json.dumps(cur),),
                        )
                except (ValueError, AttributeError):
                    pass

            # Seed initial audit log if empty
            logs_count = conn.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0]
            if logs_count == 0:
                conn.execute(
                    """
                    INSERT INTO audit_logs (id, user_id, user_name, action, target_type, target_label, detail, ip)
                    VALUES ('log-init', 'admin-001', 'System Administrator', 'LOGIN_SUCCESS', 'SYSTEM', 'Admin Portal', 'System initialized successfully', '127.0.0.1')
                    """
                )

            conn.commit()
        finally:
            conn.close()

    def _connect(self) -> sqlite3.Connection:
        """Tạo connection mới với row_factory."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.execute("PRAGMA synchronous=NORMAL;")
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
        status: str = "active",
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
                    INSERT INTO users (id, name, email, hashed_password, avatar, role, department, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (uid, name.strip(), clean_email, hashed_password, avatar, role, department, status),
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
                    status=status,
                    last_login=None,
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
            status=row["status"] if "status" in keys and row["status"] else "active",
            last_login=row["last_login"] if "last_login" in keys else None,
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

    def get_report(self, report_id: str, apply_overrides: bool = True) -> Optional[AnalysisReportResponse]:
        """
        Lấy AnalysisReportResponse theo report ID hoặc document ID.

        Tìm theo id trước, nếu không thấy thì thử document_id.
        Khi ``apply_overrides=True`` (mặc định), chồng động các phán quyết ghi đè của admin
        từ bảng ``citation_overrides`` lên bản copy trả về mà vẫn giữ nguyên JSON AI gốc trong DB.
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

                report = AnalysisReportResponse.model_validate_json(row["report_json"])

                if apply_overrides and report.citations:
                    override_rows = conn.execute(
                        "SELECT * FROM citation_overrides WHERE document_id IN (?, ?)",
                        (report.id, report.documentId),
                    ).fetchall()
                    if override_rows:
                        ov_map = {
                            r["citation_id"]: {
                                "id": r["id"],
                                "citationId": r["citation_id"],
                                "originalStatus": r["original_status"],
                                "newStatus": r["new_status"],
                                "reason": r["reason"],
                                "reviewerId": r["reviewer_id"],
                                "reviewerName": r["reviewer_name"],
                                "createdAt": str(r["created_at"]),
                            }
                            for r in override_rows
                        }
                        changed = False
                        for cit in report.citations:
                            ov = ov_map.get(cit.id)
                            if ov is not None:
                                cit.status = ov["newStatus"]
                                cit.adminOverride = ov
                                changed = True
                        if changed:
                            report.verified = sum(1 for c in report.citations if c.status == "VERIFIED")
                            report.suspicious = sum(1 for c in report.citations if c.status == "SUSPICIOUS")
                            report.hallucinated = sum(1 for c in report.citations if c.status == "HALLUCINATED")
                            report.metadataMismatch = sum(
                                1 for c in report.citations if c.status == "METADATA_MISMATCH"
                            )
                            report.unverifiable = sum(
                                1 for c in report.citations if c.status == "UNVERIFIABLE"
                            )
                            report.unverified = sum(
                                1 for c in report.citations if c.status == "UNVERIFIED"
                            )

                return report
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

    def aggregate_stats(self, user_id: Optional[str] = None, strict: bool = False) -> DocumentStatsResponse:
        """
        Tính toán tổng hợp thống kê citations và documents từ SQLite.

        Dùng cho Overview StatCards trên Dashboard (DEF-01 FIX).
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                if user_id:
                    query = f"""
                    SELECT 
                        COUNT(id) AS total_documents,
                        COALESCE(SUM(total_citations), 0) AS total_citations,
                        COALESCE(SUM(verified), 0) AS verified,
                        COALESCE(SUM(suspicious), 0) AS suspicious,
                        COALESCE(SUM(hallucinated), 0) AS hallucinated,
                        COALESCE(AVG(integrity_score), 0.0) AS avg_integrity_score
                    FROM documents
                    WHERE user_id = ?{" OR user_id IS NULL" if not strict else ""}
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

    # ─── Admin Users Management ──────────────────────────────────────────

    def update_last_login(self, user_id: str) -> None:
        """Cập nhật thời gian đăng nhập gần nhất."""
        with self._conn_lock:
            conn = self._connect()
            try:
                now = datetime.now(timezone.utc).isoformat()
                conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_id))
                conn.commit()
            finally:
                conn.close()

    def update_user(self, user_id: str, updates: dict) -> Optional[UserInDB]:
        """Cập nhật thông tin người dùng (tên, email, khoa, role, status)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                existing_row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
                if not existing_row:
                    return None

                fields = []
                vals = []
                for k in ["name", "email", "department", "role", "status"]:
                    if k in updates and updates[k] is not None:
                        val = updates[k].strip() if isinstance(updates[k], str) else updates[k]
                        if k == "email":
                            val = val.lower()
                            dup = conn.execute(
                                "SELECT id FROM users WHERE LOWER(email) = ? AND id != ?",
                                (val, user_id),
                            ).fetchone()
                            if dup:
                                raise ValueError(f"Email already registered: {val}")
                        fields.append(f"{k} = ?")
                        vals.append(val)

                # Refresh generated ui-avatars URL when name changes
                if "name" in updates and updates["name"]:
                    cur_avatar = existing_row["avatar"] or ""
                    if not cur_avatar or "ui-avatars.com/api/" in cur_avatar:
                        new_name_q = urllib.parse.quote_plus(updates["name"].strip())
                        bg = "dc2626" if (updates.get("role") or existing_row["role"]) == "admin" else "2563eb"
                        fields.append("avatar = ?")
                        vals.append(f"https://ui-avatars.com/api/?name={new_name_q}&background={bg}&color=fff&size=128")

                if not fields:
                    return self._row_to_user(existing_row)
                vals.append(user_id)
                conn.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = ?", vals)
                conn.commit()
                row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
                return self._row_to_user(row) if row else None
            finally:
                conn.close()

    def update_password(self, user_id: str, new_hashed_password: str) -> bool:
        """Cập nhật mật khẩu băm cho người dùng (Reset password)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                cur = conn.execute("UPDATE users SET hashed_password = ? WHERE id = ?", (new_hashed_password, user_id))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def delete_user(self, user_id: str, transfer_to_user_id: Optional[str] = None) -> bool:
        """
        Xóa tài khoản người dùng.
        Nếu transfer_to_user_id có giá trị, chuyển quyền sở hữu tài liệu;
        nếu không, xóa cascade toàn bộ tài liệu và báo cáo liên quan.
        """
        with self._conn_lock:
            conn = self._connect()
            try:
                if transfer_to_user_id:
                    conn.execute("UPDATE documents SET user_id = ? WHERE user_id = ?", (transfer_to_user_id, user_id))
                else:
                    rows = conn.execute("SELECT id FROM documents WHERE user_id = ?", (user_id,)).fetchall()
                    for r in rows:
                        conn.execute("DELETE FROM reports WHERE document_id = ? OR id = ?", (r["id"], r["id"]))
                    conn.execute("DELETE FROM documents WHERE user_id = ?", (user_id,))
                conn.execute("DELETE FROM refresh_tokens WHERE user_id = ?", (user_id,))
                conn.execute("DELETE FROM notifications WHERE user_id = ?", (user_id,))
                conn.execute("DELETE FROM user_settings WHERE user_id = ?", (user_id,))
                cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def list_admin_users(
        self,
        search: Optional[str] = None,
        role: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
        limit: Optional[int] = None,
    ) -> Tuple[List[dict], int]:
        """Danh sách người dùng cho Admin panel hỗ trợ tìm kiếm, lọc và phân trang."""
        if limit is not None:
            page_size = limit
        with self._conn_lock:
            conn = self._connect()
            try:
                where_clauses = []
                params: List[Any] = []
                if search:
                    q = f"%{search.strip().lower()}%"
                    where_clauses.append("(LOWER(name) LIKE ? OR LOWER(email) LIKE ?)")
                    params.extend([q, q])
                if role and role != "all":
                    where_clauses.append("role = ?")
                    params.append(role)
                if status and status != "all":
                    where_clauses.append("status = ?")
                    params.append(status)

                where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
                count_query = f"SELECT COUNT(*) FROM users {where_sql}"
                total = conn.execute(count_query, params).fetchone()[0]

                offset = (page - 1) * page_size
                query = f"""
                SELECT 
                    u.*,
                    (SELECT COUNT(*) FROM documents d WHERE d.user_id = u.id) AS document_count
                FROM users u
                {where_sql}
                ORDER BY u.created_at ASC
                LIMIT ? OFFSET ?
                """
                rows = conn.execute(query, params + [page_size, offset]).fetchall()
                items = []
                for r in rows:
                    items.append({
                        "id": r["id"],
                        "name": r["name"],
                        "email": r["email"],
                        "avatar": r["avatar"],
                        "role": r["role"],
                        "department": r["department"],
                        "status": r["status"] if "status" in r.keys() and r["status"] else "active",
                        "lastLogin": r["last_login"] if "last_login" in r.keys() else None,
                        "createdAt": str(r["created_at"]),
                        "documentCount": int(r["document_count"]),
                    })
                return items, total
            finally:
                conn.close()

    # ─── Admin Document Management ────────────────────────────────────────

    def list_admin_documents(
        self,
        search: Optional[str] = None,
        status: Optional[str] = None,
        owner_id: Optional[str] = None,
        integrity_min: Optional[int] = None,
        integrity_max: Optional[int] = None,
        page: int = 1,
        page_size: int = 10,
        limit: Optional[int] = None,
    ) -> Tuple[List[dict], int]:
        """Danh sách tài liệu toàn hệ thống kèm thông tin chủ sở hữu."""
        if limit is not None:
            page_size = limit
        with self._conn_lock:
            conn = self._connect()
            try:
                where_clauses = []
                params: List[Any] = []
                if search:
                    where_clauses.append("LOWER(d.filename) LIKE ?")
                    params.append(f"%{search.strip().lower()}%")
                if status and status != "all":
                    where_clauses.append("d.status = ?")
                    params.append(status)
                if owner_id == "__orphan__":
                    where_clauses.append("d.user_id IS NULL")
                elif owner_id:
                    where_clauses.append("d.user_id = ?")
                    params.append(owner_id)
                if integrity_min is not None:
                    where_clauses.append("d.integrity_score >= ?")
                    params.append(integrity_min)
                if integrity_max is not None:
                    where_clauses.append("d.integrity_score <= ?")
                    params.append(integrity_max)

                where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
                count_query = f"SELECT COUNT(*) FROM documents d {where_sql}"
                total = conn.execute(count_query, params).fetchone()[0]

                offset = (page - 1) * page_size
                query = f"""
                SELECT 
                    d.*,
                    u.name AS owner_name,
                    u.email AS owner_email,
                    u.avatar AS owner_avatar
                FROM documents d
                LEFT JOIN users u ON d.user_id = u.id
                {where_sql}
                ORDER BY d.created_at DESC
                LIMIT ? OFFSET ?
                """
                rows = conn.execute(query, params + [page_size, offset]).fetchall()
                items = []
                for r in rows:
                    owner_obj = None
                    if r["user_id"]:
                        owner_obj = {
                            "id": r["user_id"],
                            "name": r["owner_name"] or "Unknown",
                            "email": r["owner_email"] or "",
                            "avatar": r["owner_avatar"],
                        }
                    items.append({
                        "id": r["id"],
                        "filename": r["filename"],
                        "fileSize": r["file_size"],
                        "uploadDate": r["upload_date"],
                        "createdAt": str(r["created_at"]),
                        "status": r["status"],
                        "totalCitations": r["total_citations"],
                        "verified": r["verified"],
                        "suspicious": r["suspicious"],
                        "hallucinated": r["hallucinated"],
                        "integrityScore": r["integrity_score"],
                        "owner": owner_obj,
                    })
                return items, total
            finally:
                conn.close()

    def delete_document(self, doc_id: str) -> bool:
        """Xóa tài liệu và cascade báo cáo liên quan."""
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute("DELETE FROM reports WHERE document_id = ? OR id = ?", (doc_id, doc_id))
                cur = conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def reassign_document_owner(self, doc_id: str, new_user_id: str) -> Optional[dict]:
        """Gán lại chủ sở hữu cho tài liệu (hỗ trợ tài liệu mồ côi)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                user = conn.execute("SELECT * FROM users WHERE id = ?", (new_user_id,)).fetchone()
                if not user:
                    return None
                if not conn.execute("SELECT 1 FROM documents WHERE id = ?", (doc_id,)).fetchone():
                    return None
                conn.execute("UPDATE documents SET user_id = ? WHERE id = ?", (new_user_id, doc_id))
                conn.commit()
                row = conn.execute(
                    """
                    SELECT d.*, u.name AS owner_name, u.email AS owner_email, u.avatar AS owner_avatar
                    FROM documents d
                    LEFT JOIN users u ON d.user_id = u.id
                    WHERE d.id = ?
                    """,
                    (doc_id,),
                ).fetchone()
                if not row:
                    return None
                return {
                    "id": row["id"],
                    "filename": row["filename"],
                    "fileSize": row["file_size"],
                    "uploadDate": row["upload_date"],
                    "createdAt": str(row["created_at"]),
                    "status": row["status"],
                    "totalCitations": row["total_citations"],
                    "verified": row["verified"],
                    "suspicious": row["suspicious"],
                    "hallucinated": row["hallucinated"],
                    "integrityScore": row["integrity_score"],
                    "owner": {
                        "id": user["id"],
                        "name": user["name"],
                        "email": user["email"],
                        "avatar": user["avatar"],
                    },
                }
            finally:
                conn.close()

    # ─── Citation Overrides & Flagged ─────────────────────────────────────

    def save_citation_override(self, override: dict) -> dict:
        """Lưu hoặc cập nhật rule ghi đè trạng thái trích dẫn vào bảng citation_overrides."""
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO citation_overrides
                    (id, citation_id, document_id, document_filename, original_status, new_status, reason, reviewer_id, reviewer_name, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        override["id"],
                        override["citationId"],
                        override["documentId"],
                        override["documentFilename"],
                        override["originalStatus"],
                        override["newStatus"],
                        override["reason"],
                        override["reviewerId"],
                        override["reviewerName"],
                        override["createdAt"],
                    ),
                )
                conn.commit()
                return override
            finally:
                conn.close()

    def get_citation_overrides_map(self) -> Dict[str, dict]:
        """Lấy toàn bộ overrides dạng dict với key là citation_id."""
        with self._conn_lock:
            conn = self._connect()
            try:
                rows = conn.execute("SELECT * FROM citation_overrides").fetchall()
                result = {}
                for r in rows:
                    result[r["citation_id"]] = {
                        "id": r["id"],
                        "citationId": r["citation_id"],
                        "documentId": r["document_id"],
                        "documentFilename": r["document_filename"],
                        "originalStatus": r["original_status"],
                        "newStatus": r["new_status"],
                        "reason": r["reason"],
                        "reviewerId": r["reviewer_id"],
                        "reviewerName": r["reviewer_name"],
                        "createdAt": str(r["created_at"]),
                    }
                return result
            finally:
                conn.close()

    def get_flagged_citations(
        self,
        status: Optional[str] = None,
        override: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 1000,
        max_reports: int = 300,
    ) -> List[dict]:
        """
        Tập hợp trích dẫn bị đánh dấu nghi ngờ / ảo giác trên toàn hệ thống.

        Tối ưu: chỉ quét các report của tài liệu thực sự có trích dẫn bị gắn cờ (hoặc đã có override),
        thay vì parse JSON của mọi report.

        Args:
            status: ``SUSPICIOUS`` | ``HALLUCINATED`` | ``all`` (trạng thái gốc do AI gán).
            override: ``overridden`` | ``pending`` | ``all``.
            search: Tìm theo nội dung trích dẫn hoặc tên file.
        """
        overrides_map = self.get_citation_overrides_map()
        needle = search.strip().lower() if search else None
        with self._conn_lock:
            conn = self._connect()
            try:
                reports = conn.execute(
                    """
                    SELECT r.report_json, d.id AS doc_id, d.filename, u.id AS user_id, u.name AS user_name
                    FROM reports r
                    JOIN documents d ON r.document_id = d.id
                    LEFT JOIN users u ON d.user_id = u.id
                    WHERE d.suspicious > 0
                       OR d.hallucinated > 0
                       OR d.id IN (SELECT document_id FROM citation_overrides)
                    ORDER BY r.created_at DESC
                    LIMIT ?
                    """,
                    (max_reports,),
                ).fetchall()
            finally:
                conn.close()

        flagged_list: List[dict] = []
        for rep in reports:
            try:
                data = json.loads(rep["report_json"])
            except Exception:
                continue
            for c in data.get("citations", []):
                c_status = c.get("status", "")
                c_id = str(c.get("id", ""))
                is_flagged = c_status in ("SUSPICIOUS", "HALLUCINATED")
                override_obj = overrides_map.get(c_id)
                if not is_flagged and override_obj is None:
                    continue
                if status and status != "all" and c_status != status:
                    continue
                if override == "overridden" and override_obj is None:
                    continue
                if override == "pending" and override_obj is not None:
                    continue
                text = c.get("rawText") or c.get("title") or c.get("displayAuthor", "Unknown citation")
                if needle and needle not in str(text).lower() and needle not in rep["filename"].lower():
                    continue
                flagged_list.append({
                    "id": c_id,
                    "citationText": text,
                    "status": c_status,
                    "confidence": float(c.get("confidence", 0.85)),
                    "documentId": rep["doc_id"],
                    "documentFilename": rep["filename"],
                    "owner": {
                        "id": rep["user_id"] or "unknown",
                        "name": rep["user_name"] or "Unknown",
                    },
                    "flagged": is_flagged,
                    "override": override_obj,
                    "createdAt": c.get("createdAt") or data.get("uploadDate") or datetime.now(timezone.utc).isoformat(),
                })
                if len(flagged_list) >= limit:
                    return flagged_list
        return flagged_list

    # ─── Audit Logs ───────────────────────────────────────────────────────

    def log_audit(
        self,
        action: str,
        user_id: Optional[str] = None,
        user_name: Optional[str] = None,
        target_type: Optional[str] = None,
        target_id: Optional[str] = None,
        target_label: Optional[str] = None,
        detail: Optional[str] = None,
        ip: Optional[str] = None,
    ) -> dict:
        """Ghi nhận sự kiện hệ thống vào bảng audit_logs."""
        log_id = f"log-{uuid.uuid4().hex[:10]}"
        now = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO audit_logs (id, user_id, user_name, action, target_type, target_id, target_label, detail, ip, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (log_id, user_id, user_name, action, target_type, target_id, target_label, detail, ip, now),
                )
                conn.commit()
                return {
                    "id": log_id,
                    "userId": user_id,
                    "userName": user_name,
                    "action": action,
                    "targetType": target_type,
                    "targetId": target_id,
                    "targetLabel": target_label,
                    "detail": detail,
                    "ip": ip,
                    "createdAt": now,
                }
            finally:
                conn.close()

    def list_audit_logs(
        self,
        search: Optional[str] = None,
        action: Optional[str] = None,
        user_id: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
        limit: Optional[int] = None,
    ) -> Tuple[List[dict], int]:
        """Truy xuất nhật ký hoạt động có lọc, tìm kiếm và phân trang."""
        if limit is not None:
            page_size = limit
        with self._conn_lock:
            conn = self._connect()
            try:
                where_clauses = []
                params: List[Any] = []
                if search:
                    q = f"%{search.strip().lower()}%"
                    where_clauses.append("(LOWER(COALESCE(user_name, '')) LIKE ? OR LOWER(action) LIKE ? OR LOWER(COALESCE(target_label, '')) LIKE ? OR COALESCE(ip, '') LIKE ? OR LOWER(COALESCE(detail, '')) LIKE ?)")
                    params.extend([q, q, q, q, q])
                if action and action != "all":
                    where_clauses.append("action = ?")
                    params.append(action)
                if user_id:
                    where_clauses.append("user_id = ?")
                    params.append(user_id)

                where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
                count_query = f"SELECT COUNT(*) FROM audit_logs {where_sql}"
                total = conn.execute(count_query, params).fetchone()[0]

                offset = (page - 1) * page_size
                query = f"""
                SELECT * FROM audit_logs
                {where_sql}
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
                """
                rows = conn.execute(query, params + [page_size, offset]).fetchall()
                items = []
                for r in rows:
                    items.append({
                        "id": r["id"],
                        "userId": r["user_id"],
                        "userName": r["user_name"],
                        "action": r["action"],
                        "targetType": r["target_type"],
                        "targetId": r["target_id"],
                        "targetLabel": r["target_label"],
                        "detail": r["detail"],
                        "ip": r["ip"],
                        "createdAt": str(r["created_at"]),
                    })
                return items, total
            finally:
                conn.close()

    # ─── System Settings ──────────────────────────────────────────────────

    @staticmethod
    def _default_system_settings() -> dict:
        """Cấu hình hệ thống mặc định (nguồn chân lý dùng chung cho seed & đọc)."""
        return {
            "uploadPolicy": {"maxFileSizeMB": 50, "allowedFormats": [".pdf"]},
            "analysisDefaults": {
                "similarityThreshold": 0.45,
                "citationStyle": "UNKNOWN",
                "multilingualSimilarityThreshold": 0.42,
                "multilingualNliEnabled": False,
            },
            "notifications": {"emailNotificationsEnabled": True, "notifyOnComplete": True},
            "security": {"allowPublicRegistration": True, "jwtExpireMinutes": 1440},
            "integrations": {
                "openAlexMailto": "",
                "semanticScholarApiKey": "",
                "vnLocalEnabled": True,
                "doajEnabled": True,
                "coreApiKey": "",
            },
        }

    def get_system_settings(self) -> dict:
        """Lấy cấu hình hệ thống từ SQLite (ghép với defaults)."""
        defaults = self._default_system_settings()
        with self._conn_lock:
            conn = self._connect()
            try:
                rows = conn.execute("SELECT key, value FROM system_settings").fetchall()
                for r in rows:
                    k, v = r["key"], r["value"]
                    try:
                        parsed = json.loads(v)
                        if isinstance(parsed, dict) and k in defaults:
                            defaults[k].update(parsed)
                        else:
                            defaults[k] = parsed
                    except Exception:
                        pass
                return defaults
            finally:
                conn.close()

    def update_system_settings(self, payload: dict) -> dict:
        """Cập nhật cấu hình hệ thống bền vững vào SQLite."""
        current = self.get_system_settings()
        with self._conn_lock:
            conn = self._connect()
            try:
                for k, v in payload.items():
                    if k in current and isinstance(v, dict):
                        current[k].update(v)
                        conn.execute(
                            "INSERT OR REPLACE INTO system_settings (key, value, updated_at) VALUES (?, ?, datetime('now'))",
                            (k, json.dumps(current[k])),
                        )
                conn.commit()
                return current
            finally:
                conn.close()

    # ─── Per-User Settings ────────────────────────────────────────────────

    def get_user_settings(self, user_id: str) -> dict:
        """
        Trả về cấu hình phân tích & thông báo hiệu lực của từng người dùng (bền vững trong SQLite),
        tự động kế thừa giá trị mặc định từ System Settings của Admin khi user chưa tùy chỉnh.
        """
        sys_cfg = self.get_system_settings()
        sys_analysis = sys_cfg.get("analysisDefaults", {})
        sys_notif = sys_cfg.get("notifications", {})
        sys_upload = sys_cfg.get("uploadPolicy", {})

        default_style = str(sys_analysis.get("citationStyle") or "UNKNOWN").upper()
        if default_style not in ("APA", "IEEE", "UNKNOWN"):
            default_style = "UNKNOWN"
        default_threshold = float(sys_analysis.get("similarityThreshold", 0.45))
        default_multi_threshold = float(sys_analysis.get("multilingualSimilarityThreshold", 0.42))
        admin_notify = bool(sys_notif.get("notifyOnComplete", True))
        admin_email = bool(sys_notif.get("emailNotificationsEnabled", True))
        max_file_mb = int(sys_upload.get("maxFileSizeMB", 50))

        row = None
        if user_id:
            with self._conn_lock:
                conn = self._connect()
                try:
                    row = conn.execute(
                        "SELECT * FROM user_settings WHERE user_id = ?",
                        (user_id,),
                    ).fetchone()
                finally:
                    conn.close()

        custom_style = row["citation_style"] if (row and row["citation_style"] is not None) else None
        custom_thr = row["similarity_threshold"] if (row and row["similarity_threshold"] is not None) else None
        custom_notify = (
            bool(row["notify_on_complete"])
            if (row and row["notify_on_complete"] is not None)
            else True
        )
        custom_email = (
            bool(row["email_notification"])
            if (row and row["email_notification"] is not None)
            else True
        )
        raw_lang = row["language"] if (row and "language" in row.keys() and row["language"]) else "vi"
        lang = raw_lang if raw_lang in ("vi", "en") else "vi"

        return {
            "citationStyle": custom_style if custom_style in ("APA", "IEEE", "UNKNOWN") else default_style,
            "similarityThreshold": float(custom_thr) if custom_thr is not None else default_threshold,
            "notifyOnComplete": custom_notify,
            "emailNotification": custom_email,
            "language": lang,
            "isCustomCitationStyle": custom_style is not None,
            "isCustomSimilarityThreshold": custom_thr is not None,
            "systemDefaults": {
                "citationStyle": default_style,
                "similarityThreshold": default_threshold,
                "multilingualSimilarityThreshold": default_multi_threshold,
            },
            "maxFileSizeMB": max_file_mb,
            "adminNotifyOnComplete": admin_notify,
            "adminEmailNotificationsEnabled": admin_email,
        }

    def update_user_settings(
        self,
        user_id: str,
        updates: dict,
        reset_to_defaults: bool = False,
    ) -> dict:
        """Lưu cấu hình cá nhân của user vào SQLite (hoặc đặt lại về mặc định hệ thống)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                if reset_to_defaults:
                    conn.execute(
                        """
                        INSERT INTO user_settings (user_id, citation_style, similarity_threshold, updated_at)
                        VALUES (?, NULL, NULL, datetime('now'))
                        ON CONFLICT(user_id) DO UPDATE SET
                            citation_style = NULL,
                            similarity_threshold = NULL,
                            updated_at = datetime('now')
                        """,
                        (user_id,),
                    )
                    conn.commit()
                    return self.get_user_settings(user_id)

                existing = conn.execute(
                    "SELECT * FROM user_settings WHERE user_id = ?", (user_id,)
                ).fetchone()

                citation_style = existing["citation_style"] if existing else None
                similarity_threshold = existing["similarity_threshold"] if existing else None
                notify_on_complete = existing["notify_on_complete"] if existing else None
                email_notification = existing["email_notification"] if existing else None
                language = (
                    existing["language"]
                    if (existing and "language" in existing.keys() and existing["language"] in ("vi", "en"))
                    else "vi"
                )

                if "citationStyle" in updates:
                    val = updates["citationStyle"]
                    if val is None:
                        citation_style = None
                    else:
                        norm = str(val).upper()
                        citation_style = "UNKNOWN" if norm == "AUTO" else norm
                if "similarityThreshold" in updates:
                    val = updates["similarityThreshold"]
                    similarity_threshold = None if val is None else float(val)
                if "notifyOnComplete" in updates and updates["notifyOnComplete"] is not None:
                    notify_on_complete = 1 if updates["notifyOnComplete"] else 0
                if "emailNotification" in updates and updates["emailNotification"] is not None:
                    email_notification = 1 if updates["emailNotification"] else 0
                if "language" in updates and updates["language"] is not None:
                    lang_norm = str(updates["language"]).strip().lower()
                    if lang_norm in ("vi", "en"):
                        language = lang_norm

                conn.execute(
                    """
                    INSERT INTO user_settings
                        (user_id, citation_style, similarity_threshold, notify_on_complete, email_notification, language, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
                    ON CONFLICT(user_id) DO UPDATE SET
                        citation_style = excluded.citation_style,
                        similarity_threshold = excluded.similarity_threshold,
                        notify_on_complete = excluded.notify_on_complete,
                        email_notification = excluded.email_notification,
                        language = excluded.language,
                        updated_at = datetime('now')
                    """,
                    (
                        user_id,
                        citation_style,
                        similarity_threshold,
                        notify_on_complete,
                        email_notification,
                        language,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        return self.get_user_settings(user_id)

    # ─── Background Jobs (bền vững qua restart) ───────────────────────────

    def upsert_job(self, job: Dict[str, Any]) -> None:
        """Lưu/cập nhật snapshot của một background job (không lưu kết quả phân tích)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO jobs (job_id, filename, status, step, progress, message, error,
                                      user_id, document_id, created_at, updated_at, completed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(job_id) DO UPDATE SET
                        status = excluded.status,
                        step = excluded.step,
                        progress = excluded.progress,
                        message = excluded.message,
                        error = excluded.error,
                        document_id = COALESCE(excluded.document_id, jobs.document_id),
                        updated_at = excluded.updated_at,
                        completed_at = excluded.completed_at
                    """,
                    (
                        job["job_id"],
                        job.get("filename") or "",
                        job.get("status") or "pending",
                        job.get("step") or "extract",
                        int(job.get("progress") or 0),
                        job.get("message") or "",
                        job.get("error"),
                        job.get("user_id"),
                        job.get("document_id"),
                        job.get("created_at"),
                        job.get("updated_at"),
                        job.get("completed_at"),
                    ),
                )
                conn.commit()
            finally:
                conn.close()

    def load_recent_jobs(self, limit: int = 200) -> List[Dict[str, Any]]:
        """Đọc các job gần nhất (mới nhất trước) để khôi phục sau khi restart."""
        with self._conn_lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,)
                ).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

    def fail_interrupted_jobs(self, retention_days: int = 7) -> int:
        """
        Job còn pending/processing khi server khởi động lại thì tiến trình đã mất:
        đánh dấu failed (interrupted) và dọn các job cũ quá hạn lưu.
        """
        now = datetime.now(timezone.utc)
        cutoff = (now - timedelta(days=retention_days)).isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    """
                    UPDATE jobs SET status = 'failed',
                        error = 'Interrupted by server restart',
                        message = 'Analysis interrupted by server restart. Please upload again.',
                        updated_at = ?, completed_at = ?
                    WHERE status IN ('pending', 'processing')
                    """,
                    (now.isoformat(), now.isoformat()),
                )
                interrupted = cur.rowcount or 0
                conn.execute("DELETE FROM jobs WHERE created_at < ?", (cutoff,))
                conn.commit()
                return interrupted
            finally:
                conn.close()

    # ─── In-app Notifications ─────────────────────────────────────────────

    def create_notification(
        self,
        user_id: str,
        type_: str,
        title: str,
        message: str,
        document_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        notif_id = f"ntf-{uuid.uuid4().hex[:10]}"
        now = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO notifications (id, user_id, type, title, message, document_id, is_read, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, 0, ?)
                    """,
                    (notif_id, user_id, type_, title, message, document_id, now),
                )
                conn.commit()
            finally:
                conn.close()
        return {
            "id": notif_id,
            "userId": user_id,
            "type": type_,
            "title": title,
            "message": message,
            "documentId": document_id,
            "isRead": False,
            "createdAt": now,
        }

    def list_notifications(
        self, user_id: str, unread_only: bool = False, limit: int = 30
    ) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM notifications WHERE user_id = ?"
        params: List[Any] = [user_id]
        if unread_only:
            sql += " AND is_read = 0"
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._conn_lock:
            conn = self._connect()
            try:
                rows = conn.execute(sql, params).fetchall()
                return [
                    {
                        "id": r["id"],
                        "userId": r["user_id"],
                        "type": r["type"],
                        "title": r["title"],
                        "message": r["message"],
                        "documentId": r["document_id"],
                        "isRead": bool(r["is_read"]),
                        "createdAt": r["created_at"],
                    }
                    for r in rows
                ]
            finally:
                conn.close()

    def count_unread_notifications(self, user_id: str) -> int:
        with self._conn_lock:
            conn = self._connect()
            try:
                return int(
                    conn.execute(
                        "SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0",
                        (user_id,),
                    ).fetchone()[0]
                )
            finally:
                conn.close()

    def mark_notifications_read(self, user_id: str, ids: Optional[List[str]] = None) -> int:
        """Đánh dấu đã đọc (ids=None → tất cả thông báo của user)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                if ids:
                    marks = ",".join("?" for _ in ids)
                    cur = conn.execute(
                        f"UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0 AND id IN ({marks})",
                        [user_id, *ids],
                    )
                else:
                    cur = conn.execute(
                        "UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0",
                        (user_id,),
                    )
                conn.commit()
                return cur.rowcount or 0
            finally:
                conn.close()

    # ─── Admin Dashboard Stats & Analytics ────────────────────────────────

    def get_admin_system_stats(self) -> dict:
        """Tổng hợp KPI toàn hệ thống cho Admin Dashboard (dữ liệu thật, không mock)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
                doc_stats = conn.execute(
                    """
                    SELECT
                        COUNT(id) AS total_documents,
                        COALESCE(SUM(total_citations), 0) AS total_citations,
                        COALESCE(SUM(verified), 0) AS verified,
                        COALESCE(SUM(suspicious), 0) AS suspicious,
                        COALESCE(SUM(hallucinated), 0) AS hallucinated,
                        COALESCE(AVG(CASE WHEN integrity_score > 0 THEN integrity_score END), 0.0) AS avg_integrity_score
                    FROM documents
                    """
                ).fetchone()

                # Upload 7 ngày gần nhất, điền 0 cho ngày không có tài liệu
                today = datetime.now(timezone.utc).date()
                start = today - timedelta(days=6)
                trend_rows = conn.execute(
                    """
                    SELECT SUBSTR(created_at, 1, 10) AS dt, COUNT(*) AS cnt
                    FROM documents
                    WHERE created_at >= ?
                    GROUP BY dt
                    """,
                    (start.isoformat(),),
                ).fetchall()
                counts = {r["dt"]: int(r["cnt"]) for r in trend_rows}
                upload_trend = []
                for i in range(7):
                    d = (start + timedelta(days=i)).isoformat()
                    upload_trend.append({"date": d, "count": counts.get(d, 0)})

                # Tài liệu cần chú ý: lỗi xử lý hoặc điểm liêm chính thấp (bỏ qua tài liệu chưa chấm điểm)
                issue_rows = conn.execute(
                    """
                    SELECT d.*, u.name AS owner_name, u.email AS owner_email, u.avatar AS owner_avatar
                    FROM documents d
                    LEFT JOIN users u ON d.user_id = u.id
                    WHERE d.status = 'FAILED'
                       OR (d.status = 'COMPLETED' AND d.integrity_score > 0 AND d.integrity_score < 60)
                    ORDER BY d.created_at DESC
                    LIMIT 5
                    """
                ).fetchall()
                recent_issues = []
                for r in issue_rows:
                    recent_issues.append({
                        "id": r["id"],
                        "filename": r["filename"],
                        "fileSize": r["file_size"],
                        "uploadDate": r["upload_date"],
                        "createdAt": str(r["created_at"]),
                        "status": r["status"],
                        "totalCitations": r["total_citations"],
                        "verified": r["verified"],
                        "suspicious": r["suspicious"],
                        "hallucinated": r["hallucinated"],
                        "integrityScore": r["integrity_score"],
                        "owner": {
                            "id": r["user_id"] or "",
                            "name": r["owner_name"] or "Unknown",
                            "email": r["owner_email"] or "",
                            "avatar": r["owner_avatar"],
                        } if r["user_id"] else None,
                    })

                total_cits = int(doc_stats["total_citations"])
                ver = int(doc_stats["verified"])
                susp = int(doc_stats["suspicious"])
                hall = int(doc_stats["hallucinated"])
                unver = max(0, total_cits - (ver + susp + hall))

                return {
                    "totalUsers": int(total_users),
                    "totalDocuments": int(doc_stats["total_documents"]),
                    "totalCitations": total_cits,
                    "avgIntegrityScore": round(float(doc_stats["avg_integrity_score"]), 1),
                    "citationBreakdown": {
                        "verified": ver,
                        "suspicious": susp,
                        "hallucinated": hall,
                        "unverifiable": unver,
                    },
                    "uploadTrend": upload_trend,
                    "recentIssues": recent_issues,
                }
            finally:
                conn.close()

    _ANALYTICS_RANGES = {"30d": 30, "90d": 90, "1y": 365}

    def get_admin_analytics(self, range_key: str = "30d") -> dict:
        """
        Báo cáo phân tích cho Admin Analytics theo khoảng thời gian.

        - 30d / 90d: xu hướng theo ngày (điền 0 cho ngày trống).
        - 1y: gom theo tháng.
        - ``trendDelta``: chênh lệch tỷ lệ ảo giác (điểm %) so với kỳ liền trước cùng độ dài.
        """
        days = self._ANALYTICS_RANGES.get(range_key, 30)
        today = datetime.now(timezone.utc).date()
        start = today - timedelta(days=days - 1)
        prev_start = start - timedelta(days=days)
        start_s = start.isoformat()

        with self._conn_lock:
            conn = self._connect()
            try:
                day_rows = conn.execute(
                    """
                    SELECT SUBSTR(created_at, 1, 10) AS dt,
                           COALESCE(SUM(hallucinated), 0) AS hall_count,
                           COALESCE(SUM(total_citations), 0) AS cit_count
                    FROM documents
                    WHERE created_at >= ?
                    GROUP BY dt
                    """,
                    (prev_start.isoformat(),),
                ).fetchall()
                per_day = {r["dt"]: (int(r["hall_count"]), int(r["cit_count"])) for r in day_rows}

                def _rate(h: int, c: int) -> float:
                    return round((h / c) * 100, 1) if c > 0 else 0.0

                buckets: Dict[str, List[int]] = {}
                for i in range(days):
                    d = (start + timedelta(days=i)).isoformat()
                    key = d if days <= 90 else d[:7]
                    h, c = per_day.get(d, (0, 0))
                    b = buckets.setdefault(key, [0, 0])
                    b[0] += h
                    b[1] += c
                hall_trend = [{"date": k, "rate": _rate(v[0], v[1])} for k, v in buckets.items()]

                cur_h = sum(v[0] for k, v in per_day.items() if k >= start_s)
                cur_c = sum(v[1] for k, v in per_day.items() if k >= start_s)
                prev_h = sum(v[0] for k, v in per_day.items() if k < start_s)
                prev_c = sum(v[1] for k, v in per_day.items() if k < start_s)
                trend_delta = (
                    round(_rate(cur_h, cur_c) - _rate(prev_h, prev_c), 1)
                    if cur_c > 0 and prev_c > 0
                    else None
                )

                dept_rows = conn.execute(
                    """
                    SELECT u.department,
                           COALESCE(SUM(d.hallucinated), 0) AS hallucinated,
                           COALESCE(SUM(d.suspicious), 0) AS suspicious,
                           COALESCE(SUM(d.verified), 0) AS verified
                    FROM documents d
                    JOIN users u ON u.id = d.user_id
                    WHERE d.created_at >= ?
                    GROUP BY u.department
                    ORDER BY (hallucinated + suspicious + verified) DESC
                    """,
                    (start_s,),
                ).fetchall()
                by_dept = [
                    {
                        "department": r["department"],
                        "hallucinated": int(r["hallucinated"]),
                        "suspicious": int(r["suspicious"]),
                        "verified": int(r["verified"]),
                    }
                    for r in dept_rows
                ]

                dist_row = conn.execute(
                    """
                    SELECT
                        COALESCE(SUM(integrity_score <= 20), 0) AS b1,
                        COALESCE(SUM(integrity_score BETWEEN 21 AND 40), 0) AS b2,
                        COALESCE(SUM(integrity_score BETWEEN 41 AND 60), 0) AS b3,
                        COALESCE(SUM(integrity_score BETWEEN 61 AND 80), 0) AS b4,
                        COALESCE(SUM(integrity_score >= 81), 0) AS b5
                    FROM documents
                    WHERE status = 'COMPLETED' AND created_at >= ?
                    """,
                    (start_s,),
                ).fetchone()
                labels = ["0–20", "21–40", "41–60", "61–80", "81–100"]
                integrity_dist = [
                    {"range": lbl, "count": int(dist_row[f"b{i + 1}"])} for i, lbl in enumerate(labels)
                ]

                top_rows = conn.execute(
                    """
                    SELECT u.id, u.name, u.email, u.department,
                           COUNT(d.id) AS doc_count,
                           COALESCE(AVG(CASE WHEN d.integrity_score > 0 THEN d.integrity_score END), 0.0) AS avg_integrity
                    FROM documents d
                    JOIN users u ON u.id = d.user_id
                    WHERE d.created_at >= ?
                    GROUP BY u.id
                    ORDER BY doc_count DESC, avg_integrity DESC
                    LIMIT 5
                    """,
                    (start_s,),
                ).fetchall()
                top_users = [
                    {
                        "rank": i,
                        "name": r["name"],
                        "email": r["email"],
                        "department": r["department"],
                        "documentCount": int(r["doc_count"]),
                        "avgIntegrity": round(float(r["avg_integrity"]), 1),
                    }
                    for i, r in enumerate(top_rows, 1)
                ]

                return {
                    "hallucinationTrend": hall_trend,
                    "trendDelta": trend_delta,
                    "rangeDays": days,
                    "byDepartment": by_dept,
                    "integrityDistribution": integrity_dist,
                    "topUsers": top_users,
                }
            finally:
                conn.close()

    # ─── Refresh Tokens (Persistent Auto-Login Sessions) ──────────────────

    def create_refresh_token(
        self,
        user_id: str,
        token_hash: str,
        expires_at: str,
        ip: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> str:
        """Persist a SHA-256 hashed refresh token for persistent auto-login."""
        token_id = f"rt-{uuid.uuid4().hex[:16]}"
        now = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO refresh_tokens (id, user_id, token_hash, expires_at, revoked_at, user_agent, ip, created_at)
                    VALUES (?, ?, ?, ?, NULL, ?, ?, ?)
                    """,
                    (token_id, user_id, token_hash, expires_at, user_agent, ip, now),
                )
                # Opportunistically clean up expired/revoked tokens for this user
                conn.execute(
                    "DELETE FROM refresh_tokens WHERE user_id = ? AND (expires_at <= ? OR revoked_at IS NOT NULL)",
                    (user_id, now),
                )
                conn.commit()
                return token_id
            finally:
                conn.close()

    def consume_and_rotate_refresh_token(
        self,
        old_token_hash: str,
        new_token_hash: str,
        new_expires_at: str,
        ip: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[Optional[UserInDB], Optional[str]]:
        """
        Atomically validate an opaque refresh token, revoke it, and issue a rotated replacement.

        Returns:
            (user, None) on success
            (None, "invalid" | "expired" | "locked" | "not_found") on failure
        """
        now_dt = datetime.now(timezone.utc)
        now_iso = now_dt.isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM refresh_tokens WHERE token_hash = ?",
                    (old_token_hash,),
                ).fetchone()
                if not row or row["revoked_at"] is not None:
                    return None, "invalid"

                try:
                    exp_dt = datetime.fromisoformat(row["expires_at"])
                    if exp_dt.tzinfo is None:
                        exp_dt = exp_dt.replace(tzinfo=timezone.utc)
                except ValueError:
                    exp_dt = now_dt - timedelta(seconds=1)

                if exp_dt <= now_dt:
                    conn.execute(
                        "UPDATE refresh_tokens SET revoked_at = ? WHERE id = ?",
                        (now_iso, row["id"]),
                    )
                    conn.commit()
                    return None, "expired"

                user_row = conn.execute(
                    "SELECT * FROM users WHERE id = ?",
                    (row["user_id"],),
                ).fetchone()
                if not user_row:
                    conn.execute("DELETE FROM refresh_tokens WHERE id = ?", (row["id"],))
                    conn.commit()
                    return None, "not_found"

                user = self._row_to_user(user_row)
                if getattr(user, "status", "active") == "locked":
                    conn.execute(
                        "UPDATE refresh_tokens SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
                        (now_iso, user.id),
                    )
                    conn.commit()
                    return None, "locked"

                # Rotate: revoke consumed token + insert fresh token + refresh last_login
                conn.execute(
                    "UPDATE refresh_tokens SET revoked_at = ? WHERE id = ?",
                    (now_iso, row["id"]),
                )
                new_id = f"rt-{uuid.uuid4().hex[:16]}"
                conn.execute(
                    """
                    INSERT INTO refresh_tokens (id, user_id, token_hash, expires_at, revoked_at, user_agent, ip, created_at)
                    VALUES (?, ?, ?, ?, NULL, ?, ?, ?)
                    """,
                    (new_id, user.id, new_token_hash, new_expires_at, user_agent, ip, now_iso),
                )
                conn.execute(
                    "UPDATE users SET last_login = ? WHERE id = ?",
                    (now_iso, user.id),
                )
                conn.commit()
                user.last_login = now_iso
                return user, None
            finally:
                conn.close()

    def revoke_refresh_token(self, token_hash: str) -> bool:
        """Revoke a single refresh token by its SHA-256 hash."""
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "UPDATE refresh_tokens SET revoked_at = ? WHERE token_hash = ? AND revoked_at IS NULL",
                    (now_iso, token_hash),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def revoke_all_user_refresh_tokens(self, user_id: str) -> int:
        """Revoke all active refresh tokens belonging to a user (password change, lock, admin reset)."""
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "UPDATE refresh_tokens SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
                    (now_iso, user_id),
                )
                conn.commit()
                return cur.rowcount
            finally:
                conn.close()

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (chỉ dùng trong testing)."""
        with cls._lock:
            cls._instance = None


# ─── Change events (SSE) ──────────────────────────────────────────────────────
# Sau mỗi thao tác ghi, phát tín hiệu "dữ liệu đã đổi" để Admin UI tải lại ngay.

_MUTATION_TOPICS: Dict[str, Tuple[str, ...]] = {
    "save_document": ("documents", "pipeline"),
    "save_report": ("documents",),
    "save_citation_override": ("documents",),
    "delete_document": ("documents",),
    "reassign_document_owner": ("documents", "users"),
    "create_user": ("users",),
    "update_user": ("users",),
    "delete_user": ("users", "documents"),
    "log_audit": ("audit", "users"),
    "update_system_settings": ("settings",),
    "create_notification": ("notifications",),
    "mark_notifications_read": ("notifications",),
}


def _with_change_event(method, topics: Tuple[str, ...]):
    import functools

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        result = method(self, *args, **kwargs)
        try:
            from backend.app.services.event_bus import publish

            publish(*topics)
        except Exception:  # pragma: no cover - event bus không bao giờ được làm hỏng thao tác ghi
            pass
        return result

    return wrapper


for _name, _topics in _MUTATION_TOPICS.items():
    setattr(DocumentStore, _name, _with_change_event(getattr(DocumentStore, _name), _topics))
