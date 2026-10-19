"""
Notifications endpoint — thông báo trong ứng dụng cho người dùng hiện tại
(vd. phân tích tài liệu hoàn tất/thất bại). Bật/tắt bởi admin trong System Settings.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from backend.app.api.deps import get_current_user, get_document_store
from backend.app.schemas.api_response import UserResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])


class NotificationItem(BaseModel):
    id: str
    userId: str
    type: str
    title: str
    message: str
    documentId: Optional[str] = None
    isRead: bool = False
    createdAt: str


class NotificationListResponse(BaseModel):
    items: List[NotificationItem]
    unreadCount: int


class MarkReadPayload(BaseModel):
    ids: Optional[List[str]] = None  # None → đánh dấu tất cả


@router.get("", response_model=NotificationListResponse, summary="List my notifications")
async def list_my_notifications(
    unread_only: bool = Query(False, alias="unreadOnly"),
    limit: int = Query(30, ge=1, le=100),
    current_user: UserResponse = Depends(get_current_user),
):
    store = get_document_store()
    items = store.list_notifications(current_user.id, unread_only=unread_only, limit=limit)
    return NotificationListResponse(
        items=[NotificationItem(**i) for i in items],
        unreadCount=store.count_unread_notifications(current_user.id),
    )


@router.post("/read", summary="Mark notifications as read (all when ids is omitted)")
async def mark_my_notifications_read(
    body: MarkReadPayload,
    current_user: UserResponse = Depends(get_current_user),
):
    store = get_document_store()
    updated = store.mark_notifications_read(current_user.id, body.ids)
    return {"updated": updated, "unreadCount": store.count_unread_notifications(current_user.id)}
