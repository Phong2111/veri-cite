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
    from backend.app.services import runtime_config
    from backend.app.services.job_manager import JobManager

    settings = get_settings()
    monkeypatch.setattr(settings, "SQLITE_DOCS_DB_PATH", str(test_db))
    monkeypatch.setattr(settings, "SQLITE_CACHE_DB_PATH", str(tmp_path / "test_admin_cache.db"))
    monkeypatch.setattr(settings, "SQLITE_VN_INDEX_DB_PATH", str(tmp_path / "test_admin_vn_index.db"))
    monkeypatch.setattr(settings, "PREWARM_MODELS", False)

    # Admin settings are applied to the shared Settings object at runtime → restore afterwards.
    managed = {k: getattr(settings, k) for k in runtime_config._MANAGED_KEYS}
    monkeypatch.setattr(runtime_config, "_env_defaults", dict(managed))

    DocumentStore.reset_instance()
    JobManager.reset_instance()
    store = DocumentStore(settings)
    yield store
    for key, value in managed.items():
        setattr(settings, key, value)
    JobManager.reset_instance()
    DocumentStore.reset_instance()


@pytest.fixture
def client():
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def _test_lifespan(app):
        from backend.app.api.deps import get_document_store
        from backend.app.services.job_manager import get_job_manager
        from backend.app.services.runtime_config import apply_runtime_settings

        apply_runtime_settings(get_document_store().get_system_settings())
        get_job_manager().restore_from_store()
        yield

    app = create_app(lifespan_override=_test_lifespan)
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
    """Lecturer token for user-002 (role=lecturer)."""
    return create_access_token(
        data={"sub": "user-002", "email": "lecturer@university.edu", "role": "lecturer"}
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
    assert len(data["externalSources"]) == 6
    src_names = {s["name"] for s in data["externalSources"]}
    assert {"vjol_local", "crossref", "openalex", "semanticscholar", "doaj", "core"} <= src_names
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


# ─── Helpers ──────────────────────────────────────────────────────────────────


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def _doc(doc_id, filename="paper.pdf", **kw):
    base = dict(
        id=doc_id,
        filename=filename,
        fileSize="1 MB",
        uploadDate="2026-10-15",
        status="COMPLETED",
        totalCitations=4,
        verified=3,
        suspicious=1,
        hallucinated=0,
        integrityScore=85,
    )
    base.update(kw)
    return DocumentListItem(**base)


# ─── Settings are applied to the running system ──────────────────────────────


def test_settings_are_applied_to_runtime(client, admin_token):
    from backend.app.core.config import get_settings

    cfg = get_settings()
    env_mailto = cfg.OPENALEX_MAILTO
    env_s2_key = cfg.SEMANTIC_SCHOLAR_API_KEY

    res = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={
            "analysisDefaults": {"similarityThreshold": 0.6, "citationStyle": "IEEE"},
            "integrations": {
                "openAlexMailto": "ops@uni.edu",
                "semanticScholarApiKey": "s2-secret-key-123456",
            },
        },
    )
    assert res.status_code == 200
    masked = res.json()["integrations"]["semanticScholarApiKey"]
    assert masked != "s2-secret-key-123456" and "..." in masked
    assert cfg.SIMILARITY_THRESHOLD == 0.6
    assert cfg.DEFAULT_CITATION_STYLE == "IEEE"
    assert cfg.OPENALEX_MAILTO == "ops@uni.edu"
    assert cfg.CROSSREF_MAILTO == "ops@uni.edu"
    assert cfg.SEMANTIC_SCHOLAR_API_KEY == "s2-secret-key-123456"

    # Sending the masked key back unchanged must not overwrite the real key
    res = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={"integrations": {"openAlexMailto": "ops@uni.edu", "semanticScholarApiKey": masked}},
    )
    assert res.status_code == 200
    assert cfg.SEMANTIC_SCHOLAR_API_KEY == "s2-secret-key-123456"

    # Clearing the values falls back to the environment defaults
    res = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={
            "analysisDefaults": {"citationStyle": "UNKNOWN"},
            "integrations": {"openAlexMailto": "", "semanticScholarApiKey": ""},
        },
    )
    assert res.status_code == 200
    assert cfg.OPENALEX_MAILTO == env_mailto
    assert cfg.SEMANTIC_SCHOLAR_API_KEY == env_s2_key
    assert cfg.DEFAULT_CITATION_STYLE == "UNKNOWN"


@pytest.mark.parametrize(
    "payload",
    [
        {"analysisDefaults": {"similarityThreshold": 0.05}},
        {"analysisDefaults": {"similarityThreshold": 0.95}},
        {"analysisDefaults": {"similarityThreshold": "high"}},
        {"analysisDefaults": {"multilingualSimilarityThreshold": 0.1}},
        {"analysisDefaults": {"multilingualSimilarityThreshold": True}},
        {"analysisDefaults": {"multilingualNliEnabled": "yes"}},
        {"analysisDefaults": {"citationStyle": "MLA"}},
        {"integrations": {"openAlexMailto": "not-an-email"}},
        {"integrations": {"vnLocalEnabled": "no"}},
        {"integrations": {"doajEnabled": 1}},
        {"uploadPolicy": {"maxFileSizeMB": 0}},
        {"security": {"jwtExpireMinutes": 1}},
    ],
)
def test_settings_validation_rejects_bad_values(client, admin_token, payload):
    res = client.put("/api/v1/admin/settings", headers=_auth(admin_token), json=payload)
    assert res.status_code == 400


def test_settings_response_reports_smtp_status(client, admin_token, monkeypatch):
    from backend.app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "SMTP_HOST", "")
    res = client.get("/api/v1/admin/settings", headers=_auth(admin_token))
    assert res.json()["smtpConfigured"] is False
    monkeypatch.setattr(get_settings(), "SMTP_HOST", "smtp.example.org")
    res = client.get("/api/v1/admin/settings", headers=_auth(admin_token))
    assert res.json()["smtpConfigured"] is True


def test_apply_runtime_settings_reconfigures_live_pipeline(monkeypatch):
    from types import SimpleNamespace

    from backend.app.api import deps
    from backend.app.core.config import get_settings
    from backend.app.services import runtime_config

    hits = []
    monkeypatch.setattr(deps, "_pipeline_service", SimpleNamespace(reconfigure=lambda: hits.append(1)))
    effective = runtime_config.apply_runtime_settings(
        {"analysisDefaults": {"similarityThreshold": 0.5, "citationStyle": "APA"}, "integrations": {}}
    )
    assert hits == [1]
    assert get_settings().SIMILARITY_THRESHOLD == 0.5
    assert effective["DEFAULT_CITATION_STYLE"] == "APA"
    assert "SEMANTIC_SCHOLAR_API_KEY" not in effective  # never expose the key


def test_pipeline_reconfigure_propagates_threshold_and_clients():
    from types import SimpleNamespace

    from backend.app.services.pipeline_service import DocumentPipelineService

    calls = []

    def client(name):
        return SimpleNamespace(reconfigure=lambda: calls.append(name))

    fake = SimpleNamespace(
        settings=SimpleNamespace(SIMILARITY_THRESHOLD=0.7),
        similarity_checker=SimpleNamespace(_threshold_low=0.45),
        decision_engine=SimpleNamespace(rule_engine=SimpleNamespace(sim_low_threshold=0.45)),
        verification_service=SimpleNamespace(
            _crossref=client("crossref"),
            _semantic_scholar=client("s2"),
            _openalex=client("openalex"),
        ),
    )
    DocumentPipelineService.reconfigure(fake)
    assert fake.similarity_checker._threshold_low == 0.7
    assert fake.decision_engine.rule_engine.sim_low_threshold == 0.7
    assert calls == ["crossref", "s2", "openalex"]


def test_configured_default_citation_style_helper():
    from types import SimpleNamespace

    from backend.app.schemas.citation import CitationStyle
    from backend.app.services.pipeline_service import DocumentPipelineService

    def style(value):
        fake = SimpleNamespace(settings=SimpleNamespace(DEFAULT_CITATION_STYLE=value))
        return DocumentPipelineService._configured_default_style(fake)

    assert style("apa") == CitationStyle.APA
    assert style("IEEE") == CitationStyle.IEEE
    assert style("UNKNOWN") is None  # Auto-detect keeps the previous behaviour
    assert style("") is None


def test_api_clients_reconfigure_identity():
    from backend.app.core.config import Settings
    from backend.app.modules.validator.crossref_client import CrossRefClient
    from backend.app.modules.validator.openalex_client import OpenAlexClient
    from backend.app.modules.validator.semantic_scholar import SemanticScholarClient

    s = Settings(OPENALEX_MAILTO="old@x.org", CROSSREF_MAILTO="old@x.org", SEMANTIC_SCHOLAR_API_KEY="")
    openalex, crossref, s2 = OpenAlexClient(s), CrossRefClient(s), SemanticScholarClient(s)
    unauth_rate = s2._rate_limit
    assert "x-api-key" not in s2._headers

    s.OPENALEX_MAILTO = "new@x.org"
    s.CROSSREF_MAILTO = "new@x.org"
    s.SEMANTIC_SCHOLAR_API_KEY = "k-12345"
    for c in (openalex, crossref, s2):
        c.reconfigure()

    assert "new@x.org" in openalex._headers["User-Agent"]
    assert "new@x.org" in crossref._headers["User-Agent"]
    assert s2._headers["x-api-key"] == "k-12345"
    assert s2._rate_limit == s.SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT
    assert s2._rate_limit > unauth_rate  # key raises the Semantic Scholar rate limit safely


def test_old_seed_settings_are_migrated_but_tuned_values_kept(tmp_path, monkeypatch):
    import json
    import sqlite3

    from backend.app.core.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "SQLITE_DOCS_DB_PATH", str(tmp_path / "old_seed.db"))
    DocumentStore.reset_instance()
    DocumentStore(settings)

    conn = sqlite3.connect(str(settings.docs_db_path))
    conn.execute(
        "UPDATE system_settings SET value=? WHERE key='analysisDefaults'",
        (json.dumps({"similarityThreshold": 0.75, "citationStyle": "APA"}),),
    )
    conn.execute(
        "UPDATE system_settings SET value=? WHERE key='integrations'",
        (json.dumps({"openAlexMailto": "admin@vericite.edu", "semanticScholarApiKey": ""}),),
    )
    conn.commit()
    conn.close()

    DocumentStore.reset_instance()
    migrated = DocumentStore(settings).get_system_settings()
    assert migrated["analysisDefaults"] == {
        "similarityThreshold": 0.45,
        "citationStyle": "UNKNOWN",
        "multilingualSimilarityThreshold": 0.42,
        "multilingualNliEnabled": False,
    }
    assert migrated["integrations"]["openAlexMailto"] == ""

    # A value tuned by the admin must survive the next restart
    store = DocumentStore(settings)
    store.update_system_settings({"analysisDefaults": {"similarityThreshold": 0.7, "citationStyle": "IEEE"}})
    DocumentStore.reset_instance()
    kept = DocumentStore(settings).get_system_settings()
    assert kept["analysisDefaults"]["similarityThreshold"] == 0.7
    assert kept["analysisDefaults"]["citationStyle"] == "IEEE"


# ─── Persistent background jobs ──────────────────────────────────────────────


def test_jobs_persist_and_restore_after_restart(init_clean_db):
    from backend.app.services.job_manager import JobManager

    store = init_clean_db
    mgr = JobManager(max_workers=1)

    done = mgr.create_job("done.pdf", "1 KB", user_id="user-002")
    mgr.update_progress(done.job_id, "verify", 40, "working")
    mgr.set_completed(done.job_id, {"id": "doc-xyz", "integrityScore": 91})

    running = mgr.create_job("running.pdf", "1 KB", user_id="user-002")
    mgr.update_progress(running.job_id, "verify", 30, "working")

    rows = {r["job_id"]: r for r in store.load_recent_jobs()}
    assert rows[done.job_id]["status"] == "completed"
    assert rows[done.job_id]["document_id"] == "doc-xyz"
    assert rows[running.job_id]["status"] == "processing"

    # Simulate a server restart with a brand-new in-memory manager
    fresh = JobManager(max_workers=1)
    assert fresh.restore_from_store() == 2
    restored_done = fresh.get_job(done.job_id)
    assert restored_done.status == "completed" and restored_done.document_id == "doc-xyz"
    interrupted = fresh.get_job(running.job_id)
    assert interrupted.status == "failed"
    assert "restart" in (interrupted.error or "").lower()


def test_restored_jobs_appear_in_admin_pipeline(client, admin_token, init_clean_db):
    from backend.app.services.job_manager import JobManager

    mgr = JobManager.get_instance()
    job = mgr.create_job("history.pdf", "1 KB", user_id="user-002")
    mgr.set_completed(job.job_id, {"id": "doc-hist", "integrityScore": 70})

    JobManager.reset_instance()
    JobManager.get_instance().restore_from_store()

    res = client.get("/api/v1/admin/pipeline", headers=_auth(admin_token))
    assert res.status_code == 200
    items = {j["id"]: j for j in res.json()["jobs"]}
    assert items[job.job_id]["documentId"] == "doc-hist"
    assert items[job.job_id]["status"] == "completed"


def test_cancel_job_semantics(client, admin_token):
    from backend.app.services.job_manager import JobCancelled, JobManager

    mgr = JobManager.get_instance()
    job = mgr.create_job("c.pdf", "1 KB", user_id="user-002")

    res = client.post(f"/api/v1/admin/jobs/{job.job_id}/cancel", headers=_auth(admin_token))
    assert res.status_code == 204

    # The worker must stop, and a cancelled job can never flip back to completed
    with pytest.raises(JobCancelled):
        mgr.update_progress(job.job_id, "verify", 50)
    mgr.set_completed(job.job_id, {"id": "late-result"})
    mgr.set_failed(job.job_id, "late failure")
    assert mgr.get_job(job.job_id).status == "cancelled"

    # Already-finished / unknown jobs cannot be cancelled
    assert client.post(f"/api/v1/admin/jobs/{job.job_id}/cancel", headers=_auth(admin_token)).status_code == 404
    assert client.post("/api/v1/admin/jobs/job-nope/cancel", headers=_auth(admin_token)).status_code == 404


# ─── Notifications ───────────────────────────────────────────────────────────


def test_job_outcome_creates_in_app_notifications(client, init_clean_db, lecturer_token):
    from backend.app.services.job_manager import JobManager

    store = init_clean_db
    mgr = JobManager.get_instance()

    ok_job = mgr.create_job("ok.pdf", "1 KB", user_id="user-002")
    mgr.set_completed(ok_job.job_id, {"id": "doc-ok", "integrityScore": 88})
    bad_job = mgr.create_job("bad.pdf", "1 KB", user_id="user-002")
    mgr.set_failed(bad_job.job_id, "boom")

    res = client.get("/api/v1/notifications", headers=_auth(lecturer_token))
    assert res.status_code == 200
    data = res.json()
    assert data["unreadCount"] == 2
    kinds = {n["type"]: n for n in data["items"]}
    assert "88" in kinds["analysis_complete"]["message"]
    assert kinds["analysis_complete"]["documentId"] == "doc-ok"
    assert "boom" in kinds["analysis_failed"]["message"]

    res = client.post("/api/v1/notifications/read", headers=_auth(lecturer_token), json={})
    assert res.status_code == 200 and res.json()["unreadCount"] == 0

    # Other users never see these notifications
    assert store.list_notifications("user-001") == []


def test_notifications_respect_admin_setting(client, init_clean_db, lecturer_token):
    from backend.app.services.job_manager import JobManager

    store = init_clean_db
    store.update_system_settings({"notifications": {"notifyOnComplete": False}})
    job = JobManager.get_instance().create_job("quiet.pdf", "1 KB", user_id="user-002")
    JobManager.get_instance().set_completed(job.job_id, {"id": "doc-quiet", "integrityScore": 50})
    assert store.count_unread_notifications("user-002") == 0


def test_email_only_when_enabled_and_smtp_configured(init_clean_db, monkeypatch):
    import threading

    from backend.app.core.config import get_settings
    from backend.app.services import notification_service as ns

    store = init_clean_db
    sent = threading.Event()
    captured = {}

    def fake_send(to_addr, subject, body):
        captured.update(to=to_addr, subject=subject, body=body)
        sent.set()
        return True

    monkeypatch.setattr(ns, "_send_email", fake_send)
    cfg = get_settings()

    monkeypatch.setattr(cfg, "SMTP_HOST", "")
    ns.notify_job_outcome("user-002", "a.pdf", True, document_id="d1", integrity_score=70)
    assert not sent.wait(0.3), "no email without SMTP_HOST"

    monkeypatch.setattr(cfg, "SMTP_HOST", "smtp.test")
    ns.notify_job_outcome("user-002", "a.pdf", True, document_id="d1", integrity_score=70)
    assert sent.wait(2)
    assert captured["to"] == store.get_user_by_id("user-002").email
    assert "Analysis complete" in captured["subject"]

    sent.clear()
    store.update_system_settings({"notifications": {"emailNotificationsEnabled": False}})
    ns.notify_job_outcome("user-002", "b.pdf", True, document_id="d2", integrity_score=70)
    assert not sent.wait(0.3), "no email when disabled by admin"


# ─── Real-time change events (SSE) ───────────────────────────────────────────


def test_event_bus_delivers_topics_across_threads():
    import asyncio
    import threading

    from backend.app.services.event_bus import EventBus

    async def scenario():
        bus = EventBus()
        queue = bus.subscribe()
        threading.Thread(target=bus.publish, args=(["users", "documents", "users"],)).start()
        payload = await asyncio.wait_for(queue.get(), 2)
        assert payload["topics"] == ["documents", "users"]  # de-duplicated and sorted
        bus.unsubscribe(queue)
        assert bus.subscriber_count == 0

    asyncio.run(scenario())


def test_event_stream_format_and_keepalive():
    import asyncio

    from backend.app.services.event_bus import EventBus

    async def scenario():
        bus = EventBus()
        stream = bus.stream(keepalive_seconds=0.05)
        assert (await stream.__anext__()).startswith("event: hello")
        assert (await stream.__anext__()).startswith(": keep-alive")
        bus.publish(["audit"])
        assert '"audit"' in await stream.__anext__()
        await stream.aclose()
        assert bus.subscriber_count == 0

    asyncio.run(scenario())


def test_store_mutations_publish_change_events(init_clean_db):
    import asyncio

    from backend.app.services.event_bus import get_event_bus

    store = init_clean_db

    async def scenario():
        bus = get_event_bus()
        queue = bus.subscribe()
        try:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, lambda: store.log_audit(action="TEST_EVENT", user_id="user-001"))
            payload = await asyncio.wait_for(queue.get(), 2)
            assert "audit" in payload["topics"]
            await loop.run_in_executor(None, lambda: store.save_document(_doc("doc-evt"), user_id="user-001"))
            topics = set()
            while "documents" not in topics:
                topics |= set((await asyncio.wait_for(queue.get(), 2))["topics"])
        finally:
            bus.unsubscribe(queue)

    asyncio.run(scenario())


def test_admin_events_stream_requires_admin(client, lecturer_token):
    assert client.get("/api/v1/admin/events").status_code in (401, 403)
    assert client.get("/api/v1/admin/events", headers=_auth(lecturer_token)).status_code == 403


# ─── Public registration, upload policy ──────────────────────────────────────


def test_registration_toggle_and_no_admin_escalation(client, admin_token):
    res = client.post(
        "/api/v1/auth/register",
        json={"name": "Eve", "email": "eve@uni.edu", "password": "secret12", "role": "admin"},
    )
    assert res.status_code == 201
    assert res.json()["role"] in ("lecturer", "student")

    res = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={"security": {"allowPublicRegistration": False}},
    )
    assert res.status_code == 200
    res = client.post(
        "/api/v1/auth/register",
        json={"name": "Mallory", "email": "mal@uni.edu", "password": "secret12"},
    )
    assert res.status_code == 403


def test_upload_policy_enforces_max_size(client, admin_token):
    res = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={"uploadPolicy": {"maxFileSizeMB": 1, "allowedFormats": [".pdf"]}},
    )
    assert res.status_code == 200

    too_big = b"%PDF-" + b"0" * (1024 * 1024 + 10)
    res = client.post(
        "/api/v1/documents/upload",
        headers=_auth(admin_token),
        files={"file": ("big.pdf", too_big, "application/pdf")},
    )
    assert res.status_code == 413


# ─── Documents, analytics, flagged citations, user deletion ──────────────────


def test_orphan_documents_filter(client, admin_token, init_clean_db):
    store = init_clean_db
    store.save_document(_doc("doc-orphan-1", "orphan.pdf"), user_id=None)
    store.save_document(_doc("doc-owned-1", "owned.pdf"), user_id="user-001")

    res = client.get("/api/v1/admin/documents?ownerId=__orphan__", headers=_auth(admin_token))
    assert res.status_code == 200
    ids = [d["id"] for d in res.json()["items"]]
    assert ids == ["doc-orphan-1"]


def test_analytics_ranges_and_validation(client, admin_token):
    for rng, days in (("30d", 30), ("90d", 90), ("1y", 365)):
        res = client.get(f"/api/v1/admin/analytics?range={rng}", headers=_auth(admin_token))
        assert res.status_code == 200
        data = res.json()
        assert data["rangeDays"] == days
        assert "trendDelta" in data
    assert client.get("/api/v1/admin/analytics?range=7d", headers=_auth(admin_token)).status_code == 422


def test_flagged_citations_accepts_filters(client, admin_token):
    res = client.get(
        "/api/v1/admin/citations/flagged?status=HALLUCINATED&override=pending&search=nothing",
        headers=_auth(admin_token),
    )
    assert res.status_code == 200
    assert res.json() == []


def test_delete_user_with_transfer_keeps_documents(client, admin_token, init_clean_db):
    store = init_clean_db
    victim = store.create_user(
        name="Temp Student",
        email="temp.student@uni.edu",
        hashed_password=hash_password("secret12"),
        role="student",
        department="Dept",
    )
    store.save_document(_doc("doc-transfer", "thesis.pdf"), user_id=victim.id)
    store.create_notification(victim.id, "analysis_complete", "t", "m")

    res = client.delete(
        f"/api/v1/admin/users/{victim.id}?transfer_to=user-002", headers=_auth(admin_token)
    )
    assert res.status_code == 204

    res = client.get("/api/v1/admin/documents?search=thesis", headers=_auth(admin_token))
    items = res.json()["items"]
    assert len(items) == 1 and items[0]["owner"]["id"] == "user-002"
    assert store.list_notifications(victim.id) == []


def test_vietnamese_and_core_settings_apply_and_mask(client, admin_token):
    from backend.app.core.config import get_settings

    cfg = get_settings()
    res = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={
            "analysisDefaults": {
                "multilingualSimilarityThreshold": 0.48,
                "multilingualNliEnabled": True,
            },
            "integrations": {
                "vnLocalEnabled": False,
                "doajEnabled": False,
                "coreApiKey": "core-secret-key-987654",
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    masked_core = body["integrations"]["coreApiKey"]
    assert masked_core != "core-secret-key-987654" and "..." in masked_core
    assert cfg.MULTILINGUAL_SIMILARITY_THRESHOLD == 0.48
    assert cfg.MULTILINGUAL_NLI_ENABLED is True
    assert cfg.ENABLE_VN_LOCAL is False
    assert cfg.ENABLE_DOAJ is False
    assert cfg.CORE_API_KEY == "core-secret-key-987654"

    # Masked coreApiKey must not overwrite stored key
    res2 = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={"integrations": {"coreApiKey": masked_core, "vnLocalEnabled": True}},
    )
    assert res2.status_code == 200
    assert cfg.CORE_API_KEY == "core-secret-key-987654"
    assert cfg.ENABLE_VN_LOCAL is True


def test_pipeline_health_reports_vn_local_doaj_and_core_offline(tmp_path, monkeypatch):
    from backend.app.core.config import get_settings
    from backend.app.db.vn_index_store import VNIndexRecord, VNIndexStore
    from backend.app.services import pipeline_health

    cfg = get_settings()
    vn_db = tmp_path / "vn_index_health.db"
    monkeypatch.setattr(cfg, "SQLITE_VN_INDEX_DB_PATH", str(vn_db))
    monkeypatch.setattr(cfg, "ENABLE_VN_LOCAL", True)
    monkeypatch.setattr(cfg, "ENABLE_DOAJ", True)
    monkeypatch.setattr(cfg, "ENABLE_CORE", True)
    monkeypatch.setattr(cfg, "CORE_API_KEY", "")

    # Before DB exists -> degraded empty index; CORE without key -> offline
    sources = {s["name"]: s for s in pipeline_health.get_external_source_health(ping=False)}
    assert sources["vjol_local"]["status"] == "degraded"
    assert sources["vjol_local"]["cacheSize"] == 0
    assert sources["core"]["status"] == "offline"
    assert "API key not set" in sources["core"]["displayName"]
    assert "doaj" in sources

    # Seed 2 VN papers -> healthy with cacheSize == 2
    store = VNIndexStore(vn_db)
    store.upsert_records([
        VNIndexRecord(
            oai_identifier="oai:vjol:1",
            source_repo="vjol",
            title="Phát triển trí tuệ nhân tạo tại Việt Nam",
            authors=["Nguyễn Văn A"],
            year=2024,
        ),
        VNIndexRecord(
            oai_identifier="oai:vjol:2",
            source_repo="vjol",
            title="Xử lý ngôn ngữ tự nhiên tiếng Việt",
            authors=["Trần Thị B"],
            year=2023,
        ),
    ])
    sources_seeded = {s["name"]: s for s in pipeline_health.get_external_source_health(ping=False)}
    assert sources_seeded["vjol_local"]["status"] == "healthy"
    assert sources_seeded["vjol_local"]["cacheSize"] == 2


