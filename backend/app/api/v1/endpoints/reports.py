"""
Reports endpoint — trả chi tiết analysis report cho frontend.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from backend.app.api.deps import get_current_user, get_document_store
from backend.app.modules.decision_engine.explainability import localize_report
from backend.app.schemas.api_response import AnalysisReportResponse, UserResponse
from backend.app.services.pdf_report_generator import generate_report_pdf

router = APIRouter()


@router.get(
    "/reports/{report_id}",
    response_model=AnalysisReportResponse,
    summary="Get detailed analysis report by ID",
    tags=["Reports"],
)
async def get_analysis_report(
    report_id: str,
    lang: Optional[str] = Query(
        None,
        pattern="^(vi|en)$",
        description="Optional display language ('vi' or 'en') to localize XAI explanations on the fly",
    ),
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Retrieve the full citation verification report for a previously analyzed document.

    The report contains:
    - Overall integrity score and status counts
    - Per-citation forensic details (existence, metadata, semantic similarity, NLI)
    - Decision engine explanations and recommendations (localized when ?lang=vi|en is passed)

    Backed by SQLite — survives backend restarts.
    """
    store = get_document_store()
    report = store.get_report(report_id)

    if report is not None:
        return localize_report(report, lang=lang) if lang else report

    raise HTTPException(
        status_code=404,
        detail=f"Report not found: {report_id}. Upload a PDF first to generate a report.",
    )


@router.get(
    "/reports/{report_id}/export-pdf",
    summary="Export analysis report as PDF document",
    tags=["Reports"],
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "Returns the generated verification report as a PDF binary attachment.",
        },
        404: {"description": "Report not found"},
    },
)
async def export_analysis_report_pdf(
    report_id: str,
    mode: str = Query(
        "summary",
        pattern="^(summary|full)$",
        description="PDF export mode: 'summary' (executive overview + top flagged items) or 'full' (complete audit trail of all citations)",
    ),
    lang: str = Query(
        "vi",
        pattern="^(vi|en)$",
        description="Output PDF language: 'vi' (Vietnamese) or 'en' (English)",
    ),
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Generate and download a publication-quality PDF audit report for the given report ID.
    Supports 'summary' mode (default) and 'full' audit trail mode in Vietnamese or English.
    """
    store = get_document_store()
    report = store.get_report(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail=f"Report not found: {report_id}. Upload a PDF first to generate a report.",
        )

    export_mode = mode.lower() if mode else "summary"
    export_lang = "en" if (lang or "").lower() == "en" else "vi"
    localized = localize_report(report, lang=export_lang)
    pdf_bytes = generate_report_pdf(localized, mode=export_mode, lang=export_lang)
    safe_filename = (
        report.filename.rsplit(".", 1)[0]
        if report.filename
        else f"report_{report_id}"
    )
    safe_filename = "".join(
        c for c in safe_filename if c.isalnum() or c in ("-", "_", " ")
    ).strip()
    mode_suffix = "Summary" if export_mode == "summary" else "FullAudit"
    download_name = f"VeriCite_{safe_filename or 'Audit_Report'}_{mode_suffix}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{download_name}"',
            "Cache-Control": "no-cache",
        },
    )


