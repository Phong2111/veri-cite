"""
Reports endpoint — trả chi tiết analysis report cho frontend.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from backend.app.api.deps import get_current_user, get_document_store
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
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Retrieve the full citation verification report for a previously analyzed document.

    The report contains:
    - Overall integrity score and status counts
    - Per-citation forensic details (existence, metadata, semantic similarity, NLI)
    - Decision engine explanations and recommendations

    Backed by SQLite — survives backend restarts.
    """
    store = get_document_store()
    report = store.get_report(report_id)

    if report is not None:
        return report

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
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Generate and download a publication-quality PDF audit report for the given report ID.
    Supports 'summary' mode (default) and 'full' audit trail mode.
    """
    store = get_document_store()
    report = store.get_report(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail=f"Report not found: {report_id}. Upload a PDF first to generate a report.",
        )

    export_mode = mode.lower() if mode else "summary"
    pdf_bytes = generate_report_pdf(report, mode=export_mode)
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


