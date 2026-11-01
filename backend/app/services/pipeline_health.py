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
]

_ping_lock = threading.Lock()
_ping_cache: Dict[str, Dict[str, Any]] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _probe(url: str) -> Dict[str, Any]:
    started = time.perf_counter()
    req = urllib.request.Request(url, headers={"User-Agent": "VeriCite-HealthCheck/1.0"})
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


def _ping_sources(urls: Dict[str, str]) -> Dict[str, Dict[str, Any]]:
    """Ping song song các nguồn cần kiểm tra; dùng cache TTL."""
    now = time.monotonic()
    results: Dict[str, Dict[str, Any]] = {}
    stale: Dict[str, str] = {}
    with _ping_lock:
        for name, url in urls.items():
            cached = _ping_cache.get(name)
            if cached and now - cached["ts"] < PING_TTL_SECONDS:
                results[name] = cached["data"]
            else:
                stale[name] = url
    if stale:
        with ThreadPoolExecutor(max_workers=len(stale)) as pool:
            futures = {n: pool.submit(_probe, u) for n, u in stale.items()}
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

    # Validator: số nguồn đang bật
    enabled = [
        settings.ENABLE_CROSSREF,
        settings.ENABLE_OPENALEX,
        settings.ENABLE_SEMANTIC_SCHOLAR,
    ]
    n_enabled = sum(1 for e in enabled if e)
    chk = _check_import("backend.app.modules.validator.verification_service")
    if not chk["ok"] or n_enabled == 0:
        v_status = "offline"
    elif n_enabled < len(enabled):
        v_status = "degraded"
    else:
        v_status = "healthy"
    modules.append({
        "name": "validator",
        "displayName": f"Symbolic Academic Validator ({n_enabled}/{len(enabled)} sources enabled)",
        "status": v_status,
        "latencyMs": chk["ms"],
        "modelLoaded": chk["ok"] and n_enabled > 0,
        "lastCheck": now,
    })

    # Neuro checker: trạng thái model thật (không kích hoạt load)
    emb_loaded = False
    nli_loaded = False
    nli_enabled = bool(settings.NLI_ENABLED)
    try:
        from backend.app.modules.neuro_checker.embedder import TextEmbedder
        inst = TextEmbedder._instance
        emb_loaded = bool(inst is not None and getattr(inst, "_model", None) is not None)
    except Exception:
        pass
    try:
        from backend.app.modules.neuro_checker.nli_checker import NLIChecker
        inst = NLIChecker._instance
        nli_loaded = bool(inst is not None and getattr(inst, "_model", None) is not None)
    except Exception:
        pass
    if emb_loaded and (nli_loaded or not nli_enabled):
        n_status = "healthy"
    elif emb_loaded or nli_loaded:
        n_status = "degraded"
    else:
        n_status = "degraded"  # lazy-load: chưa tải model (sẽ tải ở lần phân tích đầu)
    nli_label = "NLI loaded" if nli_loaded else ("NLI disabled" if not nli_enabled else "NLI not loaded")
    emb_label = "Embedder loaded" if emb_loaded else "Embedder not loaded"
    modules.append({
        "name": "neuro_checker",
        "displayName": f"Neuro Claim Checker ({emb_label}, {nli_label})",
        "status": n_status,
        "latencyMs": None,
        "modelLoaded": emb_loaded,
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


def get_external_source_health(ping: bool = True) -> List[Dict[str, Any]]:
    settings = get_settings()
    cache_by_source: Dict[str, int] = {}
    try:
        cache_by_source = CacheManager().stats().get("by_source", {})
    except Exception as e:
        logger.warning("Cannot read cache stats: %s", e)

    urls = {
        name: url
        for name, _d, flag, _k, url in _SOURCES
        if getattr(settings, flag, True)
    }
    pings = _ping_sources(urls) if (ping and urls) else {}

    items: List[Dict[str, Any]] = []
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
    return items
