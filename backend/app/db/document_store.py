"""
DocumentStore — lưu trữ bền vững Documents và Reports bằng SQLite.

Thay thế in-memory ``_report_store`` và ``_document_list`` trong deps.py,
đảm bảo dữ liệu tồn tại qua các lần restart backend / container.

Pattern: Singleton thread-safe, giống CacheManager.
"""

from datetime import datetime, timezone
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

_ALL_DDL = [
    _DDL_DOCUMENTS,
    _DDL_REPORTS,
    _DDL_USERS,
    _DDL_SYSTEM_SETTINGS,
    _DDL_AUDIT_LOGS,
    _DDL_CITATION_OVERRIDES,
    _DDL_IDX_DOC_CREATED,
    _DDL_IDX_REPORT_DOC,
    _DDL_IDX_USERS_EMAIL,
    _DDL_IDX_AUDIT_CREATED,
    _DDL_IDX_AUDIT_USER,
    _DDL_IDX_OVERRIDE_CITATION,
    _DDL_IDX_OVERRIDE_DOC,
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
            for ddl in _ALL_DDL:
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

            # Gán user_id mặc định cho các tài liệu cũ chưa có user_id
            conn.execute("UPDATE documents SET user_id = 'user-001' WHERE user_id IS NULL;")
            conn.commit()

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
                    "Võ Thanh Phong",
                    "thanhphongvo21112005@gmail.com",
                    hash_password("password123"),
                    "https://ui-avatars.com/api/?name=Vo+Thanh+Phong&background=2563eb&color=fff&size=128",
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
                initial_settings = {
                    "uploadPolicy": json.dumps({"maxFileSizeMB": 50, "allowedFormats": [".pdf"]}),
                    "analysisDefaults": json.dumps({"similarityThreshold": 0.75, "citationStyle": "APA"}),
                    "notifications": json.dumps({"emailNotificationsEnabled": True, "notifyOnComplete": True}),
                    "security": json.dumps({"allowPublicRegistration": True, "jwtExpireMinutes": 1440}),
                    "integrations": json.dumps({"openAlexMailto": "admin@vericite.edu", "semanticScholarApiKey": ""}),
                }
                for k, v in initial_settings.items():
                    conn.execute("INSERT OR REPLACE INTO system_settings (key, value) VALUES (?, ?)", (k, v))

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
        """Cập nhật thông tin người dùng (tên, khoa, role, status)."""
        with self._conn_lock:
            conn = self._connect()
            try:
                fields = []
                vals = []
                for k in ["name", "department", "role", "status"]:
                    if k in updates and updates[k] is not None:
                        fields.append(f"{k} = ?")
                        vals.append(updates[k])
                if not fields:
                    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
                    return self._row_to_user(row) if row else None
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
                if owner_id:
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

    def get_flagged_citations(self) -> List[dict]:
        """Tập hợp tất cả trích dẫn bị đánh dấu nghi ngờ hoặc ảo giác trên toàn hệ thống."""
        with self._conn_lock:
            conn = self._connect()
            try:
                overrides_map = self.get_citation_overrides_map()
                reports = conn.execute(
                    """
                    SELECT r.report_json, d.id AS doc_id, d.filename, u.id AS user_id, u.name AS user_name
                    FROM reports r
                    JOIN documents d ON r.document_id = d.id
                    LEFT JOIN users u ON d.user_id = u.id
                    ORDER BY r.created_at DESC
                    LIMIT 100
                    """
                ).fetchall()

                flagged_list = []
                for rep in reports:
                    try:
                        data = json.loads(rep["report_json"])
                        citations = data.get("citations", [])
                        for c in citations:
                            status = c.get("status", "")
                            c_id = str(c.get("id", ""))
                            if status in ("SUSPICIOUS", "HALLUCINATED") or c_id in overrides_map:
                                override_obj = overrides_map.get(c_id)
                                flagged_list.append({
                                    "id": c_id,
                                    "citationText": c.get("rawText") or c.get("title") or c.get("displayAuthor", "Unknown citation"),
                                    "status": status,
                                    "confidence": float(c.get("confidence", 0.85)),
                                    "documentId": rep["doc_id"],
                                    "documentFilename": rep["filename"],
                                    "owner": {
                                        "id": rep["user_id"] or "unknown",
                                        "name": rep["user_name"] or "Unknown",
                                    },
                                    "flagged": status in ("SUSPICIOUS", "HALLUCINATED"),
                                    "override": override_obj,
                                    "createdAt": c.get("createdAt") or data.get("uploadDate") or datetime.now(timezone.utc).isoformat(),
                                })
                    except Exception:
                        continue
                return flagged_list
            finally:
                conn.close()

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
                    where_clauses.append("(LOWER(user_name) LIKE ? OR LOWER(action) LIKE ? OR LOWER(COALESCE(target_label, '')) LIKE ?)")
                    params.extend([q, q, q])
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

    def get_system_settings(self) -> dict:
        """Lấy cấu hình hệ thống từ SQLite (ghép với defaults)."""
        defaults = {
            "uploadPolicy": {"maxFileSizeMB": 50, "allowedFormats": [".pdf"]},
            "analysisDefaults": {"similarityThreshold": 0.75, "citationStyle": "APA"},
            "notifications": {"emailNotificationsEnabled": True, "notifyOnComplete": True},
            "security": {"allowPublicRegistration": True, "jwtExpireMinutes": 1440},
            "integrations": {"openAlexMailto": "admin@vericite.edu", "semanticScholarApiKey": ""},
        }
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

    # ─── Admin Dashboard Stats & Analytics ────────────────────────────────

    def get_admin_system_stats(self) -> dict:
        """Tổng hợp KPI toàn hệ thống cho Admin Dashboard."""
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
                        COALESCE(AVG(integrity_score), 0.0) AS avg_integrity_score
                    FROM documents
                    """
                ).fetchone()

                trend_rows = conn.execute(
                    """
                    SELECT 
                        SUBSTR(created_at, 1, 10) AS dt,
                        COUNT(*) AS cnt
                    FROM documents
                    GROUP BY dt
                    ORDER BY dt DESC
                    LIMIT 7
                    """
                ).fetchall()
                upload_trend = [{"date": r["dt"], "count": r["cnt"]} for r in reversed(trend_rows)]
                if not upload_trend:
                    upload_trend = [{"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "count": 0}]

                issue_rows = conn.execute(
                    """
                    SELECT d.*, u.name AS owner_name, u.email AS owner_email, u.avatar AS owner_avatar
                    FROM documents d
                    LEFT JOIN users u ON d.user_id = u.id
                    WHERE d.status = 'FAILED' OR d.integrity_score < 60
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

    def get_admin_analytics(self) -> dict:
        """Báo cáo phân tích chuyên sâu cho Admin Analytics."""
        with self._conn_lock:
            conn = self._connect()
            try:
                trend_rows = conn.execute(
                    """
                    SELECT 
                        SUBSTR(created_at, 1, 10) AS dt,
                        SUM(hallucinated) AS hall_count,
                        SUM(total_citations) AS cit_count
                    FROM documents
                    GROUP BY dt
                    ORDER BY dt ASC
                    LIMIT 14
                    """
                ).fetchall()
                hall_trend = []
                for r in trend_rows:
                    cits = r["cit_count"] or 0
                    halls = r["hall_count"] or 0
                    rate = round((halls / cits) * 100, 1) if cits > 0 else 0.0
                    hall_trend.append({"date": r["dt"], "rate": rate})
                if not hall_trend:
                    hall_trend = [{"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "rate": 0.0}]

                dept_rows = conn.execute(
                    """
                    SELECT 
                        u.department,
                        COALESCE(SUM(d.hallucinated), 0) AS hallucinated,
                        COALESCE(SUM(d.suspicious), 0) AS suspicious,
                        COALESCE(SUM(d.verified), 0) AS verified
                    FROM users u
                    LEFT JOIN documents d ON u.id = d.user_id
                    GROUP BY u.department
                    """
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

                dist_ranges = [
                    ("0–20", 0, 20),
                    ("21–40", 21, 40),
                    ("41–60", 41, 60),
                    ("61–80", 61, 80),
                    ("81–100", 81, 100),
                ]
                integrity_dist = []
                for label, low, high in dist_ranges:
                    cnt = conn.execute(
                        "SELECT COUNT(*) FROM documents WHERE integrity_score >= ? AND integrity_score <= ?",
                        (low, high),
                    ).fetchone()[0]
                    integrity_dist.append({"range": label, "count": cnt})

                top_rows = conn.execute(
                    """
                    SELECT 
                        u.id, u.name, u.email, u.department,
                        COUNT(d.id) AS doc_count,
                        COALESCE(AVG(d.integrity_score), 0.0) AS avg_integrity
                    FROM users u
                    LEFT JOIN documents d ON u.id = d.user_id
                    GROUP BY u.id
                    ORDER BY doc_count DESC
                    LIMIT 5
                    """
                ).fetchall()
                top_users = []
                for i, r in enumerate(top_rows, 1):
                    top_users.append({
                        "rank": i,
                        "name": r["name"],
                        "email": r["email"],
                        "department": r["department"],
                        "documentCount": int(r["doc_count"]),
                        "avgIntegrity": round(float(r["avg_integrity"]), 1),
                    })

                return {
                    "hallucinationTrend": hall_trend,
                    "byDepartment": by_dept,
                    "integrityDistribution": integrity_dist,
                    "topUsers": top_users,
                }
            finally:
                conn.close()

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (chỉ dùng trong testing)."""
        with cls._lock:
            cls._instance = None
