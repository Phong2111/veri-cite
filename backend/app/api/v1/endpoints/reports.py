"""
Reports endpoint — trả chi tiết analysis report cho frontend.
"""

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import get_document_store
from backend.app.schemas.api_response import AnalysisReportResponse

router = APIRouter()


@router.get(
    "/reports/{report_id}",
    response_model=AnalysisReportResponse,
    summary="Get detailed analysis report by ID",
    tags=["Reports"],
)
async def get_analysis_report(report_id: str):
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
