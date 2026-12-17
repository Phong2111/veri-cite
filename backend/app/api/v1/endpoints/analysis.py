"""
Analysis endpoints — documents, history, settings, auth with real JWT.
"""

from datetime import datetime, timedelta, timezone
import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from pydantic import BaseModel

logger = logging.getLogger(__name__)

from backend.app.api.deps import (
    get_current_user,
    get_document_store,
    get_user_settings_response,
)
from backend.app.core.config import get_settings
from backend.app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from backend.app.services import runtime_config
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
    summary="Get analysis settings for the authenticated user",
    tags=["Settings"],
)
async def get_user_settings(
    current_user: UserResponse = Depends(get_current_user),
):
    """Return current per-user analysis & notification preferences backed by SQLite."""
    return get_user_settings_response(current_user.id)


class SettingsUpdateRequest(BaseModel):
    citationStyle: Optional[str] = None
    similarityThreshold: Optional[Any] = None
    notifyOnComplete: Optional[Any] = None
    emailNotification: Optional[Any] = None
    language: Optional[str] = None
    resetToDefaults: Optional[bool] = False


@router.put(
    "/settings",
    response_model=SettingsResponse,
    summary="Update analysis settings for the authenticated user",
    tags=["Settings"],
)
async def update_settings(
    body: SettingsUpdateRequest,
    request: Request,
    current_user: UserResponse = Depends(get_current_user),
):
    """Validate and persist per-user analysis & notification settings to SQLite."""
    store = get_document_store()
    ip = request.client.host if request.client else "127.0.0.1"

    if body.resetToDefaults:
        store.update_user_settings(current_user.id, {}, reset_to_defaults=True)
        store.log_audit(
            action="UPDATE_USER_SETTINGS",
            user_id=current_user.id,
            user_name=current_user.name,
            target_type="USER",
            target_id=current_user.id,
            target_label=current_user.name,
            detail="Reset analysis preferences to system defaults",
            ip=ip,
        )
        return get_user_settings_response(current_user.id)

    updates: Dict[str, Any] = {}

    if body.citationStyle is not None:
        style_norm = str(body.citationStyle).strip().upper()
        if style_norm not in ("AUTO", "UNKNOWN", "APA", "IEEE"):
            raise HTTPException(
                status_code=422,
                detail="citationStyle must be AUTO, UNKNOWN, APA, or IEEE",
            )
        updates["citationStyle"] = "UNKNOWN" if style_norm == "AUTO" else style_norm

    if body.similarityThreshold is not None:
        raw_thr = body.similarityThreshold
        if isinstance(raw_thr, bool) or not isinstance(raw_thr, (int, float)):
            raise HTTPException(
                status_code=422,
                detail=(
                    f"similarityThreshold must be a number between "
                    f"{runtime_config.SIMILARITY_MIN} and {runtime_config.SIMILARITY_MAX}"
                ),
            )
        thr_val = float(raw_thr)
        if not (runtime_config.SIMILARITY_MIN <= thr_val <= runtime_config.SIMILARITY_MAX):
            raise HTTPException(
                status_code=422,
                detail=(
                    f"similarityThreshold must be a number between "
                    f"{runtime_config.SIMILARITY_MIN} and {runtime_config.SIMILARITY_MAX}"
                ),
            )
        updates["similarityThreshold"] = round(thr_val, 3)

    if body.notifyOnComplete is not None:
        if not isinstance(body.notifyOnComplete, bool):
            raise HTTPException(
                status_code=422,
                detail="notifyOnComplete must be a boolean",
            )
        updates["notifyOnComplete"] = body.notifyOnComplete

    if body.emailNotification is not None:
        if not isinstance(body.emailNotification, bool):
            raise HTTPException(
                status_code=422,
                detail="emailNotification must be a boolean",
            )
        updates["emailNotification"] = body.emailNotification

    if body.language is not None:
        lang_norm = str(body.language).strip().lower()
        if lang_norm not in ("vi", "en"):
            raise HTTPException(
                status_code=422,
                detail="language must be 'vi' or 'en'",
            )
        updates["language"] = lang_norm

    if updates:
        store.update_user_settings(current_user.id, updates)
        store.log_audit(
            action="UPDATE_USER_SETTINGS",
            user_id=current_user.id,
            user_name=current_user.name,
            target_type="USER",
            target_id=current_user.id,
            target_label=current_user.name,
            detail=f"Updated user settings: {updates}",
            ip=ip,
        )

    return get_user_settings_response(current_user.id)


# ─── Real JWT Authentication ────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str
    remember_me: bool = True


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: Optional[str] = "lecturer"
    department: Optional[str] = "Faculty of Information Technology"
    remember_me: bool = True


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None


def _refresh_expires_iso(remember_me: bool = True) -> str:
    days = get_settings().REFRESH_TOKEN_EXPIRE_DAYS if remember_me else 1
    return (datetime.now(timezone.utc) + timedelta(days=max(1, days))).isoformat()


def _issue_refresh_token(store, user_id: str, request: Request, remember_me: bool = True) -> str:
    raw_token = generate_refresh_token()
    ip = request.client.host if request.client else "127.0.0.1"
    user_agent = (request.headers.get("user-agent") or "")[:255] or None
    store.create_refresh_token(
        user_id=user_id,
        token_hash=hash_refresh_token(raw_token),
        expires_at=_refresh_expires_iso(remember_me=remember_me),
        ip=ip,
        user_agent=user_agent,
    )
    return raw_token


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
    refresh_token = _issue_refresh_token(store, user.id, request, remember_me=body.remember_me)
    return user.to_response(access_token=access_token, refresh_token=refresh_token)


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
    refresh_token = _issue_refresh_token(store, new_user.id, request, remember_me=body.remember_me)
    return new_user.to_response(access_token=access_token, refresh_token=refresh_token)


@router.post(
    "/auth/refresh",
    response_model=UserResponse,
    summary="Rotate refresh token and issue a fresh JWT access token for auto-login",
    tags=["Auth"],
)
async def refresh_session(body: RefreshTokenRequest, request: Request):
    """
    Exchange a valid persistent refresh token for a fresh JWT access token and rotated refresh token.
    Allows returning users to resume their session seamlessly without re-entering credentials.
    """
    raw_token = (body.refresh_token or "").strip()
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    store = get_document_store()
    ip = request.client.host if request.client else "127.0.0.1"
    user_agent = (request.headers.get("user-agent") or "")[:255] or None

    new_refresh_token = generate_refresh_token()
    user, err = store.consume_and_rotate_refresh_token(
        old_token_hash=hash_refresh_token(raw_token),
        new_token_hash=hash_refresh_token(new_refresh_token),
        new_expires_at=_refresh_expires_iso(remember_me=True),
        ip=ip,
        user_agent=user_agent,
    )

    if err == "locked":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is locked. Please contact administrator.",
        )
    if err or not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=_token_ttl(store),
    )
    return user.to_response(access_token=access_token, refresh_token=new_refresh_token)


@router.post(
    "/auth/logout",
    response_model=Dict[str, str],
    summary="Revoke refresh token and terminate persistent auto-login session",
    tags=["Auth"],
)
async def logout_session(body: Optional[LogoutRequest] = Body(default=None)):
    """Revoke the provided refresh token in SQLite. Succeeds even if access token is expired."""
    raw_token = (body.refresh_token or "").strip() if body and body.refresh_token else ""
    if raw_token:
        store = get_document_store()
        store.revoke_refresh_token(hash_refresh_token(raw_token))
    return {"message": "Signed out successfully"}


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


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    department: Optional[str] = None


class PasswordChangeRequest(BaseModel):
    currentPassword: str
    newPassword: str


@router.put(
    "/auth/me",
    response_model=UserResponse,
    summary="Update current authenticated user profile",
    tags=["Auth"],
)
async def update_current_user_profile(
    body: ProfileUpdateRequest,
    request: Request,
    current_user: UserResponse = Depends(get_current_user),
):
    """Persist name, email, and department changes for the signed-in user and re-issue JWT."""
    store = get_document_store()
    existing = store.get_user_by_id(current_user.id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found",
        )

    updates: Dict[str, Any] = {}
    if body.name is not None:
        clean_name = body.name.strip()
        if not clean_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Name cannot be empty",
            )
        updates["name"] = clean_name

    if body.email is not None:
        clean_email = body.email.strip().lower()
        local, sep, domain = clean_email.partition("@")
        if not sep or not local or "." not in domain or domain.startswith(".") or domain.endswith("."):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please enter a valid email address",
            )
        updates["email"] = clean_email

    if body.department is not None:
        updates["department"] = body.department.strip()

    try:
        updated = store.update_user(current_user.id, updates) if updates else existing
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found",
        )

    ip = request.client.host if request.client else "127.0.0.1"
    if updates:
        store.log_audit(
            action="UPDATE_PROFILE",
            user_id=updated.id,
            user_name=updated.name,
            target_type="USER",
            target_id=updated.id,
            target_label=updated.name,
            detail=f"Updated profile fields: {sorted(updates.keys())}",
            ip=ip,
        )

    access_token = create_access_token(
        data={"sub": updated.id, "email": updated.email, "role": updated.role},
        expires_delta=_token_ttl(store),
    )
    return updated.to_response(access_token=access_token)


@router.put(
    "/auth/password",
    response_model=Dict[str, str],
    summary="Change password for the currently authenticated user",
    tags=["Auth"],
)
async def change_current_user_password(
    body: PasswordChangeRequest,
    request: Request,
    current_user: UserResponse = Depends(get_current_user),
):
    """Verify current password and update bcrypt password hash in SQLite."""
    store = get_document_store()
    user = store.get_user_by_id(current_user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found",
        )

    if not verify_password(body.currentPassword, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    if len(body.newPassword) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 6 characters long",
        )

    if body.newPassword == body.currentPassword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password",
        )

    store.update_password(user.id, hash_password(body.newPassword))
    store.revoke_all_user_refresh_tokens(user.id)
    new_access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role},
        expires_delta=_token_ttl(store),
    )
    new_refresh_token = _issue_refresh_token(store, user.id, request, remember_me=True)
    ip = request.client.host if request.client else "127.0.0.1"
    store.log_audit(
        action="CHANGE_PASSWORD",
        user_id=user.id,
        user_name=user.name,
        target_type="USER",
        target_id=user.id,
        target_label=user.name,
        detail="User changed account password",
        ip=ip,
    )
    return {
        "message": "Password updated successfully",
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
    }

