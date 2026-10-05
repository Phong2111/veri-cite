"""
Định nghĩa schema cho SQLite Cache database.

Tạo bảng ``api_cache`` lưu trữ kết quả tra cứu API học thuật,
giúp tránh gọi lặp và tuân thủ rate limit.
"""

import sqlite3
from pathlib import Path

from backend.app.core.logging import get_logger

logger = get_logger(__name__)

# ─── DDL Statements ──────────────────────────────────────────────────────────

CREATE_API_CACHE_TABLE = """
CREATE TABLE IF NOT EXISTS api_cache (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    cache_key        TEXT    UNIQUE NOT NULL,
    api_source       TEXT    NOT NULL,
    lookup_type      TEXT    NOT NULL,
    query_params     TEXT    NOT NULL,
    response_data    TEXT    NOT NULL,
    found            INTEGER NOT NULL DEFAULT 0,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
    expires_at       TEXT    NOT NULL,
    external_id      TEXT,
    fields_retrieved TEXT,
    has_abstract     INTEGER NOT NULL DEFAULT 0
);
"""

CREATE_INDEX_CACHE_KEY = """
CREATE INDEX IF NOT EXISTS idx_cache_key ON api_cache(cache_key);
"""

CREATE_INDEX_EXPIRES = """
CREATE INDEX IF NOT EXISTS idx_expires ON api_cache(expires_at);
"""

CREATE_INDEX_SOURCE = """
CREATE INDEX IF NOT EXISTS idx_source ON api_cache(api_source);
"""

CREATE_INDEX_EXTERNAL_ID = """
CREATE INDEX IF NOT EXISTS idx_external_id ON api_cache(external_id);
"""

ALL_INDEXES = [
    CREATE_INDEX_CACHE_KEY,
    CREATE_INDEX_EXPIRES,
    CREATE_INDEX_SOURCE,
    CREATE_INDEX_EXTERNAL_ID,
]

ALL_DDL = [
    CREATE_API_CACHE_TABLE,
    *ALL_INDEXES,
]


def init_database(db_path: str | Path) -> None:
    """
    Tạo database và tất cả bảng / index nếu chưa tồn tại.
    Tự động migrate các cột provenance/audit (external_id, fields_retrieved, has_abstract)
    nếu bảng api_cache đã tồn tại từ trước trước khi tạo index.

    Args:
        db_path: Đường dẫn tới file SQLite (tự tạo parent dirs).
    """
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    try:
        cursor = conn.cursor()
        # 1. Tạo bảng nếu chưa có
        cursor.execute(CREATE_API_CACHE_TABLE)

        # 2. Migration an toàn cho database hiện có trước khi tạo index
        existing_cols = {
            row[1] for row in cursor.execute("PRAGMA table_info(api_cache)").fetchall()
        }
        if "external_id" not in existing_cols:
            cursor.execute("ALTER TABLE api_cache ADD COLUMN external_id TEXT")
        if "fields_retrieved" not in existing_cols:
            cursor.execute("ALTER TABLE api_cache ADD COLUMN fields_retrieved TEXT")
        if "has_abstract" not in existing_cols:
            cursor.execute(
                "ALTER TABLE api_cache ADD COLUMN has_abstract INTEGER NOT NULL DEFAULT 0"
            )

        # 3. Tạo các index
        for idx_ddl in ALL_INDEXES:
            cursor.execute(idx_ddl)

        conn.commit()
        logger.info("Database initialized with provenance audit schema at %s", db_path)
    finally:
        conn.close()
