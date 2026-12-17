"""
Cấu hình tập trung cho VeriCite Backend.

Sử dụng pydantic-settings để load config từ biến môi trường và file .env.
"""

from functools import lru_cache
import json
from pathlib import Path
from typing import Dict, Optional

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
    CORE_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # ─── Academic Provider Toggles (Safety Controls) ──────────────────
    ENABLE_CROSSREF: bool = True
    ENABLE_SEMANTIC_SCHOLAR: bool = True
    ENABLE_OPENALEX: bool = True
    ENABLE_VN_LOCAL: bool = True
    ENABLE_DOAJ: bool = True
    ENABLE_CORE: bool = True
    ENABLE_LIVE_API_TEST: bool = False  # Phép thử API thật phải bật rõ ràng

    # ─── SQLite Cache ─────────────────────────────────────────────────
    SQLITE_CACHE_DB_PATH: str = "data/api_cache.db"
    CACHE_TTL_DAYS: int = 30

    # ─── SQLite Documents / Reports Store ────────────────────────────
    SQLITE_DOCS_DB_PATH: str = "data/documents.db"

    # ─── SQLite Local Vietnamese Index (OAI-PMH FTS5) ────────────────
    SQLITE_VN_INDEX_DB_PATH: str = "data/vn_index.db"
    VN_OAI_SOURCES: str = (
        '{"vjol": "https://vjol.info.vn/index.php/index/oai",'
        ' "ctu_js": "https://ctujsvn.ctu.edu.vn/index.php/index/oai",'
        ' "ou_js": "https://journalofscience.ou.edu.vn/index.php/index/oai"}'
    )

    # ─── Rate Limiting (requests per second) ──────────────────────────
    CROSSREF_RATE_LIMIT: float = 5.0
    SEMANTIC_SCHOLAR_RATE_LIMIT: float = 0.5
    SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT: float = 1.0
    OPENALEX_RATE_LIMIT: float = 10.0
    DOAJ_RATE_LIMIT: float = 2.0
    CORE_RATE_LIMIT: float = 1.0

    # ─── Fuzzy-Matching Thresholds ────────────────────────────────────
    TITLE_MATCH_THRESHOLD: float = 0.85
    AUTHOR_MATCH_THRESHOLD: float = 0.80
    YEAR_TOLERANCE: int = 1

    # ─── Neuro Checker ────────────────────────────────────────────────
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    MULTILINGUAL_EMBEDDING_MODEL_NAME: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    MULTILINGUAL_AUTO_ROUTING: bool = True
    SIMILARITY_THRESHOLD: float = 0.45
    MULTILINGUAL_SIMILARITY_THRESHOLD: float = 0.42
    # Phong cách trích dẫn mặc định khi không tự nhận diện được (APA | IEEE | UNKNOWN=auto)
    DEFAULT_CITATION_STYLE: str = "UNKNOWN"
    SIMILARITY_HIGH_THRESHOLD: float = 0.65
    NLI_MODEL_NAME: str = "cross-encoder/nli-MiniLM2-L6-H768"
    NLI_ENABLED: bool = True
    MULTILINGUAL_NLI_ENABLED: bool = False
    MULTILINGUAL_NLI_MODEL_NAME: str = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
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
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30  # 30 days persistent auto-login session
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
    def _resolve_backend_path(self, raw_path: str) -> Path:
        """Resolve paths relative to backend/ so cwd never breaks SQLite locations."""
        raw = Path(raw_path)
        if raw.is_absolute():
            return raw
        # __file__ = backend/app/core/config.py  → .parents[2] = backend/
        backend_dir = Path(__file__).resolve().parents[2]
        if len(raw.parts) >= 2 and raw.parts[0] == backend_dir.name:
            return backend_dir.parent / raw
        return backend_dir / raw

    @property
    def cache_db_path(self) -> Path:
        """Trả về Path object cho SQLite cache database."""
        return self._resolve_backend_path(self.SQLITE_CACHE_DB_PATH)

    @property
    def docs_db_path(self) -> Path:
        """Trả về Path object cho SQLite document/report database."""
        return self._resolve_backend_path(self.SQLITE_DOCS_DB_PATH)

    @property
    def vn_index_db_path(self) -> Path:
        """Return Path for local Vietnamese OAI-PMH FTS5 database."""
        return self._resolve_backend_path(self.SQLITE_VN_INDEX_DB_PATH)

    @property
    def vn_oai_sources_map(self) -> Dict[str, str]:
        """Parse configured VN_OAI_SOURCES JSON string into a {repo_id: oai_url} map."""
        try:
            parsed = json.loads(self.VN_OAI_SOURCES or "{}")
            if isinstance(parsed, dict):
                return {
                    str(k).strip(): str(v).strip()
                    for k, v in parsed.items()
                    if str(k).strip() and str(v).strip()
                }
        except Exception:
            pass
        return {}

    @property
    def semantic_scholar_rate(self) -> float:
        """Rate limit hiệu lực cho Semantic Scholar.

        - Không có API key: dùng SEMANTIC_SCHOLAR_RATE_LIMIT (mặc định 0.5 req/s cho shared pool).
        - Có API key: dùng SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT (mặc định 1.0 req/s theo gói chuẩn S2;
          tăng giá trị này trong .env nếu được AI2 cấp hạn mức cao hơn).
        """
        if self.SEMANTIC_SCHOLAR_API_KEY:
            return self.SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT
        return self.SEMANTIC_SCHOLAR_RATE_LIMIT


@lru_cache()
def get_settings() -> Settings:
    """Singleton factory cho Settings. Cache kết quả."""
    return Settings()
