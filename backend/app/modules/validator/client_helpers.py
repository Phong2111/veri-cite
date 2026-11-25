"""Shared query normalization, surname extraction, and HTTP/retry helpers for Tier 2 clients."""

from __future__ import annotations

import re
import threading
import time
from typing import Any, Dict, Iterable, Optional, Set, Tuple, TypeVar

import requests

from backend.app.core.logging import get_logger
from backend.app.core.text_utils import fold_diacritics, has_vietnamese_diacritics

logger = get_logger(__name__)

_T = TypeVar("_T")

# Guardrails against unbounded HTTP 429 Retry-After headers (e.g. OpenAlex daily quota reset ~56,000s)
MAX_RETRY_AFTER_WAIT_SECONDS: float = 5.0
QUOTA_ABORT_THRESHOLD_SECONDS: float = 30.0
QUOTA_COOLDOWN_SECONDS: float = 60.0


def parse_retry_after_seconds(raw_value: Optional[str]) -> Optional[float]:
    """Parse numeric HTTP Retry-After header (seconds); return None if missing/non-numeric."""
    if not raw_value:
        return None
    try:
        val = float(str(raw_value).strip())
        return val if val >= 0 else None
    except ValueError:
        return None

_COMMON_STOPWORDS = frozenset({
    # English
    "a", "an", "the", "of", "and", "in", "for", "to", "on", "with", "is", "at", "by",
    # Light Vietnamese connectors (never strip content nouns/verbs)
    "va", "cua", "trong", "cho", "ve", "voi", "cac", "nhung", "mot", "tai",
})

# Common Vietnamese family surnames (folded ASCII) for unaccented surname-first detection
_VN_SURNAMES_FOLDED = frozenset({
    "nguyen", "tran", "le", "pham", "hoang", "huynh", "phan", "vu", "vo",
    "dang", "bui", "do", "ho", "ngo", "duong", "ly", "truong", "dinh",
    "doan", "mai", "dao", "ha", "ta", "trinh", "luu", "luong", "to", "ton",
    "cao", "thai", "vuong", "phung", "quach", "chau", "mach", "ung", "lam",
})


def quick_normalize_tokens(text: str) -> Set[str]:
    """Fold diacritics and tokenize title into normalized matching tokens."""
    if not text:
        return set()
    folded = fold_diacritics(text).lower()
    cleaned = re.sub(r"[^\w\s]", " ", folded)
    tokens = set(cleaned.split())
    stripped = tokens - _COMMON_STOPWORDS
    return stripped if stripped else tokens


def token_overlap_score(set_a: Set[str], set_b: Set[str]) -> float:
    """Jaccard similarity between two normalized token sets."""
    if not set_a or not set_b:
        return 0.0
    union = set_a | set_b
    return len(set_a & set_b) / len(union) if union else 0.0


def extract_search_surname(author: str) -> str:
    """Extract the most discriminating family surname for external API author filters.

    Fixes surname-first Vietnamese names ("Lê Hoàng Minh" -> "Lê") while keeping
    Western names ("Ashish Vaswani" -> "Vaswani") and comma format ("Vaswani, A." -> "Vaswani").
    """
    if not author or not author.strip():
        return ""
    cleaned = re.sub(
        r"\b(et\s+al\.?|and\s+others|và\s+cs\.?|và\s+cộng\s+sự)\b",
        "",
        author,
        flags=re.IGNORECASE,
    ).strip()
    if "," in cleaned:
        surname = re.sub(r"[^\w\s]", " ", cleaned.split(",", 1)[0]).strip()
        return surname.split()[-1] if surname else ""

    raw_words = re.sub(r"[^\w\s]", " ", cleaned).strip().split()
    if not raw_words:
        return ""
    if len(raw_words) == 1:
        return raw_words[0]

    first_folded = fold_diacritics(raw_words[0]).lower()
    if (
        (has_vietnamese_diacritics(cleaned) or first_folded in _VN_SURNAMES_FOLDED)
        and len(raw_words[0]) >= 2
        and "." not in author.split()[0]
    ):
        # Vietnamese order: Family Middle Given ("Lê Hoàng Minh" -> "Lê")
        return raw_words[0]

    # Default Western order: Given ... Family ("Ashish Vaswani" -> "Vaswani")
    return raw_words[-1]


def pick_best_record_candidate(
    query_title: str,
    records: Iterable[_T],
    title_getter: Any,
) -> Tuple[Optional[_T], float]:
    """Select candidate record with highest normalized token overlap."""
    query_norm = quick_normalize_tokens(query_title)
    best_record: Optional[_T] = None
    best_score = -1.0
    for rec in records:
        cand_title = title_getter(rec) or ""
        score = token_overlap_score(query_norm, quick_normalize_tokens(cand_title))
        if score > best_score:
            best_score = score
            best_record = rec
    return best_record, best_score


class RateLimitedJsonClient:
    """Reusable rate-limited JSON GET helper using ``requests`` for Tier 2 clients."""

    def __init__(
        self,
        *,
        rate_limit: float,
        timeout: int = 15,
        max_retries: int = 3,
        backoff_factor: float = 1.0,
    ) -> None:
        self._rate_limit = rate_limit
        self._timeout = timeout
        self._max_retries = max_retries
        self._backoff_factor = backoff_factor
        self._last_request_time: float = 0.0
        self._cooldown_until: float = 0.0
        self._rate_lock = threading.Lock()
        self._headers: Dict[str, str] = {"Accept": "application/json"}
        self.last_error: Optional[str] = None

    def _reset_cooldown(self) -> None:
        with self._rate_lock:
            self._cooldown_until = 0.0

    def _wait_for_rate_limit(self) -> None:
        if self._rate_limit <= 0:
            return
        min_interval = 1.0 / self._rate_limit
        with self._rate_lock:
            elapsed = time.monotonic() - self._last_request_time
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            self._last_request_time = time.monotonic()

    def _request_json(
        self,
        url: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        source_label: str = "API",
    ) -> Optional[Dict[str, Any]]:
        self.last_error = None
        now = time.monotonic()
        if now < self._cooldown_until:
            remaining = self._cooldown_until - now
            self.last_error = f"{source_label} HTTP 429 quota cooldown ({remaining:.0f}s remaining)"
            return None

        last_err: Optional[str] = None
        for attempt in range(1, self._max_retries + 1):
            self._wait_for_rate_limit()
            try:
                resp = requests.get(
                    url,
                    headers=self._headers,
                    params=params,
                    timeout=self._timeout,
                )
                if resp.status_code == 200:
                    self.last_error = None
                    return resp.json()
                if resp.status_code == 404:
                    self.last_error = None
                    return None
                if resp.status_code in (401, 403):
                    self.last_error = f"{source_label} HTTP {resp.status_code}"
                    logger.warning("%s returned %s (%s)", source_label, resp.status_code, url[:80])
                    return None
                if resp.status_code == 429:
                    retry_after = parse_retry_after_seconds(resp.headers.get("Retry-After"))
                    if retry_after is not None and retry_after > QUOTA_ABORT_THRESHOLD_SECONDS:
                        cooldown = min(retry_after, QUOTA_COOLDOWN_SECONDS)
                        with self._rate_lock:
                            self._cooldown_until = time.monotonic() + cooldown
                        self.last_error = (
                            f"{source_label} HTTP 429 quota exhausted (Retry-After={retry_after:.0f}s)"
                        )
                        logger.warning(
                            "%s quota exhausted (Retry-After=%.0fs); failing fast and cooling down %.0fs",
                            source_label, retry_after, cooldown,
                        )
                        return None
                    last_err = f"{source_label} HTTP 429 rate limited"
                    wait = (
                        min(max(retry_after, 1.0), MAX_RETRY_AFTER_WAIT_SECONDS)
                        if retry_after is not None
                        else min(self._backoff_factor * (2 ** (attempt - 1)), MAX_RETRY_AFTER_WAIT_SECONDS)
                    )
                    logger.warning(
                        "%s status=429 attempt=%d/%d retry=%.1fs",
                        source_label, attempt, self._max_retries, wait,
                    )
                    if attempt < self._max_retries:
                        time.sleep(wait)
                        continue
                    break
                if resp.status_code >= 500:
                    last_err = f"{source_label} HTTP {resp.status_code}"
                    wait = min(self._backoff_factor * (2 ** (attempt - 1)), MAX_RETRY_AFTER_WAIT_SECONDS)
                    logger.warning(
                        "%s status=%s attempt=%d/%d retry=%.1fs",
                        source_label, resp.status_code, attempt, self._max_retries, wait,
                    )
                    if attempt < self._max_retries:
                        time.sleep(wait)
                        continue
                    break
                self.last_error = f"{source_label} HTTP {resp.status_code}"
                logger.warning("%s unexpected status=%s", source_label, resp.status_code)
                return None
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_err = f"{source_label} request error: {exc}"
                logger.warning("%s request error attempt=%d/%d: %s", source_label, attempt, self._max_retries, exc)
                if attempt < self._max_retries:
                    time.sleep(min(self._backoff_factor * attempt, MAX_RETRY_AFTER_WAIT_SECONDS))
            except requests.RequestException as exc:
                self.last_error = f"{source_label} fatal request error: {exc}"
                logger.error("%s fatal request error: %s", source_label, exc)
                return None

        self.last_error = last_err or f"{source_label} exhausted {self._max_retries} retries"
        return None
