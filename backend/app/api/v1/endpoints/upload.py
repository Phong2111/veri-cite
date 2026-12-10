"""
Upload endpoint — nhận file PDF, chạy pipeline VeriCite, trả report.

Returns the full AnalysisReportResponse so the frontend can navigate
directly to the report without an extra round-trip.
"""

import logging
import traceback
from typing import Any, Dict, Tuple, Union

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import JSONResponse

from backend.app.api.deps import (
    build_analysis_preferences,
    get_current_user,
    get_document_store,
    get_pipeline_service,
    transform_report_to_response,
)
from backend.app.core.config import get_settings
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    DocumentListItem,
    UserResponse,
)
from backend.app.services.job_manager import get_job_manager

logger = logging.getLogger(__name__)
router = APIRouter()

# Hard ceiling — never load more than this into RAM from a single upload.
_MAX_UPLOAD_BYTES: int = 50 * 1024 * 1024  # 50 MB (fallback when settings are unavailable)


def _load_upload_policy() -> Tuple[int, Tuple[str, ...]]:
    """Read the admin-configured upload policy (size limit, allowed extensions)."""
    try:
        policy = get_document_store().get_system_settings().get("uploadPolicy", {})
        max_bytes = int(policy.get("maxFileSizeMB", 50)) * 1024 * 1024
        formats = tuple(str(f).lower() for f in policy.get("allowedFormats", [".pdf"]) if f)
        return max(1, max_bytes), formats or (".pdf",)
    except Exception:
        return _MAX_UPLOAD_BYTES, (".pdf",)


async def _validate_and_read_pdf(request: Request, file: UploadFile) -> Tuple[bytes, str]:
    """Validate upload parameters (BUG-010 protection) and read PDF bytes with size ceiling."""
    max_bytes, _allowed = _load_upload_policy()

    # ── Step 1: Filename / extension ────────────────────────────────────────
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Only PDF is parseable by the pipeline, regardless of admin policy.
    if not file.filename.lower().endswith(".pdf") or ".pdf" not in _allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Only PDF files are supported. Got: {file.filename}",
        )

    # ── Step 2: Content-Length header check (zero RAM cost) ─────────────────
    raw_cl = request.headers.get("content-length")
    if raw_cl is not None:
        try:
            declared_size = int(raw_cl)
        except ValueError:
            declared_size = None

        if declared_size is not None and declared_size > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=(
                    f"File too large: declared {declared_size / (1024 * 1024):.1f} MB. "
                    f"Maximum allowed is {max_bytes // (1024 * 1024)} MB."
                ),
            )

    # ── Step 3: Capped stream-read (RAM ceiling) ─────────────────────────────
    try:
        pdf_bytes = await file.read(max_bytes + 1)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {e}")

    if len(pdf_bytes) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=(
                f"File too large: exceeds {max_bytes // (1024 * 1024)} MB limit. "
                "Please upload a smaller PDF."
            ),
        )

    # ── Step 4: Empty file ───────────────────────────────────────────────────
    if len(pdf_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    # ── Step 5: PDF magic-bytes (%PDF-) ─────────────────────────────────────
    if pdf_bytes[:5] != b"%PDF-":
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid file: not a valid PDF (missing %PDF- header). "
                "Please upload a genuine PDF file."
            ),
        )

    size_mb = len(pdf_bytes) / (1024 * 1024)
    file_size_str = f"{size_mb:.1f} MB" if size_mb >= 1.0 else f"{len(pdf_bytes) / 1024:.0f} KB"
    return pdf_bytes, file_size_str


@router.get(
    "/health/pipeline",
    summary="Diagnose pipeline component health",
    tags=["System"],
)
async def pipeline_health() -> Dict[str, Any]:
    """
    Kiểm tra từng thành phần của pipeline:
    - PyMuPDF (pdf_extractor)
    - SQLite cache
    - sentence-transformers model
    - NLI model
    """
    status: Dict[str, Any] = {}

    # 1. PyMuPDF
    try:
        import pymupdf  # noqa
        status["pymupdf"] = {"ok": True, "version": pymupdf.__version__}
    except Exception as e:
        status["pymupdf"] = {"ok": False, "error": str(e)}

    # 2. SQLite cache
    try:
        from backend.app.db.session import CacheManager
        cache = CacheManager()
        stats = cache.stats()
        status["sqlite_cache"] = {"ok": True, "stats": stats}
    except Exception as e:
        status["sqlite_cache"] = {"ok": False, "error": str(e), "trace": traceback.format_exc()}

    # 3. Sentence-Transformers Embedder
    try:
        from backend.app.modules.neuro_checker.embedder import TextEmbedder
        embedder = TextEmbedder()
        vec = embedder.encode("test sentence", normalize=True)
        status["embedder"] = {"ok": True, "dim": int(vec.shape[0])}
    except Exception as e:
        status["embedder"] = {"ok": False, "error": str(e), "trace": traceback.format_exc()}

    # 4. NLI Checker
    try:
        settings = get_settings()
        if settings.NLI_ENABLED:
            from backend.app.modules.neuro_checker.nli_checker import NLIChecker
            nli = NLIChecker()
            result = nli.check_entailment("The sky is blue.", "It is a clear day.")
            status["nli"] = {"ok": True, "label": result.label}
        else:
            status["nli"] = {"ok": True, "note": "disabled in config"}
    except Exception as e:
        status["nli"] = {"ok": False, "error": str(e), "trace": traceback.format_exc()}

    overall_ok = all(v.get("ok", False) for v in status.values())
    return {"overall": "healthy" if overall_ok else "degraded", "components": status}


@router.post(
    "/documents/upload-async",
    status_code=202,
    summary="Upload PDF essay and start asynchronous analysis job with progress tracking",
    tags=["Documents"],
)
async def upload_and_analyze_async(
    request: Request,
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Tải lên tệp PDF và khởi tạo tác vụ phân tích bất đồng bộ.
    Trả về ngay HTTP 202 cùng job_id, stream_url (SSE), và poll_url.
    """
    pdf_bytes, file_size_str = await _validate_and_read_pdf(request, file)
    job_mgr = get_job_manager()
    job = job_mgr.create_job(
        filename=file.filename,
        file_size_str=file_size_str,
        user_id=current_user.id,
    )
    job_mgr.start_analysis_job(
        job_id=job.job_id,
        pdf_bytes=pdf_bytes,
        filename=file.filename,
        file_size_str=file_size_str,
        user_id=current_user.id,
    )
    return {
        "job_id": job.job_id,
        "filename": job.filename,
        "status": job.status,
        "step": job.step,
        "progress": job.progress,
        "message": job.message,
        "poll_url": f"/api/v1/jobs/{job.job_id}",
        "stream_url": f"/api/v1/jobs/{job.job_id}/events",
    }


@router.post(
    "/documents/upload",
    summary="Upload PDF essay and run citation verification pipeline",
    tags=["Documents"],
)
async def upload_and_analyze(
    request: Request,
    file: UploadFile = File(...),
    async_mode: bool = Query(default=False, description="If True, returns 202 Accepted with job_id"),
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Upload a student essay PDF and run the full Neuro-Symbolic verification pipeline.

    - Nếu async_mode=True: Trả về HTTP 202 với job_id (phục vụ SSE/Polling).
    - Nếu async_mode=False (mặc định): Chờ pipeline hoàn thành và trả về AnalysisReportResponse đầy đủ.
    """
    pdf_bytes, file_size_str = await _validate_and_read_pdf(request, file)

    if async_mode:
        job_mgr = get_job_manager()
        job = job_mgr.create_job(
            filename=file.filename,
            file_size_str=file_size_str,
            user_id=current_user.id,
        )
        job_mgr.start_analysis_job(
            job_id=job.job_id,
            pdf_bytes=pdf_bytes,
            filename=file.filename,
            file_size_str=file_size_str,
            user_id=current_user.id,
        )
        return JSONResponse(
            status_code=202,
            content={
                "job_id": job.job_id,
                "filename": job.filename,
                "status": job.status,
                "step": job.step,
                "progress": job.progress,
                "message": job.message,
                "poll_url": f"/api/v1/jobs/{job.job_id}",
                "stream_url": f"/api/v1/jobs/{job.job_id}/events",
            },
        )

    # ── Human-readable size string ───────────────────────────────────────────
    size_mb = len(pdf_bytes) / (1024 * 1024)
    file_size_str = f"{size_mb:.1f} MB" if size_mb >= 1.0 else f"{len(pdf_bytes) / 1024:.0f} KB"

    # ── Step 6: Run pipeline ─────────────────────────────────────────────────
    try:
        pipeline = get_pipeline_service()
        preferences = build_analysis_preferences(current_user.id)
        doc_report = pipeline.process_pdf_bytes(
            pdf_bytes=pdf_bytes,
            filename=file.filename,
            run_neuro_checker=True,
            preferences=preferences,
        )
    except Exception as e:
        tb = traceback.format_exc()
        logger.error(
            "Pipeline error for %s:\n  Type: %s\n  Message: %s\n  Traceback:\n%s",
            file.filename,
            type(e).__name__,
            str(e),
            tb,
        )
        raise HTTPException(
            status_code=500,
            detail={
                "error": type(e).__name__,
                "message": str(e),
                "hint": "Check /health/pipeline for component diagnostics",
            },
        )

    # ── Transform & persist ──────────────────────────────────────────────────
    report_resp = transform_report_to_response(
        doc_report=doc_report,
        filename=file.filename,
        file_size_str=file_size_str,
    )

    doc_item = DocumentListItem(
        id=report_resp.id,
        filename=report_resp.filename,
        fileSize=file_size_str,
        uploadDate=report_resp.uploadDate,
        status="COMPLETED",
        totalCitations=report_resp.totalCitations,
        verified=report_resp.verified,
        suspicious=report_resp.suspicious,
        hallucinated=report_resp.hallucinated,
        integrityScore=report_resp.integrityScore,
    )

    doc_store = get_document_store()
    doc_store.save_document(doc_item, user_id=current_user.id)
    doc_store.save_report(report_resp)
    doc_store.log_audit(
        action="UPLOAD_DOCUMENT",
        user_id=current_user.id,
        user_name=current_user.name,
        target_type="DOCUMENT",
        target_id=doc_item.id,
        target_label=doc_item.filename,
        detail=f"Uploaded and analyzed {doc_item.filename} ({doc_item.fileSize}). Integrity: {doc_item.integrityScore}%",
        ip=request.client.host if request.client else "127.0.0.1",
    )

    try:
        from backend.app.services.notification_service import notify_job_outcome

        notify_job_outcome(
            current_user.id,
            file.filename,
            True,
            document_id=report_resp.id,
            integrity_score=report_resp.integrityScore,
        )
    except Exception as notify_exc:  # pragma: no cover
        logger.debug("Sync upload notification skipped: %s", notify_exc)

    logger.info(
        "Analysis completed: %s | Score: %d | Citations: %d",
        file.filename,
        report_resp.integrityScore,
        report_resp.totalCitations,
    )

    return report_resp
