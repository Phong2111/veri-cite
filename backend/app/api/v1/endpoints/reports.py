"""
Reports endpoint — trả chi tiết analysis report cho frontend.
"""

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import get_report_store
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
    """
    store = get_report_store()

    # Direct ID match
    if report_id in store:
        return store[report_id]

    # Also try matching by documentId (frontend may use either)
    for report in store.values():
        if report.documentId == report_id:
            return report

    raise HTTPException(
        status_code=404,
        detail=f"Report not found: {report_id}. Upload a PDF first to generate a report.",
    )
