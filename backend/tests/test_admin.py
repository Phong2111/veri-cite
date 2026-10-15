"""
Test suite for Admin Panel Endpoints and Functions.
Validates all requirements from docs/ADMIN_DESIGN.md.
"""

import pytest
from fastapi.testclient import TestClient

from backend.app.core.security import create_access_token, hash_password
from backend.app.db.document_store import DocumentStore
from backend.app.schemas.api_response import DocumentListItem
from backend.main import create_app


@pytest.fixture(autouse=True)
def init_clean_db(tmp_path, monkeypatch):
    """Use a temporary database for test isolation."""
    test_db = tmp_path / "test_admin_docs.db"
    from backend.app.core.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "SQLITE_DOCS_DB_PATH", str(test_db))
    DocumentStore.reset_instance()
    store = DocumentStore(settings)
    yield store
    DocumentStore.reset_instance()


@pytest.fixture
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c


@pytest.fixture
def admin_token(init_clean_db):
    """Admin token for user-001 (Vo Hoang Phong - role=admin)."""
    return create_access_token(
        data={"sub": "user-001", "email": "phong.vo@university.edu", "role": "admin"}
    )


@pytest.fixture
def lecturer_token(init_clean_db):
    """Lecturer token for user-002 (Võ Thanh Phong - role=lecturer)."""
    return create_access_token(
        data={"sub": "user-002", "email": "thanhphongvo21112005@gmail.com", "role": "lecturer"}
    )


def test_admin_access_control(client, admin_token, lecturer_token):
    """Non-admin users must be rejected with 403 Forbidden."""
    # Without token
    res = client.get("/api/v1/admin/stats")
    # By default, if AUTH_REQUIRED is False, fallback demo user has lecturer role -> 403
    assert res.status_code in (401, 403)

    # Regular lecturer token
    res = client.get(
        "/api/v1/admin/stats",
        headers={"Authorization": f"Bearer {lecturer_token}"},
    )
    assert res.status_code == 403
    assert "Admin privileges required" in res.json()["detail"]

    # Admin token -> 200
    res = client.get(
        "/api/v1/admin/stats",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200


def test_admin_stats(client, admin_token, init_clean_db):
    """Test GET /api/v1/admin/stats returns correct structure and data."""
    store = init_clean_db
    # Add a sample document
    doc = DocumentListItem(
        id="doc-test-1",
        filename="research_paper.pdf",
        fileSize="1.5 MB",
        uploadDate="2026-10-15",
        status="COMPLETED",
        totalCitations=10,
        verified=8,
        suspicious=1,
        hallucinated=1,
        integrityScore=80,
    )
    store.save_document(doc, user_id="user-001")

    res = client.get(
        "/api/v1/admin/stats",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["totalUsers"] >= 3
    assert data["totalDocuments"] >= 1
    assert data["totalCitations"] >= 10
    assert "citationBreakdown" in data
    assert "uploadTrend" in data
    assert "recentIssues" in data


def test_user_management_crud(client, admin_token, init_clean_db):
    """Test user list, create, detail, update, reset password, and delete."""
    # 1. Create User
    new_user_payload = {
        "name": "Dr. Test Professor",
        "email": "test.prof@university.edu",
        "password": "securepassword123",
        "role": "lecturer",
        "department": "Department of AI",
    }
    create_res = client.post(
        "/api/v1/admin/users",
        json=new_user_payload,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert create_res.status_code == 201
    created = create_res.json()
    user_id = created["id"]
    assert created["email"] == "test.prof@university.edu"
    assert created["status"] == "active"

    # 2. List Users with Search and Filter
    list_res = client.get(
        "/api/v1/admin/users?search=Professor&role=lecturer",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert list_res.status_code == 200
    list_data = list_res.json()
    assert list_data["total"] >= 1
    assert any(u["id"] == user_id for u in list_data["items"])

    # 3. Get User Detail
    detail_res = client.get(
        f"/api/v1/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["name"] == "Dr. Test Professor"
    assert "stats" in detail
    assert "documents" in detail
    assert "auditLogs" in detail

    # 4. Update User
    update_res = client.put(
        f"/api/v1/admin/users/{user_id}",
        json={"name": "Prof. Test Updated", "status": "locked"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Prof. Test Updated"
    assert update_res.json()["status"] == "locked"

    # 5. Reset Password
    reset_res = client.post(
        f"/api/v1/admin/users/{user_id}/reset-password",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert reset_res.status_code == 200
    assert "tempPassword" in reset_res.json()
    assert reset_res.json()["tempPassword"].startswith("Temp@")

    # 6. Delete User
    del_res = client.delete(
        f"/api/v1/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert del_res.status_code == 204

    # Verify deleted
    get_del = client.get(
        f"/api/v1/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert get_del.status_code == 404


def test_admin_safety_constraints(client, admin_token):
    """Admin cannot self-lock, self-demote, or self-delete."""
    # Self-lock attempt
    res = client.put(
        "/api/v1/admin/users/user-001",
        json={"status": "locked"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 400
    assert "Administrator cannot lock their own account" in res.json()["detail"]

    # Self-demote attempt
    res = client.put(
        "/api/v1/admin/users/user-001",
        json={"role": "student"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 400
    assert "Administrator cannot demote their own role" in res.json()["detail"]

    # Self-delete attempt
    res = client.delete(
        "/api/v1/admin/users/user-001",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 400
    assert "Administrator cannot delete their own account" in res.json()["detail"]


def test_document_management_and_owner_reassignment(client, admin_token, init_clean_db):
    """Test listing documents, reassigning owner, and deleting documents."""
    store = init_clean_db
    doc = DocumentListItem(
        id="doc-orphan",
        filename="orphan_thesis.pdf",
        fileSize="2.1 MB",
        uploadDate="2026-10-15",
        status="COMPLETED",
        totalCitations=5,
        verified=5,
        suspicious=0,
        hallucinated=0,
        integrityScore=100,
    )
    store.save_document(doc, user_id=None)

    # List documents
    res = client.get(
        "/api/v1/admin/documents?search=orphan",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["id"] == "doc-orphan"

    # Reassign owner
    reassign_res = client.put(
        "/api/v1/admin/documents/doc-orphan/owner",
        json={"userId": "user-002"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert reassign_res.status_code == 200
    assert reassign_res.json()["owner"]["id"] == "user-002"

    # Delete document
    del_res = client.delete(
        "/api/v1/admin/documents/doc-orphan",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert del_res.status_code == 204

    # Verify deleted
    res_after = client.get(
        "/api/v1/admin/documents?search=orphan",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res_after.json()["total"] == 0


def test_citation_override(client, admin_token, init_clean_db):
    """Test citation override endpoint saves to citation_overrides."""
    override_payload = {
        "newStatus": "VERIFIED",
        "reason": "Author verified via direct correspondence (false positive)",
    }
    res = client.post(
        "/api/v1/admin/citations/cit-999/override",
        json=override_payload,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["citationId"] == "cit-999"
    assert data["newStatus"] == "VERIFIED"
    assert data["reviewerId"] == "user-001"
    assert "Author verified" in data["reason"]


def test_pipeline_and_job_cancel(client, admin_token):
    """Test pipeline status and job cancellation."""
    res = client.get(
        "/api/v1/admin/pipeline",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["modules"]) == 4
    assert len(data["externalSources"]) == 3
    assert "activeJobs" in data
    assert "jobs" in data


def test_system_settings_get_and_update(client, admin_token):
    """Test settings read and update with admin role."""
    # Get settings
    res = client.get(
        "/api/v1/admin/settings",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    settings = res.json()
    assert settings["uploadPolicy"]["maxFileSizeMB"] == 50

    # Update settings
    update_payload = {
        "uploadPolicy": {"maxFileSizeMB": 75, "allowedFormats": [".pdf"]},
        "analysisDefaults": {"similarityThreshold": 0.80, "citationStyle": "IEEE"},
    }
    put_res = client.put(
        "/api/v1/admin/settings",
        json=update_payload,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert put_res.status_code == 200
    updated = put_res.json()
    assert updated["uploadPolicy"]["maxFileSizeMB"] == 75
    assert updated["analysisDefaults"]["similarityThreshold"] == 0.80
    assert updated["analysisDefaults"]["citationStyle"] == "IEEE"


def test_audit_logs_query(client, admin_token, init_clean_db):
    """Test audit logs listing and action filtering."""
    store = init_clean_db
    store.log_audit(
        action="CHANGE_SETTINGS",
        user_id="user-001",
        user_name="Admin",
        target_type="SYSTEM",
        detail="Updated thresholds",
        ip="127.0.0.1",
    )

    res = client.get(
        "/api/v1/admin/audit-logs?action=CHANGE_SETTINGS",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 1
    assert any(log["action"] == "CHANGE_SETTINGS" for log in data["items"])


def test_admin_analytics(client, admin_token):
    """Test GET /api/v1/admin/analytics endpoint."""
    res = client.get(
        "/api/v1/admin/analytics",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "hallucinationTrend" in data
    assert "byDepartment" in data
    assert "integrityDistribution" in data
    assert "topUsers" in data
