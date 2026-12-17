"""
Regression tests for persistent auto-login via revocable SQLite Refresh Token Rotation.

Covers:
- Login & Register issuing both JWT access_token and opaque refresh_token (stored SHA-256 hashed)
- Seamless session restoration via POST /api/v1/auth/refresh after access_token expires
- Single-use Refresh Token Rotation (old refresh token revoked on refresh)
- Logout revoking refresh token even when access_token is expired/missing
- Expiry enforcement, locked user rejection, password change/reset revocation, user deletion cascade
- Persistence across backend / DocumentStore restarts (e.g. scheduled Azure VM restarts)
"""

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import sqlite3

import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import get_settings
from backend.app.core.security import create_access_token
from backend.app.db.document_store import DocumentStore
from backend.app.services import runtime_config
from backend.app.services.job_manager import JobManager
from backend.main import create_app


@pytest.fixture(autouse=True)
def isolated_store(tmp_path, monkeypatch):
    """Isolate SQLite databases per test."""
    settings = get_settings()
    monkeypatch.setattr(settings, "SQLITE_DOCS_DB_PATH", str(tmp_path / "docs.db"))
    monkeypatch.setattr(settings, "SQLITE_CACHE_DB_PATH", str(tmp_path / "cache.db"))
    monkeypatch.setattr(settings, "SQLITE_VN_INDEX_DB_PATH", str(tmp_path / "vn.db"))
    monkeypatch.setattr(settings, "PREWARM_MODELS", False)

    DocumentStore.reset_instance()
    JobManager.reset_instance()
    store = DocumentStore(settings)
    yield store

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


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_token(isolated_store):
    return create_access_token(
        data={"sub": "user-001", "email": "phong.vo@university.edu", "role": "admin"}
    )


def test_login_issues_access_and_hashed_refresh_token(client, isolated_store):
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body.get("access_token")
    refresh_token = body.get("refresh_token")
    assert refresh_token and isinstance(refresh_token, str) and len(refresh_token) >= 32

    # Verify only SHA-256 hash is persisted in SQLite, never plaintext
    expected_hash = hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()
    conn = sqlite3.connect(str(isolated_store._db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT * FROM refresh_tokens WHERE user_id = ?", ("user-002",)).fetchall()
        assert len(rows) == 1
        assert rows[0]["token_hash"] == expected_hash
        assert rows[0]["token_hash"] != refresh_token
        assert rows[0]["revoked_at"] is None
    finally:
        conn.close()


def test_register_issues_access_and_refresh_token(client):
    res = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Auto Login Tester",
            "email": "autologin.new@university.edu",
            "password": "StrongPassword1!",
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body.get("access_token")
    assert body.get("refresh_token")

    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": body["refresh_token"]},
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["email"] == "autologin.new@university.edu"
    assert refreshed.json()["access_token"]


def test_refresh_restores_session_after_access_token_expires_and_rotates(client):
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    )
    assert login_res.status_code == 200
    old_refresh = login_res.json()["refresh_token"]

    # Simulate an expired JWT access token (the exact bug scenario when returning next day)
    expired_jwt = create_access_token(
        data={"sub": "user-002", "email": "lecturer@university.edu", "role": "lecturer"},
        expires_delta=timedelta(seconds=-30),
    )
    me_expired = client.get("/api/v1/auth/me", headers=_auth(expired_jwt))
    assert me_expired.status_code == 401

    # Auto-login via refresh token restores session cleanly
    refresh_res = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert refresh_res.status_code == 200
    refreshed_body = refresh_res.json()
    new_access = refreshed_body["access_token"]
    new_refresh = refreshed_body["refresh_token"]

    assert new_access and new_access != expired_jwt
    assert new_refresh and new_refresh != old_refresh
    assert refreshed_body["id"] == "user-002"
    assert refreshed_body["email"] == "lecturer@university.edu"

    # Fresh access token works immediately on protected endpoints
    me_ok = client.get("/api/v1/auth/me", headers=_auth(new_access))
    assert me_ok.status_code == 200
    assert me_ok.json()["id"] == "user-002"

    # Replaying the rotated old refresh token MUST fail
    replay = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert replay.status_code == 401

    # Continuing with the rotated new refresh token succeeds
    second_refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": new_refresh})
    assert second_refresh.status_code == 200
    assert second_refresh.json()["access_token"]


def test_logout_revokes_refresh_token_without_requiring_access_token(client):
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    )
    rt = login_res.json()["refresh_token"]

    # Logout works even with no Authorization header (e.g. expired access token)
    logout_res = client.post("/api/v1/auth/logout", json={"refresh_token": rt})
    assert logout_res.status_code == 200

    # Revoked refresh token cannot be used to auto-login again
    refresh_res = client.post("/api/v1/auth/refresh", json={"refresh_token": rt})
    assert refresh_res.status_code == 401


def test_expired_refresh_token_rejected(client, isolated_store):
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    )
    rt = login_res.json()["refresh_token"]
    token_hash = hashlib.sha256(rt.encode("utf-8")).hexdigest()

    past = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
    conn = sqlite3.connect(str(isolated_store._db_path))
    try:
        conn.execute(
            "UPDATE refresh_tokens SET expires_at = ? WHERE token_hash = ?",
            (past, token_hash),
        )
        conn.commit()
    finally:
        conn.close()

    res = client.post("/api/v1/auth/refresh", json={"refresh_token": rt})
    assert res.status_code == 401


def test_admin_lock_revokes_refresh_tokens_and_blocks_auto_login(client, admin_token):
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    )
    rt = login_res.json()["refresh_token"]

    lock_res = client.put(
        "/api/v1/admin/users/user-002",
        headers=_auth(admin_token),
        json={"status": "locked"},
    )
    assert lock_res.status_code == 200

    refresh_res = client.post("/api/v1/auth/refresh", json={"refresh_token": rt})
    assert refresh_res.status_code in (401, 403)


def test_password_change_and_admin_reset_revoke_old_refresh_tokens(client, admin_token):
    login_a = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    ).json()
    login_b = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    ).json()

    # Change password from Device A -> both old refresh tokens must be revoked
    pw_res = client.put(
        "/api/v1/auth/password",
        headers=_auth(login_a["access_token"]),
        json={"currentPassword": "password123", "newPassword": "UpdatedPassword1!"},
    )
    assert pw_res.status_code == 200
    pw_body = pw_res.json()

    assert client.post("/api/v1/auth/refresh", json={"refresh_token": login_a["refresh_token"]}).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": login_b["refresh_token"]}).status_code == 401

    # Fresh refresh_token returned to current session works until admin resets password
    fresh_rt = pw_body.get("refresh_token")
    assert fresh_rt and fresh_rt != login_a["refresh_token"]

    reset_res = client.post(
        "/api/v1/admin/users/user-002/reset-password",
        headers=_auth(admin_token),
    )
    assert reset_res.status_code == 200
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": fresh_rt}).status_code == 401


def test_admin_delete_user_cascades_refresh_tokens(client, admin_token):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Temp User",
            "email": "temp.delete@university.edu",
            "password": "TempPassword1!",
        },
    ).json()
    uid = reg["id"]
    rt = reg["refresh_token"]

    del_res = client.delete(f"/api/v1/admin/users/{uid}", headers=_auth(admin_token))
    assert del_res.status_code == 204

    assert client.post("/api/v1/auth/refresh", json={"refresh_token": rt}).status_code == 401


def test_refresh_token_persists_across_store_restart(client):
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lecturer@university.edu", "password": "password123"},
    )
    rt = login_res.json()["refresh_token"]

    # Simulate backend process / container restart
    DocumentStore.reset_instance()

    refresh_res = client.post("/api/v1/auth/refresh", json={"refresh_token": rt})
    assert refresh_res.status_code == 200
    assert refresh_res.json()["id"] == "user-002"
    assert refresh_res.json()["access_token"]
