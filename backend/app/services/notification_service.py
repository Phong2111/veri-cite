"""
Notification Service — thông báo khi phân tích tài liệu hoàn tất/thất bại.

Điều khiển bởi System Settings của admin:
- notifications.notifyOnComplete          → tạo thông báo trong ứng dụng (bảng ``notifications``)
- notifications.emailNotificationsEnabled → gửi thêm email qua SMTP *nếu* SMTP_HOST được cấu hình
                                            (nếu không, chỉ ghi log và bỏ qua email).

Mọi lỗi đều được nuốt và ghi log: thông báo không bao giờ được làm hỏng pipeline.
"""

import logging
import smtplib
import threading
from email.message import EmailMessage
from typing import Any, Dict, Optional

from backend.app.core.config import get_settings

logger = logging.getLogger("vericite.notifications")


def smtp_configured() -> bool:
    return bool(get_settings().SMTP_HOST)


def _send_email(to_addr: str, subject: str, body: str) -> bool:
    cfg = get_settings()
    if not cfg.SMTP_HOST:
        logger.info("Email notification skipped (SMTP_HOST not configured): %s -> %s", subject, to_addr)
        return False
    msg = EmailMessage()
    msg["From"] = cfg.SMTP_FROM
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(cfg.SMTP_HOST, cfg.SMTP_PORT, timeout=10) as server:
            if cfg.SMTP_USE_TLS:
                server.starttls()
            if cfg.SMTP_USER:
                server.login(cfg.SMTP_USER, cfg.SMTP_PASSWORD)
            server.send_message(msg)
        logger.info("Email notification sent to %s", to_addr)
        return True
    except Exception as exc:
        logger.warning("Email notification failed for %s: %s", to_addr, exc)
        return False


def notify_job_outcome(
    user_id: Optional[str],
    filename: str,
    ok: bool,
    document_id: Optional[str] = None,
    integrity_score: Optional[float] = None,
    error: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Tạo thông báo (và email nếu bật) cho người upload khi job kết thúc."""
    if not user_id:
        return None
    try:
        from backend.app.api.deps import get_document_store

        store = get_document_store()
        notif_cfg = store.get_system_settings().get("notifications", {})
        user_cfg = store.get_user_settings(user_id)

        # Cả chính sách Admin toàn hệ thống VÀ tùy chọn cá nhân của User phải bật
        if not notif_cfg.get("notifyOnComplete", True) or not user_cfg.get("notifyOnComplete", True):
            return None

        if ok:
            score_txt = f" Integrity score: {integrity_score:.0f}/100." if integrity_score is not None else ""
            title = "Analysis complete"
            message = f"“{filename}” has been analyzed.{score_txt}"
            kind = "analysis_complete"
        else:
            title = "Analysis failed"
            message = f"“{filename}” could not be analyzed: {error or 'unknown error'}"
            kind = "analysis_failed"

        notification = store.create_notification(user_id, kind, title, message, document_id)

        if (
            notif_cfg.get("emailNotificationsEnabled")
            and user_cfg.get("emailNotification", False)
            and smtp_configured()
        ):
            user = store.get_user_by_id(user_id)
            if user and getattr(user, "email", None):
                threading.Thread(
                    target=_send_email,
                    args=(user.email, f"[VeriCite] {title}", message),
                    daemon=True,
                    name="vericite-mail",
                ).start()
        return notification
    except Exception as exc:
        logger.warning("notify_job_outcome failed: %s", exc)
        return None


__all__ = ["notify_job_outcome", "smtp_configured"]
