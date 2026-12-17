"""
Admin Panel Endpoints — Hệ thống quản trị VeriCite.
Đặc tả chi tiết trong docs/ADMIN_DESIGN.md.
"""

from datetime import datetime, timezone
import logging
import secrets
import string
from typing import Any, Dict, List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.app.api.deps import (
    get_current_admin_user,
    get_document_store,
)
from backend.app.core.security import hash_password
from backend.app.services import pipeline_health, runtime_config
from backend.app.services.event_bus import get_event_bus
from backend.app.services.notification_service import smtp_configured
from backend.app.schemas.admin import (
    AdminDocumentItem,
    AdminUser,
    AdminUserDetail,
    AnalyticsDataResponse,
    AuditLogItem,
    BackgroundJobItem,
    CitationOverrideItem,
    CitationOverridePayload,
    CreateUserPayload,
    ExternalSourceHealthItem,
    FlaggedCitationItem,
    ModuleHealthItem,
    PaginatedResponse,
    PipelineStatusResponse,
    SystemSettingsResponse,
    SystemStatsResponse,
    UpdateUserPayload,
)
from backend.app.schemas.api_response import UserResponse
from backend.app.services.job_manager import get_job_manager

logger = logging.getLogger("vericite.admin")

router = APIRouter(prefix="/admin", tags=["Admin"])


# ─── 1. Admin Dashboard Stats ──────────────────────────────────────────────────

@router.get(
    "/stats",
    response_model=SystemStatsResponse,
    summary="Get system-wide overview statistics for Admin Dashboard",
)
async def get_system_stats(
    admin: UserResponse = Depends(get_current_admin_user),
):
    """
    Trả về KPI toàn hệ thống, tỷ lệ phân bổ trích dẫn, xu hướng tải lên và tài liệu cần chú ý.
    """
    store = get_document_store()
    return store.get_admin_system_stats()


# ─── 2. User Management ────────────────────────────────────────────────────────

@router.get(
    "/users",
    response_model=PaginatedResponse[AdminUser],
    summary="List all users with search, role/status filter and pagination",
)
async def get_users(
    search: Optional[str] = Query(None, description="Search by name or email"),
    role: Optional[str] = Query("all", description="Filter by role: all | admin | lecturer | student"),
    status_filter: Optional[str] = Query("all", alias="status", description="Filter by status: all | active | locked"),
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Danh sách người dùng hệ thống."""
    store = get_document_store()
    items, total = store.list_admin_users(
        search=search,
        role=role,
        status=status_filter,
        page=page,
        page_size=pageSize,
    )
    total_pages = (total + pageSize - 1) // pageSize if total > 0 else 1
    return PaginatedResponse[AdminUser](
        items=[AdminUser(**u) for u in items],
        total=total,
        page=page,
        pageSize=pageSize,
        totalPages=total_pages,
    )


@router.post(
    "/users",
    response_model=AdminUser,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user account with secure password hashing",
)
async def create_user(
    body: CreateUserPayload,
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Tạo người dùng mới."""
    store = get_document_store()
    if len(body.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters long",
        )

    hashed = hash_password(body.password)
    try:
        new_user = store.create_user(
            name=body.name,
            email=body.email,
            hashed_password=hashed,
            role=body.role,
            department=body.department,
            status="active",
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="CREATE_USER",
        user_id=admin.id,
        user_name=admin.name,
        target_type="USER",
        target_id=new_user.id,
        target_label=new_user.name,
        detail=f"Created user {new_user.email} with role {new_user.role}",
        ip=ip,
    )

    return AdminUser(
        id=new_user.id,
        name=new_user.name,
        email=new_user.email,
        avatar=new_user.avatar,
        role=new_user.role,
        department=new_user.department,
        status="active",
        lastLogin=None,
        createdAt=new_user.created_at or datetime.now(timezone.utc).isoformat(),
        documentCount=0,
    )


@router.get(
    "/users/{user_id}",
    response_model=AdminUserDetail,
    summary="Get comprehensive user profile, document list, personal stats and audit history",
)
async def get_user_detail(
    user_id: str,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Chi tiết người dùng chuyên sâu."""
    store = get_document_store()
    user = store.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Thống kê cá nhân
    # Chỉ tính tài liệu thuộc sở hữu của người dùng (không gộp tài liệu mồ côi)
    stats_resp = store.aggregate_stats(user_id=user_id, strict=True)
    user_stats = {
        "totalDocuments": stats_resp.totalDocuments,
        "totalCitations": stats_resp.totalCitations,
        "avgIntegrityScore": int(round(stats_resp.avgIntegrityScore)),
        "verified": stats_resp.verified,
        "suspicious": stats_resp.suspicious,
        "hallucinated": stats_resp.hallucinated,
    }

    # Tài liệu của người dùng
    doc_items, _ = store.list_admin_documents(owner_id=user_id, limit=100)
    docs = [AdminDocumentItem(**d) for d in doc_items]

    # Nhật ký hoạt động
    logs, _ = store.list_audit_logs(user_id=user_id, limit=50)
    audit_logs = [AuditLogItem(**l) for l in logs]

    return AdminUserDetail(
        id=user.id,
        name=user.name,
        email=user.email,
        avatar=user.avatar,
        role=user.role,
        department=user.department,
        status=getattr(user, "status", "active"),
        lastLogin=getattr(user, "last_login", None),
        createdAt=user.created_at or datetime.now(timezone.utc).isoformat(),
        documentCount=len(docs),
        stats=user_stats,
        documents=docs,
        auditLogs=audit_logs,
    )


@router.put(
    "/users/{user_id}",
    response_model=AdminUser,
    summary="Update user profile, department, role, or access status",
)
async def update_user(
    user_id: str,
    body: UpdateUserPayload,
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """
    Cập nhật thông tin người dùng.
    Ràng buộc an toàn: Quản trị viên không được phép tự khóa tài khoản hoặc tự hạ quyền của chính mình.
    """
    store = get_document_store()
    target = store.get_user_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    # Safety constraints
    if admin.id == user_id:
        if body.status and body.status == "locked":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Security constraint: Administrator cannot lock their own account",
            )
        if body.role and body.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Security constraint: Administrator cannot demote their own role",
            )

    updates = body.model_dump(exclude_unset=True)
    updated_user = store.update_user(user_id, updates)
    if not updated_user:
        raise HTTPException(status_code=404, detail="Failed to update user")

    ip = request.client.host if request.client else "127.0.0.1"
    audit_action = "UPDATE_USER"
    if body.status == "locked":
        audit_action = "LOCK_USER"
        store.revoke_all_user_refresh_tokens(user_id)
    elif body.status == "active" and getattr(target, "status", "active") == "locked":
        audit_action = "UNLOCK_USER"
    elif body.role and body.role != target.role:
        audit_action = "CHANGE_ROLE"

    store.log_audit(
        action=audit_action,
        user_id=admin.id,
        user_name=admin.name,
        target_type="USER",
        target_id=user_id,
        target_label=updated_user.name,
        detail=f"Admin {admin.name} updated {target.email}: {updates}",
        ip=ip,
    )

    doc_count = store.aggregate_stats(user_id=user_id, strict=True).totalDocuments
    return AdminUser(
        id=updated_user.id,
        name=updated_user.name,
        email=updated_user.email,
        avatar=updated_user.avatar,
        role=updated_user.role,
        department=updated_user.department,
        status=getattr(updated_user, "status", "active"),
        lastLogin=getattr(updated_user, "last_login", None),
        createdAt=updated_user.created_at or datetime.now(timezone.utc).isoformat(),
        documentCount=doc_count,
    )


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user account with optional ownership transfer",
)
async def delete_user(
    user_id: str,
    transfer_to: Optional[str] = Query(None, description="User ID to transfer documents to"),
    request: Request = None,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """
    Xóa tài khoản người dùng.
    Ràng buộc an toàn: Quản trị viên không được tự xóa chính mình.
    """
    if admin.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Security constraint: Administrator cannot delete their own account",
        )

    store = get_document_store()
    target = store.get_user_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    success = store.delete_user(user_id, transfer_to_user_id=transfer_to)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to delete user")

    ip = request.client.host if request and request.client else "127.0.0.1"
    store.log_audit(
        action="DELETE_USER",
        user_id=admin.id,
        user_name=admin.name,
        target_type="USER",
        target_id=user_id,
        target_label=target.name,
        detail=f"Deleted user {target.email} (transferred to {transfer_to or 'none'})",
        ip=ip,
    )
    return None


@router.post(
    "/users/{user_id}/reset-password",
    response_model=Dict[str, str],
    summary="Generate a temporary password and reset account password",
)
async def reset_user_password(
    user_id: str,
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Reset mật khẩu và cấp mật khẩu tạm."""
    store = get_document_store()
    target = store.get_user_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    # Generate secure temp password
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    rand_suffix = "".join(secrets.choice(chars) for _ in range(8))
    temp_password = f"Temp@{rand_suffix}"

    new_hash = hash_password(temp_password)
    store.update_password(user_id, new_hash)
    store.revoke_all_user_refresh_tokens(user_id)

    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="RESET_PASSWORD",
        user_id=admin.id,
        user_name=admin.name,
        target_type="USER",
        target_id=user_id,
        target_label=target.name,
        detail=f"Reset password for {target.email}",
        ip=ip,
    )

    return {"tempPassword": temp_password}


# ─── 3. Document Management ────────────────────────────────────────────────────

@router.get(
    "/documents",
    response_model=PaginatedResponse[AdminDocumentItem],
    summary="List all documents across all users with filters and pagination",
)
async def get_documents(
    search: Optional[str] = Query(None, description="Search by filename"),
    status_filter: Optional[str] = Query("all", alias="status"),
    ownerId: Optional[str] = Query(None),
    integrityMin: Optional[int] = Query(None, ge=0, le=100),
    integrityMax: Optional[int] = Query(None, ge=0, le=100),
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Quản lý tập trung toàn bộ tài liệu."""
    store = get_document_store()
    items, total = store.list_admin_documents(
        search=search,
        status=status_filter,
        owner_id=ownerId,
        integrity_min=integrityMin,
        integrity_max=integrityMax,
        page=page,
        page_size=pageSize,
    )
    total_pages = (total + pageSize - 1) // pageSize if total > 0 else 1
    return PaginatedResponse[AdminDocumentItem](
        items=[AdminDocumentItem(**d) for d in items],
        total=total,
        page=page,
        pageSize=pageSize,
        totalPages=total_pages,
    )


@router.delete(
    "/documents/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document and cascade delete its associated reports",
)
async def delete_document(
    document_id: str,
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Xóa tài liệu và báo cáo liên quan."""
    store = get_document_store()
    doc = store.get_document(document_id)
    doc_name = doc.filename if doc else document_id

    success = store.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")

    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="DELETE_DOCUMENT",
        user_id=admin.id,
        user_name=admin.name,
        target_type="DOCUMENT",
        target_id=document_id,
        target_label=doc_name,
        detail=f"Deleted document {doc_name} ({document_id})",
        ip=ip,
    )
    return None


class ReassignOwnerPayload(BaseModel):
    userId: str


@router.put(
    "/documents/{document_id}/owner",
    response_model=AdminDocumentItem,
    summary="Reassign ownership of a document (including orphan documents)",
)
async def reassign_owner(
    document_id: str,
    body: ReassignOwnerPayload,
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Gán lại chủ sở hữu cho tài liệu."""
    store = get_document_store()
    result = store.reassign_document_owner(document_id, body.userId)
    if not result:
        raise HTTPException(status_code=404, detail="Document or Target User not found")

    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="ASSIGN_OWNER",
        user_id=admin.id,
        user_name=admin.name,
        target_type="DOCUMENT",
        target_id=document_id,
        target_label=result["filename"],
        detail=f"Reassigned document to user ID {body.userId}",
        ip=ip,
    )
    return AdminDocumentItem(**result)


# ─── 4. Citation Reports & Overrides ──────────────────────────────────────────

@router.get(
    "/citations/flagged",
    response_model=List[FlaggedCitationItem],
    summary="List all flagged (suspicious/hallucinated) citations across the system",
)
async def get_flagged_citations(
    status_filter: Optional[str] = Query("all", alias="status", description="all | SUSPICIOUS | HALLUCINATED"),
    override: Optional[str] = Query("all", description="all | overridden | pending"),
    search: Optional[str] = Query(None, description="Search citation text or filename"),
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Duyệt trích dẫn đáng ngờ hoặc ảo giác trên toàn hệ thống (lọc phía server)."""
    store = get_document_store()
    items = await run_in_threadpool(
        store.get_flagged_citations,
        status=status_filter,
        override=override,
        search=search,
    )
    return [FlaggedCitationItem(**c) for c in items]


@router.post(
    "/citations/{citation_id}/override",
    response_model=CitationOverrideItem,
    summary="Override verification result for a citation (saved to citation_overrides)",
)
async def override_citation(
    citation_id: str,
    body: CitationOverridePayload,
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """
    Ghi đè kết quả trích dẫn.
    Lưu vào bảng citation_overrides để bảo toàn file JSON gốc của AI.
    """
    store = get_document_store()
    now = datetime.now(timezone.utc).isoformat()
    override_id = f"ovr-{uuid.uuid4().hex[:10]}"

    # Tìm thông tin trích dẫn từ reports
    doc_id = "doc-unknown"
    doc_filename = "unknown.pdf"
    orig_status = "SUSPICIOUS"

    flagged = store.get_flagged_citations()
    for f in flagged:
        if f["id"] == citation_id:
            doc_id = f["documentId"]
            doc_filename = f["documentFilename"]
            orig_status = f["status"]
            break

    override_record = {
        "id": override_id,
        "citationId": citation_id,
        "documentId": doc_id,
        "documentFilename": doc_filename,
        "originalStatus": orig_status,
        "newStatus": body.newStatus,
        "reason": body.reason,
        "reviewerId": admin.id,
        "reviewerName": admin.name,
        "createdAt": now,
    }

    saved = store.save_citation_override(override_record)

    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="CITATION_OVERRIDE",
        user_id=admin.id,
        user_name=admin.name,
        target_type="CITATION",
        target_id=citation_id,
        target_label=doc_filename,
        detail=f"Status changed from {orig_status} to {body.newStatus}. Reason: {body.reason}",
        ip=ip,
    )

    return CitationOverrideItem(**saved)


# ─── 5. Pipeline & Job Monitoring ─────────────────────────────────────────────

@router.get(
    "/pipeline",
    response_model=PipelineStatusResponse,
    summary="Get pipeline health status for core modules, external APIs, and jobs",
)
async def get_pipeline_status(
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Giám sát tình trạng kỹ thuật thật của pipeline và background jobs."""
    manager = get_job_manager()
    jobs = manager.list_jobs()

    # Health checks có thể chạm network (ping nguồn ngoài) -> chạy trong threadpool
    modules_raw = await run_in_threadpool(pipeline_health.get_module_health)
    sources_raw = await run_in_threadpool(pipeline_health.get_external_source_health)
    modules = [ModuleHealthItem(**m) for m in modules_raw]
    external_sources = [ExternalSourceHealthItem(**s) for s in sources_raw]

    now_dt = datetime.now(timezone.utc)

    def _duration_ms(j) -> Optional[int]:
        try:
            start = datetime.fromisoformat(j.created_at)
            end = datetime.fromisoformat(j.completed_at) if j.completed_at else now_dt
            return max(0, int((end - start).total_seconds() * 1000))
        except Exception:
            return None

    active_jobs = [j for j in jobs if j.status in ("pending", "processing")]
    job_items = [
        BackgroundJobItem(
            id=j.job_id,
            type="document_analysis",
            documentId=j.document_id or (j.result or {}).get("documentId") or (j.result or {}).get("id"),
            documentFilename=j.filename,
            status=j.status,
            progress=j.progress,
            startedAt=j.created_at,
            completedAt=j.completed_at,
            durationMs=_duration_ms(j),
            errorMessage=j.error,
            step=j.step,
            message=j.message,
        )
        for j in sorted(jobs, key=lambda x: x.created_at, reverse=True)
    ]

    return PipelineStatusResponse(
        modules=modules,
        externalSources=external_sources,
        activeJobs=len(active_jobs),
        jobs=job_items,
    )


@router.post(
    "/jobs/{job_id}/cancel",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancel a hanging or running analysis background job",
)
async def cancel_job(
    job_id: str,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Hủy job đang chạy."""
    manager = get_job_manager()
    success = manager.cancel_job(job_id)
    if not success:
        raise HTTPException(status_code=404, detail="Job not found or no longer running")
    return None


# ─── 6. System Settings ────────────────────────────────────────────────────────

_SECRET_INTEGRATION_FIELDS = ("semanticScholarApiKey", "coreApiKey")
_CLEAR_SECRET_FLAGS = {
    "clearSemanticScholarApiKey": "semanticScholarApiKey",
    "clearCoreApiKey": "coreApiKey",
}


def _mask_secret(key: str) -> str:
    return f"{key[:4]}...{key[-4:]}" if len(key) > 8 else "••••••••"


def _mask_integrations(integrations: Dict[str, Any]) -> None:
    for field in _SECRET_INTEGRATION_FIELDS:
        val = integrations.get(field, "")
        if val:
            integrations[field] = _mask_secret(val)


def _key_source(raw_db_val: Any, env_key: str) -> str:
    if isinstance(raw_db_val, str) and raw_db_val.strip():
        return "database"
    env_defaults = runtime_config._snapshot_env_defaults()
    if str(env_defaults.get(env_key) or "").strip():
        return "env"
    return "none"


def _strip_masked_secret_keys(body: Dict[str, Any]) -> Dict[str, Any]:
    integ = body.get("integrations")
    if not isinstance(integ, dict):
        return body
    filtered = dict(integ)
    changed = False
    for field in _SECRET_INTEGRATION_FIELDS:
        sent_key = filtered.get(field)
        if isinstance(sent_key, str) and ("..." in sent_key or "•" in sent_key):
            filtered.pop(field, None)
            changed = True
    for flag, target_field in _CLEAR_SECRET_FLAGS.items():
        if flag in filtered:
            should_clear = filtered.pop(flag)
            changed = True
            if should_clear is True:
                filtered[target_field] = ""
    return {**body, "integrations": filtered} if changed else body


def _validate_threshold_field(ad: Dict[str, Any], field: str) -> None:
    if field not in ad:
        return
    thr = ad[field]
    if (
        isinstance(thr, bool)
        or not isinstance(thr, (int, float))
        or not (runtime_config.SIMILARITY_MIN <= float(thr) <= runtime_config.SIMILARITY_MAX)
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                f"{field} must be a number between "
                f"{runtime_config.SIMILARITY_MIN} and {runtime_config.SIMILARITY_MAX}"
            ),
        )


def _validate_bool_field(section: Dict[str, Any], field: str) -> None:
    if field in section and not isinstance(section[field], bool):
        raise HTTPException(status_code=400, detail=f"{field} must be a boolean")


@router.get(
    "/settings",
    response_model=SystemSettingsResponse,
    summary="Get system-wide settings with sensitive keys masked",
)
async def get_settings(
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Lấy cấu hình hệ thống."""
    store = get_document_store()
    raw = store.get_system_settings()
    raw_integ = raw.get("integrations", {})
    s2_source = _key_source(raw_integ.get("semanticScholarApiKey", ""), "SEMANTIC_SCHOLAR_API_KEY")
    core_source = _key_source(raw_integ.get("coreApiKey", ""), "CORE_API_KEY")
    _mask_integrations(raw_integ)
    return SystemSettingsResponse(
        **raw,
        smtpConfigured=smtp_configured(),
        semanticScholarKeySource=s2_source,
        coreKeySource=core_source,
    )


@router.put(
    "/settings",
    response_model=SystemSettingsResponse,
    summary="Update system-wide settings (admin only)",
)
async def update_settings(
    body: Dict[str, Any],
    request: Request,
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Cập nhật cấu hình hệ thống."""
    store = get_document_store()

    # Không ghi đè API key thật bằng giá trị đã mask khi client gửi lại nguyên trạng
    body = _strip_masked_secret_keys(body)

    # Validate các giá trị quan trọng
    up = body.get("uploadPolicy")
    if isinstance(up, dict):
        if "maxFileSizeMB" in up:
            max_mb = up["maxFileSizeMB"]
            if isinstance(max_mb, bool) or not isinstance(max_mb, int) or not (1 <= max_mb <= 200):
                raise HTTPException(
                    status_code=400,
                    detail="maxFileSizeMB must be an integer between 1 and 200",
                )
        if "allowedFormats" in up:
            formats = up["allowedFormats"]
            if not isinstance(formats, list) or not formats or not all(isinstance(f, str) for f in formats):
                raise HTTPException(
                    status_code=400,
                    detail="allowedFormats must be a non-empty list containing '.pdf'",
                )
            normalized = list(dict.fromkeys(f.strip().lower() for f in formats if f.strip()))
            if ".pdf" not in normalized:
                raise HTTPException(
                    status_code=400,
                    detail="allowedFormats must include '.pdf'",
                )
            body = {**body, "uploadPolicy": {**up, "allowedFormats": normalized}}

    sec = body.get("security")
    if isinstance(sec, dict):
        if "jwtExpireMinutes" in sec:
            jwt_min = sec["jwtExpireMinutes"]
            if isinstance(jwt_min, bool) or not isinstance(jwt_min, int) or not (5 <= jwt_min <= 43200):
                raise HTTPException(status_code=400, detail="jwtExpireMinutes must be between 5 and 43200")
        _validate_bool_field(sec, "allowPublicRegistration")

    notif = body.get("notifications")
    if isinstance(notif, dict):
        _validate_bool_field(notif, "emailNotificationsEnabled")
        _validate_bool_field(notif, "notifyOnComplete")

    ad = body.get("analysisDefaults")
    if isinstance(ad, dict):
        _validate_threshold_field(ad, "similarityThreshold")
        _validate_threshold_field(ad, "multilingualSimilarityThreshold")
        _validate_bool_field(ad, "multilingualNliEnabled")
        if "citationStyle" in ad and str(ad["citationStyle"]).upper() not in ("APA", "IEEE", "UNKNOWN"):
            raise HTTPException(status_code=400, detail="citationStyle must be APA, IEEE or UNKNOWN")

    integ_in = body.get("integrations")
    if isinstance(integ_in, dict):
        _validate_bool_field(integ_in, "vnLocalEnabled")
        _validate_bool_field(integ_in, "doajEnabled")
        if "openAlexMailto" in integ_in:
            mailto_in = integ_in["openAlexMailto"]
            if not isinstance(mailto_in, str) or (mailto_in.strip() and "@" not in mailto_in):
                raise HTTPException(status_code=400, detail="openAlexMailto must be a valid email address or empty")
            body = {**body, "integrations": {**integ_in, "openAlexMailto": mailto_in.strip()}}

    updated = store.update_system_settings(body)
    # Áp dụng ngay vào pipeline đang chạy (không cần restart); dùng key thật trước khi mask
    await run_in_threadpool(runtime_config.apply_runtime_settings, updated)
    pipeline_health.invalidate_ping_cache()

    updated_integ = updated.get("integrations", {})
    s2_source = _key_source(updated_integ.get("semanticScholarApiKey", ""), "SEMANTIC_SCHOLAR_API_KEY")
    core_source = _key_source(updated_integ.get("coreApiKey", ""), "CORE_API_KEY")
    # Không trả key thật về client
    _mask_integrations(updated_integ)

    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="CHANGE_SETTINGS",
        user_id=admin.id,
        user_name=admin.name,
        target_type="SYSTEM",
        target_id="settings",
        target_label="System Settings",
        detail=f"Updated settings keys: {list(body.keys())}",
        ip=ip,
    )

    return SystemSettingsResponse(
        **updated,
        smtpConfigured=smtp_configured(),
        semanticScholarKeySource=s2_source,
        coreKeySource=core_source,
    )


# ─── 6b. Real-time change stream (SSE) ───────────────────────────────────────────

@router.get(
    "/events",
    summary="Server-Sent Events stream: signals when admin data changes (documents, users, audit, pipeline, settings)",
)
async def stream_admin_events(
    admin: UserResponse = Depends(get_current_admin_user),
):
    """
    Luồng SSE cho Admin UI: mỗi khi dữ liệu thay đổi server phát ``{"topics": [...]}``
    để trang tương ứng tải lại ngay (không phải chờ chu kỳ polling).
    Xác thực bằng ``?token=`` vì EventSource không gửi được header Authorization.
    """
    return StreamingResponse(
        get_event_bus().stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ─── 7. Audit Logs ─────────────────────────────────────────────────────────────

@router.get(
    "/audit-logs",
    response_model=PaginatedResponse[AuditLogItem],
    summary="List audit logs with search, action filter and pagination",
)
async def get_audit_logs(
    search: Optional[str] = Query(None, description="Search user name or action"),
    action: Optional[str] = Query("all", description="Filter by action"),
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Truy xuất nhật ký kiểm toán hệ thống."""
    store = get_document_store()
    items, total = store.list_audit_logs(
        search=search,
        action=action,
        page=page,
        page_size=pageSize,
    )
    total_pages = (total + pageSize - 1) // pageSize if total > 0 else 1
    return PaginatedResponse[AuditLogItem](
        items=[AuditLogItem(**l) for l in items],
        total=total,
        page=page,
        pageSize=pageSize,
        totalPages=total_pages,
    )


# ─── 8. Analytics ──────────────────────────────────────────────────────────────

@router.get(
    "/analytics",
    response_model=AnalyticsDataResponse,
    summary="Get in-depth analytics, hallucination trend, department breakdown and top users",
)
async def get_analytics(
    range: str = Query("30d", pattern="^(30d|90d|1y)$", description="Time range: 30d | 90d | 1y"),
    admin: UserResponse = Depends(get_current_admin_user),
):
    """Báo cáo phân tích chuyên sâu toàn hệ thống theo khoảng thời gian."""
    store = get_document_store()
    data = await run_in_threadpool(store.get_admin_analytics, range)
    return AnalyticsDataResponse(**data)
