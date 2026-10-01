"""
Upload endpoint — nhận file PDF, chạy pipeline VeriCite, trả report.

Returns the full AnalysisReportResponse so the frontend can navigate
directly to the report without an extra round-trip.
"""

import logging
import traceback
from typing import Any, Dict

from fastapi import APIRouter, File, Request, UploadFile, HTTPException

from backend.app.api.deps import (
    get_document_store,
    get_pipeline_service,
    transform_report_to_response,
)
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    DocumentListItem,
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Hard ceiling — never load more than this into RAM from a single upload.
_MAX_UPLOAD_BYTES: int = 50 * 1024 * 1024  # 50 MB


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
        from backend.app.core.config import get_settings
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
    "/documents/upload",
    response_model=AnalysisReportResponse,
    summary="Upload PDF essay and run citation verification pipeline",
    tags=["Documents"],
)
async def upload_and_analyze(request: Request, file: UploadFile = File(...)):
    """
    Upload a student essay PDF and run the full Neuro-Symbolic verification pipeline.

    Upload protection order (BUG-010 full fix):
    1. Filename / extension check  — no I/O cost
    2. Content-Length header check — reject oversized file BEFORE reading
    3. Capped stream-read (MAX+1)  — hard RAM ceiling even without Content-Length
    4. Empty-file check
    5. PDF magic-bytes (%PDF-)     — reject fake PDFs
    6. Run pipeline

    Returns the full AnalysisReportResponse (matching frontend AnalysisReport type),
    so the caller can navigate directly to /reports/{id} with the full data.
    """
    # ── Step 1: Filename / extension ────────────────────────────────────────
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail=f"Only PDF files are supported. Got: {file.filename}",
        )

    # ── Step 2: Content-Length header check (zero RAM cost) ─────────────────
    # Clients that send Content-Length let us reject before reading a single byte.
    raw_cl = request.headers.get("content-length")
    if raw_cl is not None:
        try:
            declared_size = int(raw_cl)
        except ValueError:
            declared_size = None

        if declared_size is not None and declared_size > _MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail=(
                    f"File too large: declared {declared_size / (1024 * 1024):.1f} MB. "
                    f"Maximum allowed is {_MAX_UPLOAD_BYTES // (1024 * 1024)} MB."
                ),
            )

    # ── Step 3: Capped stream-read (RAM ceiling) ─────────────────────────────
    # Read at most MAX+1 bytes so we can distinguish "exactly MAX" from "over MAX"
    # without loading the entire oversized file into RAM.
    try:
        pdf_bytes = await file.read(_MAX_UPLOAD_BYTES + 1)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {e}")

    if len(pdf_bytes) > _MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=(
                f"File too large: exceeds {_MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit. "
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

    # ── Human-readable size string ───────────────────────────────────────────
    size_mb = len(pdf_bytes) / (1024 * 1024)
    file_size_str = f"{size_mb:.1f} MB" if size_mb >= 1.0 else f"{len(pdf_bytes) / 1024:.0f} KB"

    # ── Step 6: Run pipeline ─────────────────────────────────────────────────
    try:
        pipeline = get_pipeline_service()
        doc_report = pipeline.process_pdf_bytes(
            pdf_bytes=pdf_bytes,
            filename=file.filename,
            run_neuro_checker=True,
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
    doc_store.save_document(doc_item)
    doc_store.save_report(report_resp)

    logger.info(
        "Analysis completed: %s | Score: %d | Citations: %d",
        file.filename,
        report_resp.integrityScore,
        report_resp.totalCitations,
    )

    return report_resp
