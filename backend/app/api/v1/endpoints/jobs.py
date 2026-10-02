"""
Jobs endpoint — Tra cứu tiến độ và truyền sự kiện SSE (Server-Sent Events) cho các job bất đồng bộ.
"""

import logging
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from backend.app.api.deps import get_current_user
from backend.app.schemas.api_response import UserResponse
from backend.app.services.job_manager import get_job_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get(
    "/{job_id}",
    summary="Get current status and progress of an analysis job (Polling)",
    response_model=Dict[str, Any],
)
async def get_job_status(
    job_id: str,
    current_user: UserResponse = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Truy vấn trạng thái tiến độ của tác vụ phân tích PDF (Polling API).

    Trả về:
    - job_id: mã định danh job
    - status: pending | processing | completed | failed
    - step: extract | verify | compare | report
    - progress: 0..100
    - message: mô tả tiến độ hiện tại
    - result: AnalysisReportResponse (khi status = completed)
    - error: thông điệp lỗi (khi status = failed)
    """
    manager = get_job_manager()
    job = manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")
    return job.to_dict()


@router.get(
    "/{job_id}/events",
    summary="Stream real-time progress events via Server-Sent Events (SSE)",
)
async def stream_job_events(
    job_id: str,
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Stream tiến độ phân tích thời gian thực qua Server-Sent Events (SSE - W3C Standard).

    Client có thể lắng nghe bằng `new EventSource('/api/v1/jobs/{job_id}/events')`.
    Các event phát ra dạng:
    data: {"job_id": "...", "status": "processing", "step": "verify", "progress": 45, "message": "..."}\n\n
    """
    manager = get_job_manager()
    job = manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")

    return StreamingResponse(
        manager.event_generator(job_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
