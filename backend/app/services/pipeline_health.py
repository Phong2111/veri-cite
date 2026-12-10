"""
Pipeline Health — kiểm tra sức khỏe thật của các module xử lý và nguồn API học thuật.

Không giả lập số liệu:
- Module: kiểm tra import được / model đã load chưa, đo thời gian kiểm tra thực tế.
- Nguồn ngoài: ping nhẹ (timeout ngắn, chạy song song) và cache kết quả ``PING_TTL_SECONDS`` giây
  để không làm chậm trang admin khi auto-refresh.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import importlib
import importlib.util
import logging
import threading
import time
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request

from backend.app.core.config import get_settings
from backend.app.db.session import CacheManager

logger = logging.getLogger("vericite.pipeline_health")

PING_TTL_SECONDS = 60
PING_TIMEOUT_SECONDS = 4

_SOURCES = [
    # (name, display, settings flag, cache api_source key, probe url)
    (
        "crossref",
        "CrossRef Academic API",
        "ENABLE_CROSSREF",
        "crossref",
        "https://api.crossref.org/works?rows=0",
    ),
    (
        "openalex",
        "OpenAlex Scholarly Works API",
        "ENABLE_OPENALEX",
        "openalex",
        "https://api.openalex.org/works?per-page=1&select=id",
    ),
    (
        "semanticscholar",
        "Semantic Scholar Academic Graph",
        "ENABLE_SEMANTIC_SCHOLAR",
        "semantic_scholar",
        "https://api.semanticscholar.org/graph/v1/paper/search?query=attention&limit=1&fields=title",
    ),
    (
        "doaj",
        "DOAJ Open Access API",
        "ENABLE_DOAJ",
        "doaj",
        "https://doaj.org/api/search/articles/science?pageSize=1",
    ),
]

_CORE_PROBE_URL = "https://api.core.ac.uk/v3/search/works?q=science&limit=1"

_ping_lock = threading.Lock()
_ping_cache: Dict[str, Dict[str, Any]] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _probe(url: str, headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    started = time.perf_counter()
    req_headers = {"User-Agent": "VeriCite-HealthCheck/1.0"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=PING_TIMEOUT_SECONDS) as resp:
            code = resp.getcode()
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:  # network down, DNS, timeout
        return {"status": "offline", "ms": None, "at": _now_iso(), "error": str(e)}
    ms = int((time.perf_counter() - started) * 1000)
    if code < 400:
        status = "healthy"
    elif code == 429 or code >= 500:
        status = "degraded"  # reachable but throttled / failing
    else:
        status = "degraded"
    return {"status": status, "ms": ms, "at": _now_iso(), "error": None}


def _ping_sources(
    urls: Dict[str, str],
    headers_by_name: Optional[Dict[str, Dict[str, str]]] = None,
) -> Dict[str, Dict[str, Any]]:
    """Ping song song các nguồn cần kiểm tra; dùng cache TTL."""
    now = time.monotonic()
    results: Dict[str, Dict[str, Any]] = {}
    stale: Dict[str, str] = {}
    headers_map = headers_by_name or {}
    with _ping_lock:
        for name, url in urls.items():
            cached = _ping_cache.get(name)
            if cached and now - cached["ts"] < PING_TTL_SECONDS:
                results[name] = cached["data"]
            else:
                stale[name] = url
    if stale:
        with ThreadPoolExecutor(max_workers=len(stale)) as pool:
            futures = {n: pool.submit(_probe, u, headers_map.get(n)) for n, u in stale.items()}
            for n, fut in futures.items():
                data = fut.result()
                results[n] = data
                with _ping_lock:
                    _ping_cache[n] = {"ts": time.monotonic(), "data": data}
    return results


def invalidate_ping_cache() -> None:
    with _ping_lock:
        _ping_cache.clear()


def _check_import(module: str) -> Dict[str, Any]:
    started = time.perf_counter()
    try:
        ok = importlib.util.find_spec(module) is not None
    except Exception:
        ok = False
    return {"ok": ok, "ms": max(1, int((time.perf_counter() - started) * 1000))}


def get_module_health() -> List[Dict[str, Any]]:
    settings = get_settings()
    now = _now_iso()
    modules: List[Dict[str, Any]] = []

    # Parser
    chk = _check_import("fitz")
    modules.append({
        "name": "parser",
        "displayName": "Document Parser (PyMuPDF)",
        "status": "healthy" if chk["ok"] else "offline",
        "latencyMs": chk["ms"],
        "modelLoaded": chk["ok"],
        "lastCheck": now,
    })

    # Validator: phân biệt 5 nguồn lõi vs nguồn CORE tùy chọn (cần API key riêng)
    core_enabled = [
        bool(settings.ENABLE_CROSSREF),
        bool(settings.ENABLE_OPENALEX),
        bool(settings.ENABLE_SEMANTIC_SCHOLAR),
        bool(settings.ENABLE_VN_LOCAL),
        bool(settings.ENABLE_DOAJ),
    ]
    optional_core_active = bool(settings.ENABLE_CORE and (settings.CORE_API_KEY or "").strip())
    n_core_enabled = sum(1 for e in core_enabled if e)
    n_enabled = n_core_enabled + (1 if optional_core_active else 0)
    total_sources = len(core_enabled) + 1
    chk = _check_import("backend.app.modules.validator.verification_service")
    if not chk["ok"] or n_enabled == 0:
        v_status = "offline"
    elif n_core_enabled < len(core_enabled):
        v_status = "degraded"
    else:
        v_status = "healthy"
    modules.append({
        "name": "validator",
        "displayName": f"Symbolic Academic Validator ({n_enabled}/{total_sources} sources enabled)",
        "status": v_status,
        "latencyMs": chk["ms"],
        "modelLoaded": chk["ok"] and n_enabled > 0,
        "lastCheck": now,
    })

    # Neuro checker: trạng thái model thật (không kích hoạt load)
    emb_loaded = False
    ml_emb_loaded = False
    nli_loaded = False
    ml_nli_loaded = False
    nli_enabled = bool(settings.NLI_ENABLED)
    ml_nli_enabled = bool(settings.MULTILINGUAL_NLI_ENABLED)
    try:
        from backend.app.modules.neuro_checker.embedder import TextEmbedder
        inst = TextEmbedder._instance
        emb_loaded = bool(inst is not None and getattr(inst, "_model", None) is not None)
        ml_emb_loaded = bool(inst is not None and getattr(inst, "_multilingual_model", None) is not None)
    except Exception:
        pass
    try:
        from backend.app.modules.neuro_checker.nli_checker import NLIChecker
        inst = NLIChecker._instance
        nli_loaded = bool(inst is not None and getattr(inst, "_model", None) is not None)
        ml_nli_loaded = bool(inst is not None and getattr(inst, "_multilingual_model", None) is not None)
    except Exception:
        pass
    if emb_loaded and (nli_loaded or not nli_enabled):
        n_status = "healthy"
    elif emb_loaded or ml_emb_loaded or nli_loaded or ml_nli_loaded:
        n_status = "degraded"
    else:
        n_status = "degraded"  # lazy-load: chưa tải model (sẽ tải ở lần phân tích đầu)
    nli_label = "NLI loaded" if nli_loaded else ("NLI disabled" if not nli_enabled else "NLI not loaded")
    if ml_nli_enabled:
        nli_label += ", mNLI loaded" if ml_nli_loaded else ", mNLI standby"
    emb_label = "Embedder loaded" if emb_loaded else "Embedder not loaded"
    if ml_emb_loaded:
        emb_label += "+mSBERT"
    modules.append({
        "name": "neuro_checker",
        "displayName": f"Neuro Claim Checker ({emb_label}, {nli_label})",
        "status": n_status,
        "latencyMs": None,
        "modelLoaded": emb_loaded or ml_emb_loaded,
        "lastCheck": now,
    })

    # Decision engine
    chk = _check_import("backend.app.modules.decision_engine.score_calculator")
    modules.append({
        "name": "decision_engine",
        "displayName": "Decision Engine & Evidence Fusion",
        "status": "healthy" if chk["ok"] else "offline",
        "latencyMs": chk["ms"],
        "modelLoaded": chk["ok"],
        "lastCheck": now,
    })
    return modules


def _get_vn_local_health(settings: Any) -> Dict[str, Any]:
    """Check health and record count of local SQLite FTS5 Vietnamese scholarly index."""
    now = _now_iso()
    base_display = "Vietnamese Local OAI-PMH Index (VJOL)"
    if not getattr(settings, "ENABLE_VN_LOCAL", True):
        return {
            "name": "vjol_local",
            "displayName": f"{base_display} (disabled)",
            "status": "offline",
            "cacheSize": 0,
            "lastPing": now,
            "responseTimeMs": None,
        }

    started = time.perf_counter()
    db_path = settings.vn_index_db_path
    if not db_path.exists():
        return {
            "name": "vjol_local",
            "displayName": f"{base_display} (empty index)",
            "status": "degraded",
            "cacheSize": 0,
            "lastPing": now,
            "responseTimeMs": 0,
        }

    try:
        from backend.app.db.vn_index_store import VNIndexStore

        count = VNIndexStore(db_path).count_records()
        ms = max(1, int((time.perf_counter() - started) * 1000))
        if count > 0:
            return {
                "name": "vjol_local",
                "displayName": base_display,
                "status": "healthy",
                "cacheSize": int(count),
                "lastPing": now,
                "responseTimeMs": ms,
            }
        return {
            "name": "vjol_local",
            "displayName": f"{base_display} (empty index)",
            "status": "degraded",
            "cacheSize": 0,
            "lastPing": now,
            "responseTimeMs": ms,
        }
    except Exception as exc:
        logger.warning("Cannot read VN local index health: %s", exc)
        return {
            "name": "vjol_local",
            "displayName": f"{base_display} (error)",
            "status": "offline",
            "cacheSize": 0,
            "lastPing": now,
            "responseTimeMs": None,
        }


def get_external_source_health(ping: bool = True) -> List[Dict[str, Any]]:
    settings = get_settings()
    cache_by_source: Dict[str, int] = {}
    try:
        cache_by_source = CacheManager().stats().get("by_source", {})
    except Exception as e:
        logger.warning("Cannot read cache stats: %s", e)

    urls: Dict[str, str] = {
        name: url
        for name, _d, flag, _k, url in _SOURCES
        if getattr(settings, flag, True)
    }
    headers_by_name: Dict[str, Dict[str, str]] = {}
    core_enabled = bool(getattr(settings, "ENABLE_CORE", True))
    core_key = (getattr(settings, "CORE_API_KEY", "") or "").strip()
    if core_enabled and core_key:
        urls["core"] = _CORE_PROBE_URL
        headers_by_name["core"] = {"Authorization": f"Bearer {core_key}"}

    pings = _ping_sources(urls, headers_by_name) if (ping and urls) else {}

    items: List[Dict[str, Any]] = [_get_vn_local_health(settings)]
    for name, display, flag, cache_key, _url in _SOURCES:
        enabled = bool(getattr(settings, flag, True))
        p: Optional[Dict[str, Any]] = pings.get(name)
        if not enabled:
            status, ms, at = "offline", None, _now_iso()
            display = f"{display} (disabled)"
        elif p is None:
            status, ms, at = "degraded", None, _now_iso()
        else:
            status, ms, at = p["status"], p["ms"], p["at"]
        items.append({
            "name": name,
            "displayName": display,
            "status": status,
            "cacheSize": int(cache_by_source.get(cache_key, 0)),
            "lastPing": at,
            "responseTimeMs": ms,
        })

    # CORE (key-gated)
    core_display = "CORE Scholarly Works API"
    if not core_enabled:
        core_status, core_ms, core_at = "offline", None, _now_iso()
        core_display = f"{core_display} (disabled)"
    elif not core_key:
        core_status, core_ms, core_at = "offline", None, _now_iso()
        core_display = f"{core_display} (API key not set)"
    elif "core" in pings:
        p = pings["core"]
        core_status, core_ms, core_at = p["status"], p["ms"], p["at"]
    else:
        core_status, core_ms, core_at = "degraded", None, _now_iso()
    items.append({
        "name": "core",
        "displayName": core_display,
        "status": core_status,
        "cacheSize": int(cache_by_source.get("core", 0)),
        "lastPing": core_at,
        "responseTimeMs": core_ms,
    })

    return items
