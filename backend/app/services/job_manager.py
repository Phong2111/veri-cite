"""
Job Manager — Quản lý tác vụ phân tích bất đồng bộ và streaming tiến độ (SSE / Polling).

Hỗ trợ:
1. Tạo job phân tích (job_id, status: pending/processing/completed/failed)
2. Cập nhật tiến độ 4 tầng thực tế: extract (0-25%) -> verify (25-60%) -> compare (60-85%) -> report (85-100%)
3. Đăng ký nhận sự kiện Server-Sent Events (SSE) theo chuẩn W3C
4. Truy vấn trạng thái qua Polling REST API
5. Tự động persist kết quả phân tích vào DocumentStore khi hoàn tất
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import logging
import threading
from typing import Any, AsyncGenerator, Dict, List, Optional
import uuid

logger = logging.getLogger("vericite.job_manager")


@dataclass
class JobState:
    job_id: str
    filename: str
    status: str  # "pending", "processing", "completed", "failed"
    step: str    # "extract", "verify", "compare", "report"
    progress: int
    message: str
    created_at: str
    updated_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    user_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class JobManager:
    """Thread-safe Asynchronous Job Manager with SSE and Polling support."""

    _instance: Optional["JobManager"] = None
    _lock = threading.Lock()

    def __init__(self, max_workers: int = 4) -> None:
        self._jobs: Dict[str, JobState] = {}
        self._subscribers: Dict[str, List[asyncio.Queue]] = {}
        self._subscriber_loops: Dict[str, List[asyncio.AbstractEventLoop]] = {}
        self._state_lock = threading.Lock()
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="vericite-job")

    @classmethod
    def get_instance(cls) -> "JobManager":
        with cls._lock:
            if cls._instance is None:
                cls._instance = JobManager()
            return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            if cls._instance is not None:
                try:
                    cls._instance._executor.shutdown(wait=False, cancel_futures=True)
                except Exception:
                    pass
                cls._instance = None

    def create_job(
        self, filename: str, file_size_str: str, user_id: Optional[str] = None
    ) -> JobState:
        """Tạo một job mới với trạng thái ban đầu 'pending'."""
        job_id = f"job-{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc).isoformat()
        state = JobState(
            job_id=job_id,
            filename=filename,
            status="pending",
            step="extract",
            progress=0,
            message=f"Received {filename} ({file_size_str}). Analysis queued.",
            created_at=now,
            updated_at=now,
            user_id=user_id,
        )
        with self._state_lock:
            self._jobs[job_id] = state
            self._subscribers[job_id] = []
            self._subscriber_loops[job_id] = []
        logger.info("Job created: %s for file: %s", job_id, filename)
        return state

    def get_job(self, job_id: str) -> Optional[JobState]:
        """Truy xuất trạng thái job hiện tại (phục vụ Polling)."""
        with self._state_lock:
            return self._jobs.get(job_id)

    def list_jobs(self) -> List[JobState]:
        """Liệt kê toàn bộ background jobs hiện có."""
        with self._state_lock:
            return list(self._jobs.values())

    def cancel_job(self, job_id: str) -> bool:
        """Hủy một background job đang chạy."""
        now = datetime.now(timezone.utc).isoformat()
        payload = None
        with self._state_lock:
            state = self._jobs.get(job_id)
            if not state:
                return False
            state.status = "cancelled"
            state.message = "Job cancelled by administrator."
            state.updated_at = now
            state.completed_at = now
            payload = state.to_dict()
        self._broadcast(job_id, payload)
        logger.info("Job %s cancelled by admin", job_id)
        return True

    def update_progress(
        self,
        job_id: str,
        step: str,
        progress: int,
        message: Optional[str] = None,
    ) -> None:
        """Cập nhật tiến độ xử lý và gửi sự kiện đến các client đang kết nối SSE."""
        now = datetime.now(timezone.utc).isoformat()
        payload = None
        with self._state_lock:
            state = self._jobs.get(job_id)
            if not state:
                return
            state.status = "processing"
            state.step = step
            state.progress = max(0, min(100, progress))
            if message:
                state.message = message
            state.updated_at = now
            payload = state.to_dict()

        self._broadcast(job_id, payload)

    def set_completed(self, job_id: str, result: Dict[str, Any]) -> None:
        """Đánh dấu job thành công, lưu kết quả AnalysisReport."""
        now = datetime.now(timezone.utc).isoformat()
        payload = None
        with self._state_lock:
            state = self._jobs.get(job_id)
            if not state:
                return
            state.status = "completed"
            state.step = "report"
            state.progress = 100
            state.message = "Analysis complete."
            state.updated_at = now
            state.completed_at = now
            state.result = result
            payload = state.to_dict()

        logger.info("Job completed: %s", job_id)
        self._broadcast(job_id, payload)

    def set_failed(self, job_id: str, error: str) -> None:
        """Đánh dấu job thất bại với thông tin lỗi."""
        now = datetime.now(timezone.utc).isoformat()
        payload = None
        with self._state_lock:
            state = self._jobs.get(job_id)
            if not state:
                return
            state.status = "failed"
            state.error = error
            state.message = f"Analysis failed: {error}"
            state.updated_at = now
            state.completed_at = now
            payload = state.to_dict()

        logger.error("Job failed: %s | Error: %s", job_id, error)
        self._broadcast(job_id, payload)

    def subscribe(self, job_id: str) -> asyncio.Queue:
        """Đăng ký nhận stream sự kiện SSE cho một job_id."""
        queue: asyncio.Queue = asyncio.Queue()
        loop = None
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            try:
                loop = asyncio.get_event_loop_policy().get_event_loop()
            except Exception:
                loop = None

        with self._state_lock:
            if job_id not in self._subscribers:
                self._subscribers[job_id] = []
                self._subscriber_loops[job_id] = []
            self._subscribers[job_id].append(queue)
            self._subscriber_loops[job_id].append(loop)

        return queue

    def unsubscribe(self, job_id: str, queue: asyncio.Queue) -> None:
        """Hủy đăng ký nhận stream sự kiện."""
        with self._state_lock:
            if job_id in self._subscribers and queue in self._subscribers[job_id]:
                idx = self._subscribers[job_id].index(queue)
                self._subscribers[job_id].pop(idx)
                if idx < len(self._subscriber_loops.get(job_id, [])):
                    self._subscriber_loops[job_id].pop(idx)

    def _broadcast(self, job_id: str, payload: Dict[str, Any]) -> None:
        """Đẩy payload đến tất cả queue subscriber một cách an toàn giữa các luồng."""
        with self._state_lock:
            queues = list(self._subscribers.get(job_id, []))
            loops = list(self._subscriber_loops.get(job_id, []))

        for q, loop in zip(queues, loops):
            try:
                if loop is not None and loop.is_running():
                    loop.call_soon_threadsafe(q.put_nowait, payload)
                else:
                    q.put_nowait(payload)
            except Exception as e:
                logger.debug("Failed to deliver broadcast to queue: %s", e)

    async def event_generator(self, job_id: str) -> AsyncGenerator[str, None]:
        """Tạo stream Server-Sent Events (SSE) theo chuẩn text/event-stream."""
        current = self.get_job(job_id)
        if not current:
            yield f"event: error\ndata: {json.dumps({'error': 'Job not found'})}\n\n"
            return

        # Gửi ngay trạng thái hiện tại khi client vừa kết nối
        yield f"data: {json.dumps(current.to_dict())}\n\n"
        if current.status in ("completed", "failed"):
            return

        queue = self.subscribe(job_id)
        try:
            while True:
                try:
                    data = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield f"data: {json.dumps(data)}\n\n"
                    if data.get("status") in ("completed", "failed"):
                        break
                except asyncio.TimeoutError:
                    # Gửi comment keep-alive định kỳ để kết nối không bị ngắt
                    yield ": keep-alive\n\n"
        finally:
            self.unsubscribe(job_id, queue)

    def start_analysis_job(
        self,
        job_id: str,
        pdf_bytes: bytes,
        filename: str,
        file_size_str: str,
        user_id: Optional[str] = None,
    ) -> None:
        """Chạy pipeline trong thread pool nền và tự động lưu DocumentStore."""
        # Nếu user_id chưa được truyền, lấy từ state của job
        effective_user_id = user_id
        if effective_user_id is None:
            job_state = self.get_job(job_id)
            if job_state:
                effective_user_id = job_state.user_id

        def _worker():
            try:
                self.update_progress(job_id, "extract", 5, "Initializing analysis pipeline...")

                from backend.app.api.deps import (
                    get_document_store,
                    get_pipeline_service,
                    transform_report_to_response,
                )
                from backend.app.schemas.api_response import DocumentListItem

                pipeline = get_pipeline_service()

                def _progress_cb(step: str, percent: int, msg: Optional[str] = None):
                    self.update_progress(job_id, step, percent, msg)

                doc_report = pipeline.process_pdf_bytes(
                    pdf_bytes=pdf_bytes,
                    filename=filename,
                    run_neuro_checker=True,
                    progress_callback=_progress_cb,
                )

                report_resp = transform_report_to_response(
                    doc_report=doc_report,
                    filename=filename,
                    file_size_str=file_size_str,
                )

                # Persist vào SQLite DocumentStore kèm user_id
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
                doc_store.save_document(doc_item, user_id=effective_user_id)
                doc_store.save_report(report_resp)

                self.set_completed(job_id, report_resp.model_dump())
            except Exception as exc:
                logger.exception("Pipeline worker crashed on job %s: %s", job_id, exc)
                self.set_failed(job_id, str(exc))

        self._executor.submit(_worker)


def get_job_manager() -> JobManager:
    """Dependency / Singleton accessor cho JobManager."""
    return JobManager.get_instance()
