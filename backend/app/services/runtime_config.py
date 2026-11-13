"""
Runtime Config — áp dụng System Settings do admin lưu (SQLite) vào cấu hình đang chạy.

Trước đây một số mục trong trang Settings chỉ được lưu mà không có tác dụng. Module này
nối chúng vào pipeline thật:

- analysisDefaults.similarityThreshold  → Settings.SIMILARITY_THRESHOLD (+ Similarity/Rule engine)
- analysisDefaults.citationStyle        → Settings.DEFAULT_CITATION_STYLE (fallback khi không tự nhận diện)
- integrations.openAlexMailto           → OPENALEX_MAILTO + CROSSREF_MAILTO (polite pool)
- integrations.semanticScholarApiKey    → SEMANTIC_SCHOLAR_API_KEY

Giá trị rỗng nghĩa là "dùng giá trị từ biến môi trường (.env)". ``apply_runtime_settings``
được gọi lúc khởi động và sau mỗi lần admin lưu Settings; không cần restart hay nạp lại model.
"""

import logging
import threading
from typing import Any, Dict, Optional

from backend.app.core.config import get_settings

logger = logging.getLogger("vericite.runtime_config")

_lock = threading.Lock()
_env_defaults: Optional[Dict[str, Any]] = None

_MANAGED_KEYS = (
    "SIMILARITY_THRESHOLD",
    "MULTILINGUAL_SIMILARITY_THRESHOLD",
    "MULTILINGUAL_NLI_ENABLED",
    "DEFAULT_CITATION_STYLE",
    "OPENALEX_MAILTO",
    "CROSSREF_MAILTO",
    "SEMANTIC_SCHOLAR_API_KEY",
    "ENABLE_VN_LOCAL",
    "ENABLE_DOAJ",
    "CORE_API_KEY",
)

_SECRET_KEYS = ("SEMANTIC_SCHOLAR_API_KEY", "CORE_API_KEY")

SIMILARITY_MIN = 0.2
SIMILARITY_MAX = 0.9


def _parse_threshold(raw_value: Any) -> Optional[float]:
    """Parse and validate similarity threshold within [SIMILARITY_MIN, SIMILARITY_MAX]."""
    if isinstance(raw_value, bool) or raw_value is None:
        return None
    try:
        threshold = float(raw_value)
    except (TypeError, ValueError):
        return None
    if SIMILARITY_MIN <= threshold <= SIMILARITY_MAX:
        return threshold
    return None


def _snapshot_env_defaults() -> Dict[str, Any]:
    """Ghi nhớ giá trị gốc (từ .env) lần đầu để có thể khôi phục khi admin xóa giá trị."""
    global _env_defaults
    if _env_defaults is None:
        cfg = get_settings()
        _env_defaults = {k: getattr(cfg, k) for k in _MANAGED_KEYS}
    return _env_defaults


def compute_overrides(stored: Dict[str, Any]) -> Dict[str, Any]:
    """Chuyển cấu trúc settings của admin thành các override cho Settings (đã validate)."""
    env = _snapshot_env_defaults()
    overrides: Dict[str, Any] = dict(env)

    analysis = stored.get("analysisDefaults") or {}
    threshold = _parse_threshold(analysis.get("similarityThreshold"))
    if threshold is not None:
        overrides["SIMILARITY_THRESHOLD"] = threshold

    ml_threshold = _parse_threshold(analysis.get("multilingualSimilarityThreshold"))
    if ml_threshold is not None:
        overrides["MULTILINGUAL_SIMILARITY_THRESHOLD"] = ml_threshold

    if isinstance(analysis.get("multilingualNliEnabled"), bool):
        overrides["MULTILINGUAL_NLI_ENABLED"] = analysis["multilingualNliEnabled"]

    style = str(analysis.get("citationStyle") or "UNKNOWN").upper()
    overrides["DEFAULT_CITATION_STYLE"] = style if style in ("APA", "IEEE", "UNKNOWN") else "UNKNOWN"

    integrations = stored.get("integrations") or {}
    mailto = str(integrations.get("openAlexMailto") or "").strip()
    if mailto and "@" in mailto:
        overrides["OPENALEX_MAILTO"] = mailto
        overrides["CROSSREF_MAILTO"] = mailto

    s2_key = str(integrations.get("semanticScholarApiKey") or "").strip()
    if s2_key:
        overrides["SEMANTIC_SCHOLAR_API_KEY"] = s2_key

    core_key = str(integrations.get("coreApiKey") or "").strip()
    if core_key:
        overrides["CORE_API_KEY"] = core_key

    if isinstance(integrations.get("vnLocalEnabled"), bool):
        overrides["ENABLE_VN_LOCAL"] = integrations["vnLocalEnabled"]

    if isinstance(integrations.get("doajEnabled"), bool):
        overrides["ENABLE_DOAJ"] = integrations["doajEnabled"]

    return overrides


def apply_runtime_settings(stored: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Áp dụng settings của admin vào cấu hình đang chạy và các thành phần pipeline đã khởi tạo.

    Returns:
        Dict các giá trị hiệu lực (không chứa API key thật).
    """
    if stored is None:
        from backend.app.api.deps import get_document_store

        stored = get_document_store().get_system_settings()

    with _lock:
        overrides = compute_overrides(stored)
        cfg = get_settings()
        for key, value in overrides.items():
            setattr(cfg, key, value)

        # Cập nhật các thành phần đã khởi tạo (nếu pipeline đã được tạo)
        try:
            from backend.app.api import deps

            pipeline = getattr(deps, "_pipeline_service", None)
            if pipeline is not None and hasattr(pipeline, "reconfigure"):
                pipeline.reconfigure()
        except Exception as exc:  # pragma: no cover - không để lỗi cấu hình làm hỏng API
            logger.warning("Pipeline reconfigure failed: %s", exc)

    effective = {k: v for k, v in overrides.items() if k not in _SECRET_KEYS}
    effective["SEMANTIC_SCHOLAR_API_KEY_SET"] = bool(overrides.get("SEMANTIC_SCHOLAR_API_KEY"))
    effective["CORE_API_KEY_SET"] = bool(overrides.get("CORE_API_KEY"))
    logger.info("Runtime settings applied: %s", effective)
    return effective


def get_effective_settings() -> Dict[str, Any]:
    """Giá trị đang có hiệu lực (phục vụ hiển thị/test), không lộ API key."""
    cfg = get_settings()
    return {
        "similarityThreshold": cfg.SIMILARITY_THRESHOLD,
        "multilingualSimilarityThreshold": cfg.MULTILINGUAL_SIMILARITY_THRESHOLD,
        "multilingualNliEnabled": cfg.MULTILINGUAL_NLI_ENABLED,
        "citationStyle": cfg.DEFAULT_CITATION_STYLE,
        "mailto": cfg.OPENALEX_MAILTO,
        "semanticScholarKeySet": bool(cfg.SEMANTIC_SCHOLAR_API_KEY),
        "vnLocalEnabled": cfg.ENABLE_VN_LOCAL,
        "doajEnabled": cfg.ENABLE_DOAJ,
        "coreKeySet": bool(cfg.CORE_API_KEY),
    }


__all__ = ["apply_runtime_settings", "compute_overrides", "get_effective_settings"]
