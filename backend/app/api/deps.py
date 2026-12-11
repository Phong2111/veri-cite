"""
Dependency injection cho FastAPI endpoints.

- DocumentPipelineService singleton (tránh load lại model ML mỗi request)
- DocumentStore singleton (SQLite-backed, bền vững qua restart)
- Settings dependency
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Optional

from fastapi import Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.core.config import Settings, get_settings
from backend.app.core.security import decode_access_token
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    CitationResponse,
    DocumentListItem,
    SearchAttemptResponse,
    SettingsResponse,
    UserResponse,
)
from backend.app.schemas.report import (
    CitationVerificationReport,
    DocumentVerificationReport,
)


# ─── DocumentStore (SQLite-backed) ─────────────────────────────────────────

def get_document_store():
    """Lazy-init singleton DocumentStore (SQLite persistence)."""
    from backend.app.db.document_store import DocumentStore
    return DocumentStore()


# ─── Auth Dependency (JWT Authentication) ───────────────────────────────────

security_scheme = HTTPBearer(auto_error=False)

_DEMO_USER = UserResponse(
    id="user-001",
    name="Vo Hoang Phong",
    email="phong.vo@university.edu",
    avatar="https://ui-avatars.com/api/?name=Vo+Hoang+Phong&background=2563eb&color=fff&size=128",
    role="lecturer",
    department="Faculty of Information Technology",
)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    token_query: Optional[str] = Query(None, alias="token"),
) -> UserResponse:
    """
    Xác thực JWT token (từ header Authorization Bearer hoặc query param ?token=)
    và trả về UserResponse của người dùng hiện tại.

    - Hỗ trợ cả Authorization Header và Query Param (?token=) cho browser EventSource (SSE).
    - Có token hợp lệ: giải mã JWT claims, tra cứu trong SQLite UserStore.
    - Token sai hoặc hết hạn: HTTP 401 Unauthorized.
    - Không có token:
        + Nếu settings.AUTH_REQUIRED == True: HTTP 401 Unauthorized.
        + Nếu settings.AUTH_REQUIRED == False: fallback _DEMO_USER (backward compatibility).
    """
    settings = get_settings()

    token: Optional[str] = None
    if credentials and credentials.scheme.lower() == "bearer":
        token = credentials.credentials
    elif token_query:
        token = token_query

    if token:
        payload = decode_access_token(token, settings=settings)
        if not payload or "sub" not in payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        store = get_document_store()
        user_id = payload.get("sub")
        user = store.get_user_by_id(user_id)
        if not user:
            email = payload.get("email")
            if email:
                user = store.get_user_by_email(email)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User associated with token not found",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if getattr(user, "status", "active") == "locked":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is locked. Please contact administrator.",
            )

        return user.to_response(access_token=token)

    if settings.AUTH_REQUIRED:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated: Bearer token required (or ?token= query parameter)",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return _DEMO_USER


async def get_current_admin_user(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """
    Ensure that the authenticated user has administrative privileges (role == 'admin').
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required to access this resource",
        )
    return current_user


# ─── Settings (SQLite-backed per-user preferences) ─────────────────────────


def get_user_settings_response(user_id: Optional[str]) -> SettingsResponse:
    """Return effective SQLite-backed preferences for a user plus system policy context."""
    from backend.app.services.notification_service import smtp_configured

    uid = user_id or _DEMO_USER.id
    data = get_document_store().get_user_settings(uid)
    return SettingsResponse(**data, smtpConfigured=smtp_configured())


def build_analysis_preferences(user_id: Optional[str]):
    """
    Build per-request AnalysisPreferences containing only fields explicitly customized by the user.
    Returns None when the user inherits all system defaults so Admin's live configuration applies.
    """
    from backend.app.services.pipeline_service import AnalysisPreferences

    uid = user_id or _DEMO_USER.id
    cfg = get_document_store().get_user_settings(uid)
    custom_style = cfg["citationStyle"] if cfg.get("isCustomCitationStyle") else None
    custom_threshold = (
        float(cfg["similarityThreshold"]) if cfg.get("isCustomSimilarityThreshold") else None
    )
    if custom_style is None and custom_threshold is None:
        return None
    return AnalysisPreferences(
        citation_style=custom_style,
        similarity_threshold=custom_threshold,
    )


def get_mutable_settings() -> SettingsResponse:
    """Backward-compatible helper delegating to SQLite-backed demo user settings."""
    return get_user_settings_response(_DEMO_USER.id)


def set_mutable_settings(new: SettingsResponse) -> None:
    """Backward-compatible helper persisting demo user settings to SQLite."""
    get_document_store().update_user_settings(
        _DEMO_USER.id,
        {
            "citationStyle": new.citationStyle,
            "similarityThreshold": new.similarityThreshold,
            "notifyOnComplete": new.notifyOnComplete,
            "emailNotification": new.emailNotification,
        },
    )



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
    if "4" in raw or "GHOST" in raw or "ORPHAN" in raw:
        return "TYPE_4"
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

        # Author presentation fields (first author only, with fallback)
        raw_authors = ref.authors or []
        primary_author = (
            getattr(cit_report, "primary_author", None)
            or (raw_authors[0].strip() if (raw_authors and raw_authors[0] and raw_authors[0].strip()) else None)
        )
        display_author = (
            getattr(cit_report, "display_author", None)
            or primary_author
            or "Unknown Author"
        )
        matched_authors = cit_report.matched_paper_authors or []
        matched_primary_author = (
            matched_authors[0].strip() if (matched_authors and matched_authors[0] and matched_authors[0].strip()) else None
        )

        cit_resp = CitationResponse(
            id=f"cit-{report_id}-{idx + 1}",
            ref_id=ref.ref_id or str(idx + 1),
            marker=marker,
            citationText=ref.raw_text or "",
            authors=ref.authors or [],
            primaryAuthor=primary_author,
            displayAuthor=display_author,
            matchedPrimaryAuthor=matched_primary_author,
            matchedAuthors=matched_authors,
            authorMatched=getattr(cit_report, "author_matched", None),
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
            similarityThreshold=cit_report.similarity_threshold,
            similarityHighThreshold=cit_report.similarity_high_threshold,
            nliLabel=cit_report.nli_label,
            nliEntailmentProb=cit_report.nli_entailment_prob,
            nliContradictionProb=cit_report.nli_contradiction_prob,
            contextStatus=cit_report.context_status,
            languageWarning=cit_report.language_warning,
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
