"""
Analysis endpoints — documents, history, settings, auth with real JWT.
"""

from datetime import timedelta
import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

logger = logging.getLogger(__name__)

from backend.app.api.deps import (
    get_current_user,
    get_document_store,
    get_mutable_settings,
    set_mutable_settings,
)
from backend.app.core.config import get_settings
from backend.app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from backend.app.schemas.api_response import (
    DocumentListItem,
    DocumentStatsResponse,
    SettingsResponse,
    TokenResponse,
    UserResponse,
)

router = APIRouter()


# ─── Documents ──────────────────────────────────────────────────────────────

@router.get(
    "/documents",
    response_model=List[DocumentListItem],
    summary="List all analyzed documents",
    tags=["Documents"],
)
async def list_documents(
    current_user: UserResponse = Depends(get_current_user),
):
    """Return list of all previously analyzed documents (most recent first). Backed by SQLite."""
    return get_document_store().list_documents(user_id=current_user.id)


@router.get(
    "/documents/stats",
    response_model=DocumentStatsResponse,
    summary="Get aggregated statistics across all analyzed documents",
    tags=["Documents"],
)
async def get_document_stats(
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Return aggregated citation counts and document metrics for the Dashboard overview.

    DEF-01 FIX: Enables Dashboard Overview cards to reflect real SQLite counts dynamically.
    """
    return get_document_store().aggregate_stats(user_id=current_user.id)


@router.get(
    "/documents/{document_id}",
    response_model=DocumentListItem,
    summary="Get a single analyzed document by ID",
    tags=["Documents"],
)
async def get_document(
    document_id: str,
    current_user: UserResponse = Depends(get_current_user),
):
    """
    Return a single document list entry by ID.

    BUG-013 FIX: Frontend calls GET /documents/{id} but this endpoint
    was previously missing, causing 404/405 errors.
    Now backed by SQLite DocumentStore.
    """
    store = get_document_store()

    doc = store.get_document(document_id)
    if doc is not None:
        return doc

    # Fallback: try looking up via report (report id == document id in current design)
    report = store.get_report(document_id)
    if report is not None:
        return DocumentListItem(
            id=report.id,
            filename=report.filename,
            fileSize=report.fileSize or "",
            uploadDate=report.uploadDate,
            status=report.status,
            totalCitations=report.totalCitations,
            verified=report.verified,
            suspicious=report.suspicious,
            hallucinated=report.hallucinated,
            integrityScore=report.integrityScore,
        )
    raise HTTPException(status_code=404, detail=f"Document '{document_id}' not found.")


# ─── History ────────────────────────────────────────────────────────────────

@router.get(
    "/history",
    response_model=List[DocumentListItem],
    summary="Get analysis history",
    tags=["History"],
)
async def get_history(
    current_user: UserResponse = Depends(get_current_user),
):
    """Return complete audit trail of all analyzed student essays. Backed by SQLite."""
    return get_document_store().list_history(user_id=current_user.id)


# ─── Settings ───────────────────────────────────────────────────────────────

@router.get(
    "/settings",
    response_model=SettingsResponse,
    summary="Get analysis settings",
    tags=["Settings"],
)
async def get_settings(
    current_user: UserResponse = Depends(get_current_user),
):
    """Return current analysis configuration."""
    return get_mutable_settings()


class SettingsUpdateRequest(BaseModel):
    citationStyle: str | None = None
    similarityThreshold: float | None = None
    notifyOnComplete: bool | None = None
    emailNotification: bool | None = None


@router.put(
    "/settings",
    response_model=SettingsResponse,
    summary="Update analysis settings",
    tags=["Settings"],
)
async def update_settings(
    body: SettingsUpdateRequest,
    current_user: UserResponse = Depends(get_current_user),
):
    """Update analysis configuration."""
    current = get_mutable_settings()
    updated_data = current.model_dump()

    if body.citationStyle is not None:
        updated_data["citationStyle"] = body.citationStyle
    if body.similarityThreshold is not None:
        updated_data["similarityThreshold"] = body.similarityThreshold
    if body.notifyOnComplete is not None:
        updated_data["notifyOnComplete"] = body.notifyOnComplete
    if body.emailNotification is not None:
        updated_data["emailNotification"] = body.emailNotification

    new_settings = SettingsResponse(**updated_data)
    set_mutable_settings(new_settings)
    return new_settings


# ─── Real JWT Authentication ────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: Optional[str] = "lecturer"
    department: Optional[str] = "Faculty of Information Technology"


@router.post(
    "/auth/login",
    response_model=UserResponse,
    summary="Login and obtain real JWT access token",
    tags=["Auth"],
)
async def login(body: LoginRequest, request: Request):
    """
    Authenticate user credentials with bcrypt and return a signed JWT Bearer token.
    """
    logger.info("Login attempt for email: %s", body.email)
    store = get_document_store()
    ip = request.client.host if request.client else "127.0.0.1"

    user = store.get_user_by_email(body.email)
    if not user:
        logger.warning("Login failed: User with email %s not found in database", body.email)
        store.log_audit(
            action="LOGIN_FAIL",
            detail=f"Failed login attempt: email not found ({body.email})",
            ip=ip,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(body.password, user.hashed_password):
        logger.warning("Login failed: Password mismatch for email %s", body.email)
        store.log_audit(
            action="LOGIN_FAIL",
            user_id=user.id,
            user_name=user.name,
            detail=f"Failed login attempt: incorrect password for {body.email}",
            ip=ip,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if getattr(user, "status", "active") == "locked":
        store.log_audit(
            action="LOGIN_FAIL",
            user_id=user.id,
            user_name=user.name,
            detail=f"Blocked login attempt for locked account: {body.email}",
            ip=ip,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is locked. Please contact administrator.",
        )

    store.update_last_login(user.id)
    store.log_audit(
        action="LOGIN_SUCCESS",
        user_id=user.id,
        user_name=user.name,
        target_type="USER",
        target_id=user.id,
        target_label=user.name,
        detail="User signed in successfully",
        ip=ip,
    )

    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=_token_ttl(store),
    )
    return user.to_response(access_token=access_token)


def _token_ttl(store) -> timedelta:
    """JWT lifetime from admin security settings (falls back to the config default)."""
    try:
        minutes = int(store.get_system_settings().get("security", {}).get("jwtExpireMinutes", 0))
        if minutes > 0:
            return timedelta(minutes=minutes)
    except Exception:
        pass
    return timedelta(minutes=get_settings().ACCESS_TOKEN_EXPIRE_MINUTES)


@router.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new researcher account and return JWT access token",
    tags=["Auth"],
)
async def register(body: RegisterRequest, request: Request):
    """
    Register a new user with bcrypt-hashed password and return JWT Bearer token.
    """
    store = get_document_store()
    ip = request.client.host if request.client else "127.0.0.1"

    if not store.get_system_settings().get("security", {}).get("allowPublicRegistration", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public registration is disabled. Please contact an administrator.",
        )

    existing = store.get_user_by_email(body.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email already registered: {body.email}",
        )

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
            # Public sign-up can never self-assign admin privileges.
            role=body.role if body.role in ("lecturer", "student") else "lecturer",
            department=body.department or "Faculty of Information Technology",
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    store.log_audit(
        action="REGISTER",
        user_id=new_user.id,
        user_name=new_user.name,
        target_type="USER",
        target_id=new_user.id,
        target_label=new_user.name,
        detail="New user account registered",
        ip=ip,
    )

    access_token = create_access_token(
        data={"sub": new_user.id, "email": new_user.email, "role": new_user.role},
        expires_delta=_token_ttl(store),
    )
    return new_user.to_response(access_token=access_token)


@router.get(
    "/auth/me",
    response_model=UserResponse,
    summary="Get current authenticated user profile",
    tags=["Auth"],
)
async def get_current_user_profile(
    current_user: UserResponse = Depends(get_current_user),
):
    """Return currently authenticated user profile from verified JWT Bearer token."""
    return current_user

