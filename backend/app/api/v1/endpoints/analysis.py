"""
Analysis endpoints — documents, history, settings, auth (mock).
"""

from typing import List

from fastapi import APIRouter
from pydantic import BaseModel

from backend.app.api.deps import (
    get_document_list,
    get_mutable_settings,
    set_mutable_settings,
)
from backend.app.schemas.api_response import (
    DocumentListItem,
    SettingsResponse,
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
async def list_documents():
    """Return list of all previously analyzed documents (most recent first)."""
    return get_document_list()


@router.get(
    "/documents/{document_id}",
    response_model=DocumentListItem,
    summary="Get a single analyzed document by ID",
    tags=["Documents"],
)
async def get_document(document_id: str):
    """
    Return a single document list entry by ID.

    BUG-013 FIX: Frontend calls GET /documents/{id} but this endpoint
    was previously missing, causing 404/405 errors.
    """
    from fastapi import HTTPException
    doc_list = get_document_list()
    for doc in doc_list:
        if doc.id == document_id:
            return doc
    # Also check report store — report id == document id in current design
    from backend.app.api.deps import get_report_store
    store = get_report_store()
    if document_id in store:
        report = store[document_id]
        return DocumentListItem(
            id=report.id,
            filename=report.filename,
            fileSize=report.fileSize,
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
async def get_history():
    """Return complete audit trail of all analyzed student essays."""
    return get_document_list()


# ─── Settings ───────────────────────────────────────────────────────────────

@router.get(
    "/settings",
    response_model=SettingsResponse,
    summary="Get analysis settings",
    tags=["Settings"],
)
async def get_settings():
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
async def update_settings(body: SettingsUpdateRequest):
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


# ─── Auth (Mock for thesis demo) ───────────────────────────────────────────

_DEMO_USER = UserResponse(
    id="user-001",
    name="Vo Hoang Phong",
    email="phong.vo@university.edu",
    avatar="https://ui-avatars.com/api/?name=Vo+Hoang+Phong&background=2563eb&color=fff&size=128",
    role="lecturer",
    department="Faculty of Information Technology",
)


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


@router.post(
    "/auth/login",
    response_model=UserResponse,
    summary="Login (demo mode)",
    tags=["Auth"],
)
async def login(body: LoginRequest):
    """Mock login — always succeeds for thesis demo."""
    return UserResponse(
        **{**_DEMO_USER.model_dump(), "email": body.email}
    )


@router.post(
    "/auth/register",
    response_model=UserResponse,
    summary="Register (demo mode)",
    tags=["Auth"],
)
async def register(body: RegisterRequest):
    """Mock register — always succeeds for thesis demo."""
    return UserResponse(
        **{**_DEMO_USER.model_dump(), "name": body.name, "email": body.email}
    )


@router.get(
    "/auth/me",
    response_model=UserResponse,
    summary="Get current user (demo mode)",
    tags=["Auth"],
)
async def get_current_user():
    """Return demo user profile."""
    return _DEMO_USER
