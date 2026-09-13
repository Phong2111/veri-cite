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
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    cache_key     TEXT    UNIQUE NOT NULL,
    api_source    TEXT    NOT NULL,
    lookup_type   TEXT    NOT NULL,
    query_params  TEXT    NOT NULL,
    response_data TEXT    NOT NULL,
    found         INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
    expires_at    TEXT    NOT NULL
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

ALL_DDL = [
    CREATE_API_CACHE_TABLE,
    CREATE_INDEX_CACHE_KEY,
    CREATE_INDEX_EXPIRES,
    CREATE_INDEX_SOURCE,
]


def init_database(db_path: str | Path) -> None:
    """
    Tạo database và tất cả bảng / index nếu chưa tồn tại.

    Args:
        db_path: Đường dẫn tới file SQLite (tự tạo parent dirs).
    """
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    try:
        cursor = conn.cursor()
        for ddl in ALL_DDL:
            cursor.execute(ddl)
        conn.commit()
        logger.info("Database initialized at %s", db_path)
    finally:
        conn.close()
