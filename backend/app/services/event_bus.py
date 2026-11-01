"""
Event Bus — pub/sub nhẹ trong tiến trình để đẩy tín hiệu "dữ liệu đã đổi" tới Admin UI qua SSE.

Các thao tác ghi (DocumentStore, JobManager) gọi ``publish(topics)`` từ bất kỳ luồng nào;
mỗi client SSE đang kết nối nhận được tín hiệu qua asyncio.Queue và tự tải lại dữ liệu
(frontend vẫn giữ polling chậm làm phương án dự phòng).

Topics đang dùng: documents, users, audit, pipeline, settings, notifications.
"""

import asyncio
import json
import logging
import threading
import time
from typing import AsyncGenerator, Iterable, List, Set, Tuple

logger = logging.getLogger("vericite.event_bus")

KNOWN_TOPICS = ("documents", "users", "audit", "pipeline", "settings", "notifications")


class EventBus:
    """Thread-safe broadcaster; mỗi subscriber là (asyncio.Queue, event loop)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: List[Tuple[asyncio.Queue, asyncio.AbstractEventLoop]] = []

    @property
    def subscriber_count(self) -> int:
        with self._lock:
            return len(self._subscribers)

    def subscribe(self) -> asyncio.Queue:
        """Đăng ký (phải gọi từ trong event loop đang chạy)."""
        queue: asyncio.Queue = asyncio.Queue(maxsize=256)
        loop = asyncio.get_running_loop()
        with self._lock:
            self._subscribers.append((queue, loop))
        return queue

    def unsubscribe(self, queue: asyncio.Queue) -> None:
        with self._lock:
            self._subscribers = [(q, l) for (q, l) in self._subscribers if q is not queue]

    def publish(self, topics: Iterable[str]) -> None:
        """Phát tín hiệu tới mọi subscriber. Không bao giờ ném lỗi, không chặn luồng gọi."""
        topic_list = sorted({t for t in topics if t})
        if not topic_list:
            return
        payload = {"topics": topic_list, "ts": time.time()}
        with self._lock:
            targets = list(self._subscribers)
        for queue, loop in targets:
            try:
                if loop.is_closed():
                    continue
                loop.call_soon_threadsafe(self._offer, queue, payload)
            except Exception as exc:  # pragma: no cover - loop đóng giữa chừng
                logger.debug("event_bus publish skipped: %s", exc)

    @staticmethod
    def _offer(queue: asyncio.Queue, payload: dict) -> None:
        try:
            queue.put_nowait(payload)
        except asyncio.QueueFull:
            # Client chậm: bỏ tín hiệu cũ nhất, giữ tín hiệu mới (chỉ là "hãy tải lại")
            try:
                queue.get_nowait()
                queue.put_nowait(payload)
            except Exception:
                pass

    async def stream(self, keepalive_seconds: float = 15.0) -> AsyncGenerator[str, None]:
        """Sinh luồng text/event-stream cho một client."""
        queue = self.subscribe()
        try:
            yield f"event: hello\ndata: {json.dumps({'topics': list(KNOWN_TOPICS)})}\n\n"
            while True:
                try:
                    payload = await asyncio.wait_for(queue.get(), timeout=keepalive_seconds)
                    yield f"data: {json.dumps(payload)}\n\n"
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            self.unsubscribe(queue)


_bus = EventBus()


def get_event_bus() -> EventBus:
    return _bus


def publish(*topics: str) -> None:
    """Shortcut: ``publish("documents", "users")``."""
    _bus.publish(topics)


__all__ = ["EventBus", "get_event_bus", "publish", "KNOWN_TOPICS"]
