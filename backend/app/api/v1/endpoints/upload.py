"""
Upload endpoint — nhận file PDF, chạy pipeline VeriCite, trả report.

Returns the full AnalysisReportResponse so the frontend can navigate
directly to the report without an extra round-trip.
"""

import logging
import traceback

from fastapi import APIRouter, File, UploadFile, HTTPException

from backend.app.api.deps import (
    get_document_list,
    get_pipeline_service,
    get_report_store,
    transform_report_to_response,
)
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    DocumentListItem,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/documents/upload",
    response_model=AnalysisReportResponse,
    summary="Upload PDF essay and run citation verification pipeline",
    tags=["Documents"],
)
async def upload_and_analyze(file: UploadFile = File(...)):
    """
    Upload a student essay PDF and run the full Neuro-Symbolic verification pipeline.

    Steps:
    1. Extract text & references (Tầng 1 — Symbolic Parser)
    2. Verify source existence across academic databases (Tầng 2 — Existence Validator)
    3. Compute semantic similarity & NLI (Tầng 3 — Neuro Checker)
    4. Decision Engine → generate verification report

    Returns the full AnalysisReportResponse (matching frontend AnalysisReport type),
    so the caller can navigate directly to /reports/{id} with the full data.
    """
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail=f"Only PDF files are supported. Got: {file.filename}",
        )

    # Read PDF bytes
    try:
        pdf_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {e}")

    if len(pdf_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    # Compute file size string
    size_mb = len(pdf_bytes) / (1024 * 1024)
    if size_mb >= 1.0:
        file_size_str = f"{size_mb:.1f} MB"
    else:
        file_size_str = f"{len(pdf_bytes) / 1024:.0f} KB"

    # Run pipeline
    try:
        pipeline = get_pipeline_service()
        doc_report = pipeline.process_pdf_bytes(
            pdf_bytes=pdf_bytes,
            filename=file.filename,
            run_neuro_checker=True,
        )
    except Exception as e:
        logger.error("Pipeline error for %s: %s\n%s", file.filename, e, traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Analysis pipeline failed: {str(e)}",
        )

    # Transform to frontend-compatible full report format
    report_resp = transform_report_to_response(
        doc_report=doc_report,
        filename=file.filename,
        file_size_str=file_size_str,
    )

    # Store in memory for later retrieval via GET /reports/{id}
    store = get_report_store()
    store[report_resp.id] = report_resp

    # Add summary entry to document list
    doc_list = get_document_list()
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
    doc_list.insert(0, doc_item)

    logger.info(
        "Analysis completed: %s | Score: %d | Citations: %d",
        file.filename,
        report_resp.integrityScore,
        report_resp.totalCitations,
    )

    # Return the FULL report so frontend receives AnalysisReport shape
    return report_resp
