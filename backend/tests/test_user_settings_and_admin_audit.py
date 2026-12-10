"""
Regression tests for User Settings persistence, Profile & Password endpoints,
thread-safe per-user pipeline overrides, threshold inversion guard, notification
precedence, Admin Settings validation/key-clearing, citation override overlay,
and pipeline health validator status.
"""

from contextlib import asynccontextmanager
import json
import sqlite3
import threading
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import APISource, VerificationStatus
from backend.app.core.security import create_access_token
from backend.app.db.document_store import DocumentStore
from backend.app.modules.decision_engine import DecisionEngine
from backend.app.modules.neuro_checker.similarity import SimilarityChecker
from backend.app.modules.validator.base import ExternalPaperRecord
from backend.app.modules.validator.verification_service import VerificationResult
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    CitationResponse,
    DocumentListItem,
)
from backend.app.schemas.citation import CitationStyle, InTextCitation, ReferenceEntry
from backend.app.schemas.document import ExtractedDocument
from backend.app.services import pipeline_health, runtime_config
from backend.app.services.job_manager import JobManager
from backend.app.services.pipeline_service import AnalysisPreferences, DocumentPipelineService
from backend.main import create_app


@pytest.fixture(autouse=True)
def clean_env(tmp_path, monkeypatch):
    """Isolate SQLite DBs and restore mutable Settings after each test."""
    settings = get_settings()
    monkeypatch.setattr(settings, "SQLITE_DOCS_DB_PATH", str(tmp_path / "docs.db"))
    monkeypatch.setattr(settings, "SQLITE_CACHE_DB_PATH", str(tmp_path / "cache.db"))
    monkeypatch.setattr(settings, "SQLITE_VN_INDEX_DB_PATH", str(tmp_path / "vn.db"))
    monkeypatch.setattr(settings, "PREWARM_MODELS", False)

    managed = {k: getattr(settings, k) for k in runtime_config._MANAGED_KEYS}
    high_before = settings.SIMILARITY_HIGH_THRESHOLD
    monkeypatch.setattr(runtime_config, "_env_defaults", dict(managed))

    DocumentStore.reset_instance()
    JobManager.reset_instance()
    store = DocumentStore(settings)
    yield store

    for key, value in managed.items():
        setattr(settings, key, value)
    settings.SIMILARITY_HIGH_THRESHOLD = high_before
    JobManager.reset_instance()
    DocumentStore.reset_instance()


@pytest.fixture
def client():
    @asynccontextmanager
    async def _lifespan(app):
        from backend.app.api.deps import get_document_store

        runtime_config.apply_runtime_settings(get_document_store().get_system_settings())
        yield

    app = create_app(lifespan_override=_lifespan)
    with TestClient(app) as c:
        yield c


def _auth(token: str):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_token(clean_env):
    return create_access_token(
        data={"sub": "user-001", "email": "phong.vo@university.edu", "role": "admin"}
    )


@pytest.fixture
def lecturer_token(clean_env):
    return create_access_token(
        data={"sub": "user-002", "email": "lecturer@university.edu", "role": "lecturer"}
    )


@pytest.fixture
def student_token(clean_env):
    return create_access_token(
        data={"sub": "user-003", "email": "student@university.edu", "role": "student"}
    )


# ─── 1. Per-user settings persistence, isolation & validation ───────────────────


def test_user_settings_per_user_isolation_persistence_and_reset(
    client, admin_token, lecturer_token, student_token
):
    # Lecturer customizes preferences
    put_res = client.put(
        "/api/v1/settings",
        headers=_auth(lecturer_token),
        json={
            "citationStyle": "IEEE",
            "similarityThreshold": 0.72,
            "notifyOnComplete": False,
            "emailNotification": False,
        },
    )
    assert put_res.status_code == 200
    lec = put_res.json()
    assert lec["citationStyle"] == "IEEE"
    assert lec["similarityThreshold"] == pytest.approx(0.72)
    assert lec["notifyOnComplete"] is False
    assert lec["emailNotification"] is False
    assert lec["isCustomCitationStyle"] is True
    assert lec["isCustomSimilarityThreshold"] is True

    # Student still inherits system defaults untouched
    stu = client.get("/api/v1/settings", headers=_auth(student_token)).json()
    assert stu["citationStyle"] == "UNKNOWN"
    assert stu["similarityThreshold"] == pytest.approx(0.45)
    assert stu["isCustomCitationStyle"] is False
    assert stu["isCustomSimilarityThreshold"] is False
    assert stu["maxFileSizeMB"] == 50

    # Admin updates global default -> Student inherits automatically, Lecturer keeps custom
    admin_upd = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={
            "analysisDefaults": {"similarityThreshold": 0.55, "citationStyle": "APA"},
            "uploadPolicy": {"maxFileSizeMB": 30, "allowedFormats": [".pdf"]},
        },
    )
    assert admin_upd.status_code == 200

    stu_after = client.get("/api/v1/settings", headers=_auth(student_token)).json()
    assert stu_after["citationStyle"] == "APA"
    assert stu_after["similarityThreshold"] == pytest.approx(0.55)
    assert stu_after["maxFileSizeMB"] == 30

    # Simulate restart by resetting DocumentStore singleton
    DocumentStore.reset_instance()
    lec_reloaded = client.get("/api/v1/settings", headers=_auth(lecturer_token)).json()
    assert lec_reloaded["citationStyle"] == "IEEE"
    assert lec_reloaded["similarityThreshold"] == pytest.approx(0.72)
    assert lec_reloaded["notifyOnComplete"] is False
    assert lec_reloaded["emailNotification"] is False

    # Reset Lecturer's analysis overrides to system defaults (notifications remain preserved)
    reset_res = client.put(
        "/api/v1/settings",
        headers=_auth(lecturer_token),
        json={"resetToDefaults": True},
    )
    assert reset_res.status_code == 200
    lec_reset = reset_res.json()
    assert lec_reset["citationStyle"] == "APA"
    assert lec_reset["similarityThreshold"] == pytest.approx(0.55)
    assert lec_reset["isCustomCitationStyle"] is False
    assert lec_reset["isCustomSimilarityThreshold"] is False
    assert lec_reset["notifyOnComplete"] is False
    assert lec_reset["emailNotification"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"citationStyle": "MLA"},
        {"similarityThreshold": 0.1},
        {"similarityThreshold": 0.95},
        {"similarityThreshold": True},
        {"similarityThreshold": "strict"},
        {"notifyOnComplete": "yes"},
        {"emailNotification": 1},
    ],
)
def test_user_settings_validation_rejects_bad_values(client, lecturer_token, payload):
    res = client.put("/api/v1/settings", headers=_auth(lecturer_token), json=payload)
    assert res.status_code == 422


def test_user_settings_accepts_auto_alias(client, lecturer_token):
    res = client.put("/api/v1/settings", headers=_auth(lecturer_token), json={"citationStyle": "AUTO"})
    assert res.status_code == 200
    assert res.json()["citationStyle"] == "UNKNOWN"


# ─── 2. User profile & password endpoints ─────────────────────────────────────


def test_update_profile_persists_reissues_jwt_and_checks_email_uniqueness(
    client, lecturer_token
):
    # Duplicate email conflict (user-001's email)
    dup = client.put(
        "/api/v1/auth/me",
        headers=_auth(lecturer_token),
        json={"email": "phong.vo@university.edu"},
    )
    assert dup.status_code == 400
    assert "already registered" in dup.json()["detail"].lower()

    # Empty name rejected
    empty_name = client.put("/api/v1/auth/me", headers=_auth(lecturer_token), json={"name": "   "})
    assert empty_name.status_code == 400

    # Valid profile update
    upd = client.put(
        "/api/v1/auth/me",
        headers=_auth(lecturer_token),
        json={
            "name": "Dr. Lan Nguyen",
            "email": "lan.nguyen@university.edu",
            "department": "Computer Science",
        },
    )
    assert upd.status_code == 200
    data = upd.json()
    assert data["name"] == "Dr. Lan Nguyen"
    assert data["email"] == "lan.nguyen@university.edu"
    assert data["department"] == "Computer Science"
    assert "Lan+Nguyen" in (data.get("avatar") or "")
    new_token = data["access_token"]
    assert new_token

    # Re-issued JWT works against /auth/me
    me = client.get("/api/v1/auth/me", headers=_auth(new_token))
    assert me.status_code == 200
    assert me.json()["email"] == "lan.nguyen@university.edu"


def test_change_password_and_admin_reset_flow(client, admin_token, lecturer_token):
    # Admin resets lecturer password -> temp password issued
    reset_res = client.post(
        "/api/v1/admin/users/user-002/reset-password",
        headers=_auth(admin_token),
    )
    assert reset_res.status_code == 200
    temp_pw = reset_res.json()["tempPassword"]

    # Login with temp password works
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": temp_pw},
    )
    assert login_res.status_code == 200
    fresh_token = login_res.json()["access_token"]

    # Wrong current password rejected
    bad_cur = client.put(
        "/api/v1/auth/password",
        headers=_auth(fresh_token),
        json={"currentPassword": "wrong-password", "newPassword": "NewSecurePassword1!"},
    )
    assert bad_cur.status_code == 400

    # Same password rejected
    same_pw = client.put(
        "/api/v1/auth/password",
        headers=_auth(fresh_token),
        json={"currentPassword": temp_pw, "newPassword": temp_pw},
    )
    assert same_pw.status_code == 400

    # Too short rejected
    short_pw = client.put(
        "/api/v1/auth/password",
        headers=_auth(fresh_token),
        json={"currentPassword": temp_pw, "newPassword": "123"},
    )
    assert short_pw.status_code == 400

    # Valid password change succeeds
    ok = client.put(
        "/api/v1/auth/password",
        headers=_auth(fresh_token),
        json={"currentPassword": temp_pw, "newPassword": "NewSecurePassword1!"},
    )
    assert ok.status_code == 200

    # Temp password no longer logs in; new password logs in
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "lecturer@university.edu", "password": temp_pw},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "lecturer@university.edu", "password": "NewSecurePassword1!"},
        ).status_code
        == 200
    )


# ─── 3. Thread-safe per-user pipeline overrides & threshold inversion guard ───


class _ConstantCosineEmbedder:
    """Stub embedder returning a controlled cosine similarity between claim and abstract."""

    def __init__(self, target_cosine: float):
        self.target = float(target_cosine)
        self._sin = float(np.sqrt(max(0.0, 1.0 - self.target ** 2)))

    def _vec_for(self, text: str) -> np.ndarray:
        if "sequence modeling" in (text or "").lower():
            return np.array([1.0, 0.0], dtype=np.float32)
        return np.array([self.target, self._sin], dtype=np.float32)

    def encode_batch(self, texts, normalize=True):
        return np.vstack([self._vec_for(t) for t in texts])

    def encode(self, text, normalize=True):
        return self._vec_for(text)


def test_per_user_pipeline_preferences_are_thread_safe_and_non_mutating():
    cfg = Settings(
        SIMILARITY_THRESHOLD=0.45,
        SIMILARITY_HIGH_THRESHOLD=0.65,
        DEFAULT_CITATION_STYLE="UNKNOWN",
        NLI_ENABLED=False,
    )
    sim_checker = SimilarityChecker(embedder=_ConstantCosineEmbedder(0.62), settings=cfg)
    decision_engine = DecisionEngine(settings=cfg)

    mock_verifier = MagicMock()
    abstract = "Transformer models dispense with recurrence and rely entirely on self-attention mechanisms."
    mock_verifier.verify_reference.return_value = VerificationResult(
        ref_id="1",
        status=VerificationStatus.VERIFIED,
        found=True,
        source=APISource.CROSSREF,
        matched_paper=ExternalPaperRecord(
            source=APISource.CROSSREF,
            title="Attention Is All You Need",
            authors=["A. Vaswani"],
            year=2017,
            abstract=abstract,
        ),
        abstract_text=abstract,
        match_score=0.98,
        title_score=0.98,
        author_matched=True,
        year_matched=True,
    )

    pipeline = DocumentPipelineService(
        settings=cfg,
        verification_service=mock_verifier,
        similarity_checker=sim_checker,
        decision_engine=decision_engine,
    )

    doc = ExtractedDocument(
        filename="sample.pdf",
        full_text="Transformers rely on self-attention mechanisms for sequence modeling [1].",
        body_text="Transformers rely on self-attention mechanisms for sequence modeling [1].",
        references_raw_text="[1] A. Vaswani, 'Attention Is All You Need,' NeurIPS, 2017.",
        total_pages=1,
    )

    # Strict user preference (0.75) flags 0.62 cosine as SUSPICIOUS without mutating singleton cfg
    strict_report = pipeline.process_extracted_document(
        doc,
        run_neuro_checker=True,
        preferences=AnalysisPreferences(citation_style="IEEE", similarity_threshold=0.75),
    )
    assert len(strict_report.citations) == 1
    c_strict = strict_report.citations[0]
    assert c_strict.final_status == VerificationStatus.SUSPICIOUS
    assert c_strict.similarity_threshold == pytest.approx(0.75)
    assert c_strict.similarity_high_threshold >= 0.85  # No threshold inversion!

    # Shared singleton settings were NEVER mutated
    assert cfg.SIMILARITY_THRESHOLD == pytest.approx(0.45)
    assert cfg.DEFAULT_CITATION_STYLE == "UNKNOWN"

    # Default run on the exact same document passes as VERIFIED (0.62 >= 0.45)
    default_report = pipeline.process_extracted_document(doc, run_neuro_checker=True)
    assert default_report.citations[0].final_status == VerificationStatus.VERIFIED
    assert default_report.citations[0].similarity_threshold == pytest.approx(0.45)


def test_threshold_inversion_guard_on_reconfigure():
    cfg = Settings(SIMILARITY_THRESHOLD=0.80, SIMILARITY_HIGH_THRESHOLD=0.65, NLI_ENABLED=False)
    sim_checker = SimilarityChecker(embedder=_ConstantCosineEmbedder(0.70), settings=cfg)
    decision_engine = DecisionEngine(settings=cfg)
    pipeline = DocumentPipelineService(
        settings=cfg,
        verification_service=MagicMock(),
        similarity_checker=sim_checker,
        decision_engine=decision_engine,
    )
    pipeline.reconfigure()
    assert pipeline.similarity_checker._threshold_low == pytest.approx(0.80)
    assert pipeline.similarity_checker._threshold_high == pytest.approx(0.90)
    assert pipeline.decision_engine.rule_engine.sim_low_threshold == pytest.approx(0.80)
    assert pipeline.decision_engine.rule_engine.sim_high_threshold == pytest.approx(0.90)


# ─── 4. Notification precedence & sync upload notification ────────────────────


def test_notification_precedence_admin_and_user_and_smtp(clean_env, monkeypatch):
    from backend.app.services import notification_service as ns

    store = clean_env
    cfg = get_settings()
    sent_events = []

    def fake_send(to_addr, subject, body):
        sent_events.append((to_addr, subject))
        return True

    monkeypatch.setattr(ns, "_send_email", fake_send)
    monkeypatch.setattr(cfg, "SMTP_HOST", "smtp.example.org")

    # Wait helper for background email thread
    def _notify_and_join(**kwargs):
        before = set(threading.enumerate())
        ns.notify_job_outcome(**kwargs)
        for t in set(threading.enumerate()) - before:
            t.join(timeout=2)

    # 1. Both Admin & User enabled -> in-app created + email sent
    _notify_and_join(user_id="user-002", filename="p1.pdf", ok=True, document_id="d1", integrity_score=90)
    assert store.count_unread_notifications("user-002") == 1
    assert len(sent_events) == 1

    # 2. User disables notifyOnComplete & emailNotification -> neither created nor emailed
    store.update_user_settings("user-002", {"notifyOnComplete": False, "emailNotification": False})
    _notify_and_join(user_id="user-002", filename="p2.pdf", ok=True, document_id="d2", integrity_score=80)
    assert store.count_unread_notifications("user-002") == 1
    assert len(sent_events) == 1

    # 3. User enables emailNotification, but Admin disables emailNotificationsEnabled -> no email
    store.update_user_settings("user-002", {"notifyOnComplete": True, "emailNotification": True})
    store.update_system_settings({"notifications": {"emailNotificationsEnabled": False}})
    _notify_and_join(user_id="user-002", filename="p3.pdf", ok=True, document_id="d3", integrity_score=85)
    assert store.count_unread_notifications("user-002") == 2
    assert len(sent_events) == 1


def test_sync_upload_creates_in_app_notification(client, clean_env, lecturer_token):
    from backend.app.schemas.report import DocumentVerificationReport

    fake_report = DocumentVerificationReport(
        filename="sync_essay.pdf",
        citations=[],
        total_references=0,
        verified_count=0,
        suspicious_count=0,
        hallucinated_count=0,
        metadata_mismatch_count=0,
        unverifiable_count=0,
        integrity_score=100.0,
    )
    mock_pipeline = MagicMock()
    mock_pipeline.process_pdf_bytes.return_value = fake_report

    with patch("backend.app.api.v1.endpoints.upload.get_pipeline_service", return_value=mock_pipeline):
        resp = client.post(
            "/api/v1/documents/upload",
            headers=_auth(lecturer_token),
            files={"file": ("sync_essay.pdf", b"%PDF-1.4\n%%EOF", "application/pdf")},
        )
    assert resp.status_code == 200
    assert clean_env.count_unread_notifications("user-002") == 1


# ─── 5. Admin settings validation, key source & clearing ──────────────────────


@pytest.mark.parametrize(
    "payload",
    [
        {"uploadPolicy": {"allowedFormats": []}},
        {"uploadPolicy": {"allowedFormats": [".docx"]}},
        {"uploadPolicy": {"maxFileSizeMB": True}},
        {"security": {"jwtExpireMinutes": False}},
        {"security": {"allowPublicRegistration": "true"}},
        {"notifications": {"notifyOnComplete": "yes"}},
        {"notifications": {"emailNotificationsEnabled": 0}},
    ],
)
def test_admin_settings_strict_validation(client, admin_token, payload):
    res = client.put("/api/v1/admin/settings", headers=_auth(admin_token), json=payload)
    assert res.status_code == 400


def test_admin_settings_key_source_and_explicit_clear(client, admin_token, monkeypatch):
    cfg = get_settings()
    monkeypatch.setattr(runtime_config, "_env_defaults", {
        **runtime_config._snapshot_env_defaults(),
        "SEMANTIC_SCHOLAR_API_KEY": "env-s2-default",
        "CORE_API_KEY": "",
    })

    # Initially: S2 from env, CORE none
    initial = client.get("/api/v1/admin/settings", headers=_auth(admin_token)).json()
    assert initial["semanticScholarKeySource"] == "env"
    assert initial["coreKeySource"] == "none"

    # Save DB overrides
    saved = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={
            "integrations": {
                "semanticScholarApiKey": "db-s2-override-12345",
                "coreApiKey": "db-core-override-98765",
            }
        },
    ).json()
    assert saved["semanticScholarKeySource"] == "database"
    assert saved["coreKeySource"] == "database"
    assert cfg.SEMANTIC_SCHOLAR_API_KEY == "db-s2-override-12345"
    assert cfg.CORE_API_KEY == "db-core-override-98765"

    # Clear both via explicit flags (even if masked key is also sent)
    cleared = client.put(
        "/api/v1/admin/settings",
        headers=_auth(admin_token),
        json={
            "integrations": {
                "semanticScholarApiKey": saved["integrations"]["semanticScholarApiKey"],
                "coreApiKey": saved["integrations"]["coreApiKey"],
                "clearSemanticScholarApiKey": True,
                "clearCoreApiKey": True,
            }
        },
    ).json()
    assert cleared["semanticScholarKeySource"] == "env"
    assert cleared["coreKeySource"] == "none"
    assert cfg.SEMANTIC_SCHOLAR_API_KEY == "env-s2-default"
    assert cfg.CORE_API_KEY == ""


# ─── 6. Citation override reflection on GET /reports/{id} ─────────────────────


def test_citation_override_reflected_in_report_without_mutating_raw_ai_json(
    client, clean_env, admin_token, lecturer_token
):
    store = clean_env
    report = AnalysisReportResponse(
        id="rep-ovr-1",
        documentId="rep-ovr-1",
        filename="override_demo.pdf",
        fileSize="1.0 MB",
        uploadDate="2026-10-15",
        status="COMPLETED",
        totalCitations=2,
        verified=1,
        suspicious=0,
        hallucinated=1,
        integrityScore=50,
        citations=[
            CitationResponse(
                id="cit-ovr-1",
                ref_id="1",
                marker="[1]",
                citationText="[1] Fake Paper, 2024.",
                authors=["Author A"],
                title="Fake Paper",
                status="HALLUCINATED",
                existenceVerified=False,
                confidence=0.95,
                explanation="Not found.",
                claimSentence="Claim A [1].",
            ),
            CitationResponse(
                id="cit-ovr-2",
                ref_id="2",
                marker="[2]",
                citationText="[2] Real Paper, 2023.",
                authors=["Author B"],
                title="Real Paper",
                status="VERIFIED",
                existenceVerified=True,
                confidence=0.95,
                explanation="Verified.",
                claimSentence="Claim B [2].",
            ),
        ],
        createdAt="2026-10-15",
    )
    store.save_document(
        DocumentListItem(
            id="rep-ovr-1",
            filename="override_demo.pdf",
            fileSize="1.0 MB",
            uploadDate="2026-10-15",
            status="COMPLETED",
            totalCitations=2,
            verified=1,
            suspicious=0,
            hallucinated=1,
            integrityScore=50,
        ),
        user_id="user-002",
    )
    store.save_report(report)

    # Admin overrides cit-ovr-1 -> VERIFIED
    ovr_res = client.post(
        "/api/v1/admin/citations/cit-ovr-1/override",
        headers=_auth(admin_token),
        json={"newStatus": "VERIFIED", "reason": "Verified manually via print journal copy"},
    )
    assert ovr_res.status_code == 200

    # User fetches report -> sees updated status, recalculated counts, and adminOverride metadata
    rep_res = client.get("/api/v1/reports/rep-ovr-1", headers=_auth(lecturer_token))
    assert rep_res.status_code == 200
    body = rep_res.json()
    assert body["verified"] == 2
    assert body["hallucinated"] == 0
    cit1 = next(c for c in body["citations"] if c["id"] == "cit-ovr-1")
    assert cit1["status"] == "VERIFIED"
    assert cit1["adminOverride"]["originalStatus"] == "HALLUCINATED"
    assert cit1["adminOverride"]["newStatus"] == "VERIFIED"
    assert "print journal copy" in cit1["adminOverride"]["reason"]

    # Raw SQLite AI JSON remains completely untouched
    raw_report = store.get_report("rep-ovr-1", apply_overrides=False)
    raw_cit1 = next(c for c in raw_report.citations if c.id == "cit-ovr-1")
    assert raw_cit1.status == "HALLUCINATED"
    assert raw_cit1.adminOverride is None


# ─── 7. Pipeline health validator status with optional CORE key unset ─────────


def test_pipeline_health_validator_healthy_when_optional_core_key_unset(monkeypatch):
    cfg = get_settings()
    monkeypatch.setattr(cfg, "ENABLE_CROSSREF", True)
    monkeypatch.setattr(cfg, "ENABLE_OPENALEX", True)
    monkeypatch.setattr(cfg, "ENABLE_SEMANTIC_SCHOLAR", True)
    monkeypatch.setattr(cfg, "ENABLE_VN_LOCAL", True)
    monkeypatch.setattr(cfg, "ENABLE_DOAJ", True)
    monkeypatch.setattr(cfg, "ENABLE_CORE", True)
    monkeypatch.setattr(cfg, "CORE_API_KEY", "")

    modules = {m["name"]: m for m in pipeline_health.get_module_health()}
    assert modules["validator"]["status"] == "healthy"
    assert "5/6 sources enabled" in modules["validator"]["displayName"]
