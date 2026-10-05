"""
CacheManager — quản lý SQLite cache cho kết quả API học thuật.

Thread-safe, tự động khởi tạo database, hỗ trợ TTL và cleanup.
"""

import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import APISource, LookupType
from backend.app.core.logging import get_logger
from backend.app.db.base import init_database

logger = get_logger(__name__)


class CacheManager:
    """
    Singleton-style cache manager sử dụng SQLite.

    Mỗi kết quả API được lưu với một ``cache_key`` duy nhất
    (hash của source + lookup_type + query params) và TTL.

    Sử dụng:
        cache = CacheManager()
        result = cache.get("crossref", "doi", "10.1145/3292500.3330672")
        if result is None:
            # gọi API thật ...
            cache.set("crossref", "doi", "10.1145/3292500.3330672", data, found=True)
    """

    _instance: Optional["CacheManager"] = None
    _lock = threading.Lock()

    def __new__(cls, settings: Optional[Settings] = None) -> "CacheManager":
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
        self._db_path = self._settings.cache_db_path
        self._ttl_days = self._settings.CACHE_TTL_DAYS
        self._conn_lock = threading.Lock()

        # Tạo database nếu chưa có
        init_database(self._db_path)
        self._initialized = True
        logger.info(
            "CacheManager initialized | db=%s | ttl=%d days",
            self._db_path,
            self._ttl_days,
        )

    # ─── Connection Helper ────────────────────────────────────────────

    def _get_connection(self) -> sqlite3.Connection:
        """Tạo connection mới (SQLite không cho phép share connection giữa threads)."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    # ─── Key Generation ───────────────────────────────────────────────

    @staticmethod
    def _make_cache_key(
        api_source: str, lookup_type: str, query: str
    ) -> str:
        """
        Tạo cache key duy nhất từ source + lookup_type + query.

        Dùng SHA-256 hash để đảm bảo key có độ dài cố định
        và tránh lỗi ký tự đặc biệt.
        """
        raw = f"{api_source}::{lookup_type}::{query.strip().lower()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    # ─── Public API ───────────────────────────────────────────────────

    def get(
        self,
        api_source: str,
        lookup_type: str,
        query: str,
    ) -> Optional[dict[str, Any]]:
        """
        Tra cứu cache.

        Returns:
            ``dict`` chứa response data nếu hit (và chưa hết hạn),
            ``None`` nếu miss hoặc expired.
        """
        cache_key = self._make_cache_key(api_source, lookup_type, query)
        now = datetime.now(timezone.utc).isoformat()

        with self._conn_lock:
            conn = self._get_connection()
            try:
                row = conn.execute(
                    """
                    SELECT response_data, found, api_source, lookup_type,
                           external_id, fields_retrieved, has_abstract,
                           created_at, expires_at
                    FROM api_cache
                    WHERE cache_key = ? AND expires_at > ?
                    """,
                    (cache_key, now),
                ).fetchone()

                if row is not None:
                    logger.debug("Cache HIT | key=%s…", cache_key[:12])
                    fields_parsed = []
                    if row["fields_retrieved"]:
                        try:
                            fields_parsed = json.loads(row["fields_retrieved"])
                        except Exception:
                            fields_parsed = [f.strip() for f in row["fields_retrieved"].split(",") if f.strip()]

                    return {
                        "data": json.loads(row["response_data"]) if row["response_data"] else None,
                        "found": bool(row["found"]),
                        "api_source": row["api_source"],
                        "lookup_type": row["lookup_type"],
                        "external_id": row["external_id"],
                        "fields_retrieved": fields_parsed,
                        "has_abstract": bool(row["has_abstract"]),
                        "created_at": row["created_at"],
                        "expires_at": row["expires_at"],
                    }

                logger.debug("Cache MISS | key=%s…", cache_key[:12])
                return None
            finally:
                conn.close()

    def set(
        self,
        api_source: str,
        lookup_type: str,
        query: str,
        response_data: Any,
        found: bool = False,
        query_params: Optional[dict] = None,
        external_id: Optional[str] = None,
        fields_retrieved: Optional[list[str]] = None,
        has_abstract: bool = False,
    ) -> None:
        """
        Lưu kết quả API vào cache kèm thông tin provenance/audit.

        Args:
            api_source: Tên API (crossref, semantic_scholar, openalex).
            lookup_type: Loại tra cứu (doi, title_author).
            query: Chuỗi query gốc.
            response_data: Dữ liệu response (sẽ serialize thành JSON).
            found: Kết quả có tìm thấy paper hay không.
            query_params: Params gốc để lưu tham chiếu.
            external_id: Định danh duy nhất nguồn (DOI, S2 paperId, OpenAlex work ID).
            fields_retrieved: Danh sách tên trường metadata thực tế đã thu thập.
            has_abstract: Cờ phân biệt rõ rệt giữa metadata thuần và abstract text.
        """
        cache_key = self._make_cache_key(api_source, lookup_type, query)
        expires_at = (
            datetime.now(timezone.utc) + timedelta(days=self._ttl_days)
        ).isoformat()

        serialized_response = json.dumps(
            response_data, ensure_ascii=False, default=str
        )
        serialized_params = json.dumps(
            query_params or {"query": query}, ensure_ascii=False
        )
        serialized_fields = (
            json.dumps(fields_retrieved, ensure_ascii=False)
            if fields_retrieved is not None
            else None
        )

        with self._conn_lock:
            conn = self._get_connection()
            try:
                conn.execute(
                    """
                    INSERT INTO api_cache
                        (cache_key, api_source, lookup_type, query_params,
                         response_data, found, expires_at,
                         external_id, fields_retrieved, has_abstract)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(cache_key) DO UPDATE SET
                        response_data    = excluded.response_data,
                        found            = excluded.found,
                        expires_at       = excluded.expires_at,
                        external_id      = excluded.external_id,
                        fields_retrieved = excluded.fields_retrieved,
                        has_abstract     = excluded.has_abstract,
                        created_at       = datetime('now')
                    """,
                    (
                        cache_key,
                        api_source,
                        lookup_type,
                        serialized_params,
                        serialized_response,
                        int(found),
                        expires_at,
                        external_id,
                        serialized_fields,
                        int(has_abstract),
                    ),
                )
                conn.commit()
                logger.debug(
                    "Cache SET | source=%s | type=%s | found=%s | ext_id=%s | abstract=%s",
                    api_source,
                    lookup_type,
                    found,
                    external_id,
                    has_abstract,
                )
            finally:
                conn.close()

    def delete_expired(self) -> int:
        """
        Xoá tất cả entries đã hết hạn.

        Returns:
            Số dòng đã xoá.
        """
        now = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._get_connection()
            try:
                cursor = conn.execute(
                    "DELETE FROM api_cache WHERE expires_at <= ?", (now,)
                )
                conn.commit()
                deleted = cursor.rowcount
                if deleted > 0:
                    logger.info("Cleaned %d expired cache entries", deleted)
                return deleted
            finally:
                conn.close()

    def clear_all(self) -> int:
        """Xoá toàn bộ cache. Trả về số dòng đã xoá."""
        with self._conn_lock:
            conn = self._get_connection()
            try:
                cursor = conn.execute("DELETE FROM api_cache")
                conn.commit()
                deleted = cursor.rowcount
                logger.info("Cleared all %d cache entries", deleted)
                return deleted
            finally:
                conn.close()

    def stats(self) -> dict[str, Any]:
        """Thống kê cache: tổng entries, theo nguồn, expired."""
        now = datetime.now(timezone.utc).isoformat()
        with self._conn_lock:
            conn = self._get_connection()
            try:
                total = conn.execute(
                    "SELECT COUNT(*) as cnt FROM api_cache"
                ).fetchone()["cnt"]

                active = conn.execute(
                    "SELECT COUNT(*) as cnt FROM api_cache WHERE expires_at > ?",
                    (now,),
                ).fetchone()["cnt"]

                by_source = {}
                rows = conn.execute(
                    """
                    SELECT api_source, COUNT(*) as cnt
                    FROM api_cache
                    WHERE expires_at > ?
                    GROUP BY api_source
                    """,
                    (now,),
                ).fetchall()
                for row in rows:
                    by_source[row["api_source"]] = row["cnt"]

                return {
                    "total_entries": total,
                    "active_entries": active,
                    "expired_entries": total - active,
                    "by_source": by_source,
                }
            finally:
                conn.close()

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton instance (chỉ dùng trong testing)."""
        with cls._lock:
            cls._instance = None
