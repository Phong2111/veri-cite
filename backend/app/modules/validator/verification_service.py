"""
Verification Service — Orchestrator chính của Tầng 2.

Điều phối tra cứu phân tầng (cascading lookup) qua 3 API sources,
kết hợp SQLite cache và fuzzy matching để xác minh sự tồn tại
của mỗi reference entry.

Logic phân tầng:
1. Check cache
2. DOI lookup (ưu tiên): CrossRef → Semantic Scholar → OpenAlex
3. Title+Author lookup (fallback): CrossRef → S2 → OpenAlex
4. Fuzzy match metadata → phân loại Type 1 / Type 2
"""

import time
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import (
    APISource,
    ErrorType,
    LookupType,
    MatchLevel,
    VerificationStatus,
)
from backend.app.core.logging import get_logger
from backend.app.core.text_utils import is_vietnamese_text
from backend.app.db.session import CacheManager
from backend.app.modules.validator.base import (
    AcademicAPIClient,
    ExternalPaperRecord,
    LookupAttempt,
)
from backend.app.modules.validator.core_client import COREClient
from backend.app.modules.validator.crossref_client import CrossRefClient
from backend.app.modules.validator.doaj_client import DOAJClient
from backend.app.modules.validator.fuzzy_matcher import (
    FuzzyMatcher,
    MetadataComparisonResult,
)
from backend.app.modules.validator.openalex_client import OpenAlexClient
from backend.app.modules.validator.semantic_scholar import SemanticScholarClient
from backend.app.modules.validator.vn_local_client import VNLocalClient
from backend.app.schemas.citation import ReferenceEntry

logger = get_logger(__name__)


# ─── Result Models ────────────────────────────────────────────────────────────


class VerificationResult(BaseModel):
    """Kết quả xác minh cho một reference entry (output của Tầng 2)."""

    ref_id: str = Field(..., description="ID của reference")
    status: VerificationStatus = Field(
        ..., description="Trạng thái xác minh"
    )
    error_type: Optional[ErrorType] = Field(
        default=None, description="Loại lỗi (nếu có)"
    )
    matched_record: Optional[ExternalPaperRecord] = Field(
        default=None, description="Paper tìm được từ API"
    )
    metadata_comparison: Optional[MetadataComparisonResult] = Field(
        default=None, description="Chi tiết so khớp metadata"
    )
    sources_checked: List[APISource] = Field(
        default_factory=list, description="Các API đã tra cứu"
    )
    abstract_text: Optional[str] = Field(
        default=None,
        description="Abstract text — input cho Tầng 3 Neuro Checker",
    )
    lookup_details: List[LookupAttempt] = Field(
        default_factory=list, description="Log chi tiết từng lần tra cứu"
    )
    confidence: float = Field(
        default=0.0, description="Độ tin cậy tổng thể (0.0 – 1.0)"
    )


# ─── Verification Service ────────────────────────────────────────────────────


class VerificationService:
    """
    Orchestrator chính cho Tầng 2 — Existence & Link Validator.

    Sử dụng:
        service = VerificationService()
        result = service.verify_reference(reference_entry)
        if result.status == VerificationStatus.VERIFIED:
            # Chuyển sang Tầng 3 với result.abstract_text
            ...
    """

    def __init__(
        self,
        settings: Optional[Settings] = None,
        cache_manager: Optional[CacheManager] = None,
        crossref: Optional[CrossRefClient] = None,
        semantic_scholar: Optional[SemanticScholarClient] = None,
        openalex: Optional[OpenAlexClient] = None,
        fuzzy_matcher: Optional[FuzzyMatcher] = None,
        vn_local: Optional[VNLocalClient] = None,
        doaj: Optional[DOAJClient] = None,
        core: Optional[COREClient] = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._cache = cache_manager or CacheManager(self._settings)
        self._fuzzy = fuzzy_matcher or FuzzyMatcher(self._settings)

        # Khởi tạo API & local index clients
        self._crossref = crossref or CrossRefClient(self._settings)
        self._semantic_scholar = semantic_scholar or SemanticScholarClient(self._settings)
        self._openalex = openalex or OpenAlexClient(self._settings)
        self._vn_local = vn_local or VNLocalClient(self._settings, fuzzy_matcher=self._fuzzy)
        self._doaj = doaj or DOAJClient(self._settings)
        self._core = core or COREClient(self._settings)

        self._clients_by_source: Dict[APISource, AcademicAPIClient] = {}
        self._clients: List[AcademicAPIClient] = []
        self._rebuild_active_clients()

    def _rebuild_active_clients(self) -> None:
        """Build active clients registry honoring feature flags and API key presence."""
        active: Dict[APISource, AcademicAPIClient] = {}
        if getattr(self._settings, "ENABLE_VN_LOCAL", True):
            active[APISource.VJOL_LOCAL] = self._vn_local
        if getattr(self._settings, "ENABLE_CROSSREF", True):
            active[APISource.CROSSREF] = self._crossref
        if getattr(self._settings, "ENABLE_OPENALEX", True):
            active[APISource.OPENALEX] = self._openalex
        if getattr(self._settings, "ENABLE_DOAJ", True):
            active[APISource.DOAJ] = self._doaj
        core_enabled = getattr(self._settings, "ENABLE_CORE", True)
        core_ready = getattr(self._core, "is_configured", True)
        if core_enabled and core_ready:
            active[APISource.CORE] = self._core
        if getattr(self._settings, "ENABLE_SEMANTIC_SCHOLAR", True):
            active[APISource.SEMANTIC_SCHOLAR] = self._semantic_scholar

        self._clients_by_source = active
        self._clients = list(active.values())

        logger.info(
            "VerificationService active clients (%d): %s",
            len(self._clients),
            [s.value for s in active.keys()],
        )

    def reconfigure(self) -> None:
        """Re-apply live settings across all Tier 2 clients without recreating service."""
        for client in (
            self._crossref,
            self._semantic_scholar,
            self._openalex,
            self._vn_local,
            self._doaj,
            self._core,
        ):
            fn = getattr(client, "reconfigure", None)
            if callable(fn):
                fn()
        self._rebuild_active_clients()

    def _get_ordered_clients(
        self,
        *,
        is_doi: bool,
        is_vietnamese: bool,
    ) -> List[AcademicAPIClient]:
        """Return enabled Tier 2 providers ordered by language + DOI strategy."""
        if is_doi:
            order = (
                APISource.VJOL_LOCAL,
                APISource.CROSSREF,
                APISource.OPENALEX,
                APISource.DOAJ,
                APISource.CORE,
                APISource.SEMANTIC_SCHOLAR,
            )
        elif is_vietnamese:
            order = (
                APISource.VJOL_LOCAL,
                APISource.OPENALEX,
                APISource.CROSSREF,
                APISource.DOAJ,
                APISource.CORE,
                APISource.SEMANTIC_SCHOLAR,
            )
        else:
            order = (
                APISource.CROSSREF,
                APISource.OPENALEX,
                APISource.SEMANTIC_SCHOLAR,
                APISource.VJOL_LOCAL,
                APISource.DOAJ,
                APISource.CORE,
            )
        return [
            self._clients_by_source[src]
            for src in order
            if src in self._clients_by_source
        ]

    # ─── Cache Integration ────────────────────────────────────────────

    def _check_cache(
        self, source: str, lookup_type: str, query: str
    ) -> Optional[Dict[str, Any]]:
        """Kiểm tra cache cho một lookup cụ thể."""
        try:
            return self._cache.get(source, lookup_type, query)
        except Exception as exc:
            logger.warning("Cache read error: %s", exc)
            return None

    def _save_to_cache(
        self,
        source: str,
        lookup_type: str,
        query: str,
        record: Optional[ExternalPaperRecord],
    ) -> None:
        """Lưu kết quả vào cache kèm thông tin provenance/audit."""
        try:
            data = record.model_dump(exclude={"raw_response"}) if record else None
            external_id = (
                (record.external_id or record.doi) if record else None
            )
            fields_retrieved = (
                [k for k, v in data.items() if v is not None]
                if data else []
            )
            has_abstract = bool(record and record.abstract)

            self._cache.set(
                api_source=source,
                lookup_type=lookup_type,
                query=query,
                response_data=data,
                found=record is not None,
                external_id=external_id,
                fields_retrieved=fields_retrieved,
                has_abstract=has_abstract,
            )
        except Exception as exc:
            logger.warning("Cache write error: %s", exc)

    # ─── Single Lookup ────────────────────────────────────────────────

    def _lookup_by_doi(
        self,
        doi: str,
        lookup_details: List[LookupAttempt],
        sources_checked: List[APISource],
        ordered_clients: Optional[List[AcademicAPIClient]] = None,
    ) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu DOI qua các nguồn đang bật theo thứ tự ưu tiên.

        Dừng ngay khi tìm thấy ở một nguồn.
        """
        for client in (ordered_clients if ordered_clients is not None else self._clients):
            source = client.source_name
            sources_checked.append(source)
            use_cache = source != APISource.VJOL_LOCAL

            # Check cache trước (bỏ qua api_cache đối với index SQLite local để luôn cập nhật tức thì)
            cached = self._check_cache(source.value, LookupType.DOI.value, doi) if use_cache else None
            if cached is not None:
                attempt = LookupAttempt(
                    source=source,
                    lookup_type=LookupType.DOI.value,
                    query=doi,
                    success=cached["found"],
                    cached=True,
                )
                lookup_details.append(attempt)

                if cached["found"] and cached["data"]:
                    return ExternalPaperRecord(**cached["data"])
                continue  # Cache hit nhưng not found → thử nguồn khác

            # Gọi API / local store thật
            start = time.monotonic()
            try:
                record = client.search_by_doi(doi)
                elapsed = (time.monotonic() - start) * 1000
                raw_err = getattr(client, "last_error", None)
                err_msg = raw_err if isinstance(raw_err, str) and raw_err else None

                attempt = LookupAttempt(
                    source=source,
                    lookup_type=LookupType.DOI.value,
                    query=doi,
                    success=record is not None,
                    cached=False,
                    response_time_ms=elapsed,
                    error_message=err_msg,
                )
                lookup_details.append(attempt)

                if use_cache and (record is not None or err_msg is None):
                    self._save_to_cache(source.value, LookupType.DOI.value, doi, record)

                if record is not None:
                    return record

            except Exception as exc:
                attempt = LookupAttempt(
                    source=source,
                    lookup_type=LookupType.DOI.value,
                    query=doi,
                    success=False,
                    cached=False,
                    error_message=str(exc),
                )
                lookup_details.append(attempt)
                logger.error("DOI lookup error at %s: %s", source.value, exc)

        return None

    def _lookup_by_title_author(
        self,
        title: str,
        authors: List[str],
        lookup_details: List[LookupAttempt],
        sources_checked: List[APISource],
        ordered_clients: Optional[List[AcademicAPIClient]] = None,
    ) -> Optional[ExternalPaperRecord]:
        """
        Tra cứu theo Title + Author qua các nguồn đang bật theo định tuyến ngôn ngữ.

        Dừng ngay khi tìm thấy bản ghi khớp ngưỡng tiêu đề.
        """
        query_key = f"{title.strip().lower()}||{'|'.join(a.lower() for a in authors[:3])}"
        best_candidate: Optional[ExternalPaperRecord] = None
        best_title_score: float = -1.0

        for client in (ordered_clients if ordered_clients is not None else self._clients):
            source = client.source_name
            use_cache = source != APISource.VJOL_LOCAL

            if source not in sources_checked:
                sources_checked.append(source)

            # Check cache
            cached = (
                self._check_cache(source.value, LookupType.TITLE_AUTHOR.value, query_key)
                if use_cache
                else None
            )
            if cached is not None:
                attempt = LookupAttempt(
                    source=source,
                    lookup_type=LookupType.TITLE_AUTHOR.value,
                    query=title[:80],
                    success=cached["found"],
                    cached=True,
                )
                lookup_details.append(attempt)

                if cached["found"] and cached["data"]:
                    cand = ExternalPaperRecord(**cached["data"])
                    tm = self._fuzzy.compare_titles(title, cand.title)
                    if tm.is_match:
                        return cand
                    if tm.score > best_title_score:
                        best_title_score = tm.score
                        best_candidate = cand
                continue

            # Gọi API thật
            start = time.monotonic()
            try:
                record = client.search_by_title_author(title, authors)
                elapsed = (time.monotonic() - start) * 1000
                raw_err = getattr(client, "last_error", None)
                err_msg = raw_err if isinstance(raw_err, str) and raw_err else None

                attempt = LookupAttempt(
                    source=source,
                    lookup_type=LookupType.TITLE_AUTHOR.value,
                    query=title[:80],
                    success=record is not None,
                    cached=False,
                    response_time_ms=elapsed,
                    error_message=err_msg,
                )
                lookup_details.append(attempt)

                if use_cache and (record is not None or err_msg is None):
                    self._save_to_cache(
                        source.value, LookupType.TITLE_AUTHOR.value, query_key, record
                    )

                if record is not None:
                    tm = self._fuzzy.compare_titles(title, record.title)
                    if tm.is_match:
                        logger.info(
                            "Title lookup match at %s: '%s' (score=%.2f)",
                            source.value,
                            record.title[:60],
                            tm.score,
                        )
                        return record

                    # Nếu không khớp hoàn toàn, lưu candidate tốt nhất và thử tiếp client khác
                    logger.debug(
                        "Title lookup at %s returned '%s' with low score %.2f, trying other sources",
                        source.value,
                        record.title[:60],
                        tm.score,
                    )
                    if tm.score > best_title_score:
                        best_title_score = tm.score
                        best_candidate = record

            except Exception as exc:
                attempt = LookupAttempt(
                    source=source,
                    lookup_type=LookupType.TITLE_AUTHOR.value,
                    query=title[:80],
                    success=False,
                    cached=False,
                    error_message=str(exc),
                )
                lookup_details.append(attempt)
                logger.error("Title lookup error at %s: %s", source.value, exc)

        return best_candidate

    # ─── Classification Logic ─────────────────────────────────────────

    def _classify_result(
        self,
        ref: ReferenceEntry,
        record: Optional[ExternalPaperRecord],
        lookup_details: List[LookupAttempt],
        sources_checked: List[APISource],
    ) -> VerificationResult:
        """
        Phân loại kết quả tra cứu:

        - Không tìm thấy + có API errors → UNVERIFIED (lỗi hệ thống)
        - Không tìm thấy + tất cả APIs clean → UNVERIFIED (chưa đủ bằng chứng)
        - Tìm thấy + metadata khớp hoàn toàn → VERIFIED (chuyển Tầng 3)
        - Tìm thấy + metadata lệch → TYPE_2_METADATA
        - Không đủ dữ liệu để tra cứu → UNVERIFIABLE

        Lưu ý: HALLUCINATED chỉ được kết luận bởi Decision Engine
        khi có đủ positive evidence, KHÔNG phải tại đây.
        """
        if record is None:
            # Phân tích lookup_details để xác định nguyên nhân
            had_api_errors = any(
                (not att.success and att.error_message and not att.cached)
                for att in lookup_details
            )
            total_lookups = len([a for a in lookup_details if not a.cached])
            successful_lookups = len([a for a in lookup_details if a.success and not a.cached])

            if had_api_errors or total_lookups == 0:
                # Có lỗi API (429, timeout, network error, v.v.) hoặc
                # không có lookup nào thực sự được thực hiện
                # → KHÔNG THỂ kết luận source là bịa đặt
                logger.warning(
                    "ref_id=%s: lookup failed with API errors or no lookups performed "
                    "(total=%d, errors=%s) → UNVERIFIED",
                    ref.ref_id, total_lookups, had_api_errors,
                )
                return VerificationResult(
                    ref_id=ref.ref_id,
                    status=VerificationStatus.UNVERIFIED,
                    error_type=None,
                    matched_record=None,
                    metadata_comparison=None,
                    sources_checked=sources_checked,
                    abstract_text=None,
                    lookup_details=lookup_details,
                    confidence=0.0,
                )
            else:
                # Tất cả APIs trả về clean NOT_FOUND (200 nhưng không tìm thấy)
                # → Có thể do provider coverage hạn chế, hoặc source thật sự
                # không tồn tại. Đặt UNVERIFIED, để Decision Engine quyết định.
                logger.info(
                    "ref_id=%s: not found across %d sources (no API errors) → UNVERIFIED",
                    ref.ref_id, len(sources_checked),
                )
                return VerificationResult(
                    ref_id=ref.ref_id,
                    status=VerificationStatus.UNVERIFIED,
                    error_type=None,
                    matched_record=None,
                    metadata_comparison=None,
                    sources_checked=sources_checked,
                    abstract_text=None,
                    lookup_details=lookup_details,
                    confidence=0.3,
                )

        # Tìm thấy → fuzzy match metadata
        comparison = self._fuzzy.compare_metadata(
            local_title=ref.title or "",
            local_authors=ref.authors or [],
            local_year=ref.year,
            external_title=record.title,
            external_authors=record.authors,
            external_year=record.year,
        )

        if comparison.match_level == MatchLevel.FULL_MATCH:
            # Metadata khớp hoàn toàn → VERIFIED (sơ bộ, chờ Tầng 3 confirm)
            return VerificationResult(
                ref_id=ref.ref_id,
                status=VerificationStatus.VERIFIED,
                error_type=None,
                matched_record=record,
                metadata_comparison=comparison,
                sources_checked=sources_checked,
                abstract_text=record.abstract,
                lookup_details=lookup_details,
                confidence=comparison.overall_score,
            )

        if comparison.match_level == MatchLevel.PARTIAL_MATCH:
            # Title khớp nhưng metadata khác bị lệch → Type 2
            return VerificationResult(
                ref_id=ref.ref_id,
                status=VerificationStatus.METADATA_MISMATCH,
                error_type=ErrorType.TYPE_2_METADATA,
                matched_record=record,
                metadata_comparison=comparison,
                sources_checked=sources_checked,
                abstract_text=record.abstract,
                lookup_details=lookup_details,
                confidence=comparison.overall_score,
            )

        if comparison.match_level == MatchLevel.WEAK_MATCH:
            # Title khớp yếu → nghi ngờ, cần xem xét thêm
            return VerificationResult(
                ref_id=ref.ref_id,
                status=VerificationStatus.SUSPICIOUS,
                error_type=ErrorType.TYPE_2_METADATA,
                matched_record=record,
                metadata_comparison=comparison,
                sources_checked=sources_checked,
                abstract_text=record.abstract,
                lookup_details=lookup_details,
                confidence=comparison.overall_score,
            )

        # NO_MATCH — tìm thấy paper nhưng không phải paper đúng
        # → coi như chưa xác minh được (candidate sai),
        # KHÔNG đủ bằng chứng để kết luận HALLUCINATED
        return VerificationResult(
            ref_id=ref.ref_id,
            status=VerificationStatus.UNVERIFIED,
            error_type=None,
            matched_record=None,
            metadata_comparison=comparison,
            sources_checked=sources_checked,
            abstract_text=None,
            lookup_details=lookup_details,
            confidence=0.2,
        )

    def _enrich_abstract(
        self,
        record: ExternalPaperRecord,
        ref: ReferenceEntry,
        lookup_details: List[LookupAttempt],
        sources_checked: List[APISource],
    ) -> None:
        """Fetch abstract from secondary providers (OpenAlex / S2 / DOAJ / CORE) when primary record lacks one."""
        if record.abstract and record.abstract.strip():
            return

        enrich_order = (
            APISource.OPENALEX,
            APISource.SEMANTIC_SCHOLAR,
            APISource.VJOL_LOCAL,
            APISource.DOAJ,
            APISource.CORE,
        )
        candidates = [
            self._clients_by_source[src]
            for src in enrich_order
            if src in self._clients_by_source and src != record.source
        ]

        doi_to_query = (ref.doi or record.doi or "").strip()
        title_to_query = (ref.title or record.title or "").strip()
        authors_to_query = ref.authors or record.authors or []

        for client in candidates:
            source = client.source_name
            if source not in sources_checked:
                sources_checked.append(source)
            use_cache = source != APISource.VJOL_LOCAL
            sec_record: Optional[ExternalPaperRecord] = None

            try:
                if doi_to_query:
                    cached = (
                        self._check_cache(source.value, LookupType.DOI.value, doi_to_query)
                        if use_cache
                        else None
                    )
                    if cached is not None and cached["found"] and cached["data"]:
                        sec_record = ExternalPaperRecord(**cached["data"])
                    elif cached is None:
                        sec_record = client.search_by_doi(doi_to_query)
                        raw_err = getattr(client, "last_error", None)
                        err_msg = raw_err if isinstance(raw_err, str) and raw_err else None
                        if use_cache and (sec_record is not None or err_msg is None):
                            self._save_to_cache(
                                source.value, LookupType.DOI.value, doi_to_query, sec_record
                            )

                if (not sec_record or not sec_record.abstract) and len(title_to_query) >= 5:
                    query_key = f"{title_to_query.lower()}||{'|'.join(a.lower() for a in authors_to_query[:3])}"
                    cached = (
                        self._check_cache(source.value, LookupType.TITLE_AUTHOR.value, query_key)
                        if use_cache
                        else None
                    )
                    if cached is not None and cached["found"] and cached["data"]:
                        sec_record = ExternalPaperRecord(**cached["data"])
                    elif cached is None:
                        sec_record = client.search_by_title_author(title_to_query, authors_to_query)
                        raw_err = getattr(client, "last_error", None)
                        err_msg = raw_err if isinstance(raw_err, str) and raw_err else None
                        if use_cache and (sec_record is not None or err_msg is None):
                            self._save_to_cache(
                                source.value, LookupType.TITLE_AUTHOR.value, query_key, sec_record
                            )

                if sec_record and sec_record.abstract and sec_record.abstract.strip():
                    if not record.title or self._fuzzy.compare_titles(record.title, sec_record.title).is_match:
                        record.abstract = sec_record.abstract.strip()
                        logger.info(
                            "Abstract enriched for ref_id=%s from %s (len=%d)",
                            ref.ref_id,
                            source.value,
                            len(record.abstract),
                        )
                        if record.source != APISource.VJOL_LOCAL:
                            if doi_to_query:
                                self._save_to_cache(
                                    record.source.value, LookupType.DOI.value, doi_to_query, record
                                )
                            if len(title_to_query) >= 5:
                                primary_key = f"{title_to_query.lower()}||{'|'.join(a.lower() for a in authors_to_query[:3])}"
                                self._save_to_cache(
                                    record.source.value, LookupType.TITLE_AUTHOR.value, primary_key, record
                                )
                        break
            except Exception as exc:
                logger.debug("Abstract enrichment failed at %s: %s", source.value, exc)

    # ─── Public Interface ─────────────────────────────────────────────

    def verify_reference(self, ref: ReferenceEntry) -> VerificationResult:
        """
        Xác minh một reference entry theo logic phân tầng:

        1. Kiểm tra reference có đủ dữ liệu để tra cứu không
        2. Nếu có DOI → ưu tiên DOI lookup
        3. Nếu không có DOI hoặc DOI failed → fallback Title+Author
        4. Fuzzy match metadata → phân loại kết quả

        Args:
            ref: ReferenceEntry từ Tầng 1 (parser).

        Returns:
            VerificationResult chứa status, matched record, và abstract.
        """
        logger.info(
            "Verifying ref_id=%s | title='%s' | doi=%s",
            ref.ref_id,
            (ref.title or "N/A")[:60],
            ref.doi or "N/A",
        )

        lookup_details: List[LookupAttempt] = []
        sources_checked: List[APISource] = []

        # Kiểm tra dữ liệu đầu vào
        has_doi = bool(ref.doi and ref.doi.strip())
        has_title = bool(ref.title and len(ref.title.strip()) >= 5)

        if not has_doi and not has_title:
            logger.warning("ref_id=%s: không đủ dữ liệu để tra cứu", ref.ref_id)
            return VerificationResult(
                ref_id=ref.ref_id,
                status=VerificationStatus.UNVERIFIABLE,
                error_type=None,
                sources_checked=[],
                lookup_details=[],
                confidence=0.0,
            )

        record: Optional[ExternalPaperRecord] = None
        is_vn = is_vietnamese_text(
            " ".join(
                filter(
                    None,
                    [ref.title or "", ref.raw_text or "", " ".join(ref.authors or [])],
                )
            )
        )

        # Bước 1: DOI lookup (nếu có)
        if has_doi:
            doi_clients = self._get_ordered_clients(is_doi=True, is_vietnamese=is_vn)
            record = self._lookup_by_doi(
                ref.doi, lookup_details, sources_checked, ordered_clients=doi_clients  # type: ignore
            )

        # Bước 2: Title+Author fallback theo định tuyến ngôn ngữ
        if record is None and has_title:
            title_clients = self._get_ordered_clients(is_doi=False, is_vietnamese=is_vn)
            record = self._lookup_by_title_author(
                ref.title,  # type: ignore
                ref.authors or [],
                lookup_details,
                sources_checked,
                ordered_clients=title_clients,
            )

        # Bước 2b: Abstract enrichment nếu nguồn chính không trả về abstract (CrossRef thường thiếu abstract)
        if record is not None and not (record.abstract and record.abstract.strip()):
            self._enrich_abstract(record, ref, lookup_details, sources_checked)

        # Bước 3: Phân loại kết quả
        result = self._classify_result(ref, record, lookup_details, sources_checked)

        logger.info(
            "Verification done: ref_id=%s | status=%s | error=%s | sources=%s",
            result.ref_id,
            result.status.value,
            result.error_type.value if result.error_type else "None",
            [s.value for s in result.sources_checked],
        )

        return result

    def verify_all_references(
        self, refs: List[ReferenceEntry]
    ) -> List[VerificationResult]:
        """
        Batch verify danh sách references.

        Xử lý tuần tự để tuân thủ rate limit.
        Mỗi reference được tra cứu theo thứ tự ưu tiên.

        Args:
            refs: Danh sách ReferenceEntry từ Tầng 1.

        Returns:
            Danh sách VerificationResult tương ứng.
        """
        logger.info("Batch verifying %d references", len(refs))
        results: List[VerificationResult] = []

        for i, ref in enumerate(refs, 1):
            logger.info("── Processing %d/%d ──", i, len(refs))
            result = self.verify_reference(ref)
            results.append(result)

        # Thống kê kết quả
        status_counts: Dict[str, int] = {}
        for r in results:
            status_counts[r.status.value] = status_counts.get(r.status.value, 0) + 1

        logger.info(
            "Batch verification complete: %s",
            " | ".join(f"{k}={v}" for k, v in status_counts.items()),
        )

        return results
