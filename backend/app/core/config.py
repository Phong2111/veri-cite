"""
Cấu hình tập trung cho VeriCite Backend.

Sử dụng pydantic-settings để load config từ biến môi trường và file .env.
"""

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Cấu hình toàn cục cho VeriCite."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── General ──────────────────────────────────────────────────────
    APP_NAME: str = "VeriCite"
    DEBUG: bool = False

    # ─── API Credentials / Identifiers ────────────────────────────────
    CROSSREF_MAILTO: str = "research@vericite.org"
    SEMANTIC_SCHOLAR_API_KEY: str = ""
    OPENALEX_MAILTO: str = "research@vericite.org"
    OPENALEX_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # ─── Academic Provider Toggles (Safety Controls) ──────────────────
    ENABLE_CROSSREF: bool = True
    ENABLE_SEMANTIC_SCHOLAR: bool = True
    ENABLE_OPENALEX: bool = True
    ENABLE_LIVE_API_TEST: bool = False  # Phép thử API thật phải bật rõ ràng

    # ─── SQLite Cache ─────────────────────────────────────────────────
    SQLITE_CACHE_DB_PATH: str = "data/api_cache.db"
    CACHE_TTL_DAYS: int = 30

    # ─── SQLite Documents / Reports Store ────────────────────────────
    SQLITE_DOCS_DB_PATH: str = "data/documents.db"

    # ─── Rate Limiting (requests per second) ──────────────────────────
    CROSSREF_RATE_LIMIT: float = 5.0
    SEMANTIC_SCHOLAR_RATE_LIMIT: float = 0.9
    OPENALEX_RATE_LIMIT: float = 10.0

    # ─── Fuzzy-Matching Thresholds ────────────────────────────────────
    TITLE_MATCH_THRESHOLD: float = 0.85
    AUTHOR_MATCH_THRESHOLD: float = 0.80
    YEAR_TOLERANCE: int = 1

    # ─── Neuro Checker ────────────────────────────────────────────────
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    MULTILINGUAL_EMBEDDING_MODEL_NAME: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    MULTILINGUAL_AUTO_ROUTING: bool = True
    SIMILARITY_THRESHOLD: float = 0.45
    # Phong cách trích dẫn mặc định khi không tự nhận diện được (APA | IEEE | UNKNOWN=auto)
    DEFAULT_CITATION_STYLE: str = "UNKNOWN"
    SIMILARITY_HIGH_THRESHOLD: float = 0.65
    NLI_MODEL_NAME: str = "cross-encoder/nli-MiniLM2-L6-H768"
    NLI_ENABLED: bool = True
    PREWARM_MODELS: bool = True

    # ─── HTTP Client ──────────────────────────────────────────────────
    HTTP_TIMEOUT: int = 15
    HTTP_MAX_RETRIES: int = 3
    HTTP_BACKOFF_FACTOR: float = 1.0

    # ─── Concurrency ─────────────────────────────────────────────────
    MAX_CONCURRENT_API_CALLS: int = 3

    # ─── Security & JWT Authentication ────────────────────────────────
    JWT_SECRET_KEY: str = "vericite-super-secret-jwt-key-for-academic-integrity-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    AUTH_REQUIRED: bool = True

    # ─── Email Notifications (SMTP, tùy chọn) ─────────────────────────
    # Để trống SMTP_HOST → chỉ gửi thông báo trong ứng dụng (in-app).
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "VeriCite <no-reply@vericite.local>"
    SMTP_USE_TLS: bool = True

    # ─── Helpers ──────────────────────────────────────────────────────
    @property
    def cache_db_path(self) -> Path:
        """Trả về Path object cho SQLite cache database.

        Nếu SQLITE_CACHE_DB_PATH là relative path, resolve nó relative
        đến thư mục backend/ (thư mục chứa package backend.app),
        không phải CWD — tránh lỗi khi uvicorn chạy từ project root.
        """
        raw = Path(self.SQLITE_CACHE_DB_PATH)
        if raw.is_absolute():
            return raw
        # __file__ = backend/app/core/config.py  → .parents[2] = backend/
        backend_dir = Path(__file__).resolve().parents[2]
        return backend_dir / raw

    @property
    def docs_db_path(self) -> Path:
        """Trả về Path object cho SQLite document/report database.

        Cùng logic resolve với cache_db_path — relative to backend/.
        """
        raw = Path(self.SQLITE_DOCS_DB_PATH)
        if raw.is_absolute():
            return raw
        backend_dir = Path(__file__).resolve().parents[2]
        return backend_dir / raw

    @property
    def semantic_scholar_rate(self) -> float:
        """Rate limit tự điều chỉnh: nếu có API key → 10 req/s."""
        if self.SEMANTIC_SCHOLAR_API_KEY:
            return 10.0
        return self.SEMANTIC_SCHOLAR_RATE_LIMIT


@lru_cache()
def get_settings() -> Settings:
    """Singleton factory cho Settings. Cache kết quả."""
    return Settings()
