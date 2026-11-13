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
        self._rate_lock = threading.Lock()
        self._headers: Dict[str, str] = {"Accept": "application/json"}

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
                    return resp.json()
                if resp.status_code in (401, 403, 404):
                    if resp.status_code in (401, 403):
                        logger.warning("%s returned %s (%s)", source_label, resp.status_code, url[:80])
                    return None
                if resp.status_code == 429 or resp.status_code >= 500:
                    wait = self._backoff_factor * (2 ** (attempt - 1))
                    retry_after = resp.headers.get("Retry-After")
                    if retry_after and retry_after.isdigit():
                        wait = min(float(retry_after), 15.0)
                    logger.warning(
                        "%s status=%s attempt=%d/%d retry=%.1fs",
                        source_label, resp.status_code, attempt, self._max_retries, wait,
                    )
                    if attempt < self._max_retries:
                        time.sleep(wait)
                        continue
                    return None
                logger.warning("%s unexpected status=%s", source_label, resp.status_code)
                return None
            except (requests.Timeout, requests.ConnectionError) as exc:
                logger.warning("%s request error attempt=%d/%d: %s", source_label, attempt, self._max_retries, exc)
                if attempt < self._max_retries:
                    time.sleep(self._backoff_factor * attempt)
            except requests.RequestException as exc:
                logger.error("%s fatal request error: %s", source_label, exc)
                return None
        return None
