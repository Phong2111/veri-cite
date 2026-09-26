"""
Dependency injection cho FastAPI endpoints.

- DocumentPipelineService singleton (tránh load lại model ML mỗi request)
- In-memory report store (thay DB cho demo/thesis)
- Settings dependency
"""

import uuid
from datetime import datetime, timezone
from functools import lru_cache
from typing import Dict

from backend.app.core.config import Settings, get_settings
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    CitationResponse,
    DocumentListItem,
    SearchAttemptResponse,
    SettingsResponse,
)
from backend.app.schemas.report import (
    CitationVerificationReport,
    DocumentVerificationReport,
)


# ─── In-memory stores (demo/thesis scope) ──────────────────────────────────

# report_id → AnalysisReportResponse
_report_store: Dict[str, AnalysisReportResponse] = {}

# Ordered list for document listing / history
_document_list: list[DocumentListItem] = []

# Settings (mutable, in-memory)
_settings = SettingsResponse()


def get_report_store() -> Dict[str, AnalysisReportResponse]:
    return _report_store


def get_document_list() -> list[DocumentListItem]:
    return _document_list


def get_mutable_settings() -> SettingsResponse:
    return _settings


def set_mutable_settings(new: SettingsResponse):
    global _settings
    _settings = new


# ─── Pipeline service (lazy singleton) ──────────────────────────────────────

_pipeline_service = None


def get_pipeline_service():
    """Lazy-init singleton to avoid loading ML models at import time."""
    global _pipeline_service
    if _pipeline_service is None:
        from backend.app.services.pipeline_service import DocumentPipelineService

        _pipeline_service = DocumentPipelineService()
    return _pipeline_service


# ─── Transform helpers ──────────────────────────────────────────────────────

def _map_status(status_str: str) -> str:
    """Map backend VerificationStatus enum value to frontend CitationStatus string."""
    mapping = {
        "VERIFIED": "VERIFIED",
        "HALLUCINATED": "HALLUCINATED",
        "SUSPICIOUS": "SUSPICIOUS",
        "METADATA_MISMATCH": "METADATA_MISMATCH",
        "UNVERIFIABLE": "UNVERIFIABLE",
        "UNVERIFIED": "UNVERIFIED",
    }
    raw = str(status_str).upper().replace(" ", "_")
    return mapping.get(raw, "UNVERIFIABLE")


def _map_error_type(error_type) -> str | None:
    """Map backend ErrorType enum value to frontend string."""
    if error_type is None:
        return None
    raw = str(error_type).upper()
    if "1" in raw or "FABRICATED" in raw:
        return "TYPE_1"
    if "2" in raw or "METADATA" in raw:
        return "TYPE_2"
    if "3" in raw or "CONTEXT" in raw:
        return "TYPE_3"
    return None


def transform_report_to_response(
    doc_report: DocumentVerificationReport,
    filename: str,
    file_size_str: str,
) -> AnalysisReportResponse:
    """Transform backend DocumentVerificationReport → frontend AnalysisReportResponse."""

    report_id = f"rep-{uuid.uuid4().hex[:12]}"
    now_str = datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M")

    citations: list[CitationResponse] = []
    for idx, cit_report in enumerate(doc_report.citations):
        ref = cit_report.reference

        # Build search attempts for hallucinated citations
        search_attempts = None
        if not cit_report.existence_verified:
            search_attempts = [
                SearchAttemptResponse(source="CrossRef REST API", status="NOT_FOUND"),
                SearchAttemptResponse(source="Semantic Scholar API", status="NOT_FOUND"),
                SearchAttemptResponse(source="OpenAlex API", status="NOT_FOUND"),
            ]
        elif cit_report.api_source:
            search_attempts = [
                SearchAttemptResponse(
                    source=cit_report.api_source,
                    status="FOUND",
                    details=f"Found via {cit_report.api_source}",
                ),
            ]

        # Build claim sentence from in_text_claims
        claim = cit_report.in_text_claims[0] if cit_report.in_text_claims else ""

        # Build citation marker
        marker = f"[{ref.ref_id}]" if ref.ref_id and ref.ref_id.isdigit() else ref.ref_id or f"[{idx + 1}]"

        cit_resp = CitationResponse(
            id=f"cit-{report_id}-{idx + 1}",
            ref_id=ref.ref_id or str(idx + 1),
            marker=marker,
            citationText=ref.raw_text or "",
            authors=ref.authors or [],
            year=ref.year,
            title=ref.title or cit_report.matched_paper_title or "Unknown Title",
            venue=ref.venue,
            doi=ref.doi or cit_report.matched_paper_doi,
            url=ref.url or cit_report.matched_paper_url,
            status=_map_status(str(cit_report.final_status.value) if hasattr(cit_report.final_status, 'value') else str(cit_report.final_status)),
            errorType=_map_error_type(cit_report.final_error_type),
            existenceVerified=cit_report.existence_verified,
            apiSource=cit_report.api_source,
            metadataSimilarity=cit_report.metadata_match_score,
            semanticSimilarity=cit_report.similarity_score,
            nliLabel=cit_report.nli_label,
            confidence=cit_report.confidence,
            explanation=cit_report.explanation or "",
            claimSentence=claim,
            sourceAbstract=cit_report.best_matching_chunk,
            searchAttempts=search_attempts,
            decisionRule=cit_report.rule_id,
        )
        citations.append(cit_resp)

    report_resp = AnalysisReportResponse(
        id=report_id,
        documentId=report_id,
        filename=filename,
        fileSize=file_size_str,
        uploadDate=now_str,
        status="COMPLETED",
        totalCitations=doc_report.total_references,
        verified=doc_report.verified_count,
        suspicious=doc_report.suspicious_count,
        hallucinated=doc_report.hallucinated_count,
        metadataMismatch=doc_report.metadata_mismatch_count,
        unverifiable=doc_report.unverifiable_count,
        unverified=getattr(doc_report, "unverified_count", 0),
        integrityScore=max(0, min(100, round(doc_report.integrity_score))),
        citations=citations,
        createdAt=now_str,
    )
    return report_resp
