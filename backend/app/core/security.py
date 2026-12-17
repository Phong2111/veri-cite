"""
Security and JWT Authentication utilities for VeriCite.

Handles:
- Bcrypt password hashing & verification
- JWT access token creation & verification
"""

from datetime import datetime, timedelta, timezone
import hashlib
import secrets
from typing import Any, Dict, Optional
import bcrypt
import jwt

from backend.app.core.config import Settings, get_settings


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
    settings: Optional[Settings] = None,
) -> str:
    """
    Create a signed JWT access token.

    Args:
        data: Payload claims to include (must contain 'sub' or user identifiers).
        expires_delta: Optional custom duration. Defaults to settings.ACCESS_TOKEN_EXPIRE_MINUTES.
        settings: Optional Settings instance.

    Returns:
        str: Encoded JWT token.
    """
    cfg = settings or get_settings()
    to_encode = data.copy()

    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=cfg.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire,
        "iat": now,
    })

    return jwt.encode(
        to_encode,
        cfg.JWT_SECRET_KEY,
        algorithm=cfg.JWT_ALGORITHM,
    )


def decode_access_token(
    token: str,
    settings: Optional[Settings] = None,
) -> Optional[Dict[str, Any]]:
    """
    Decode and validate a JWT access token.

    Args:
        token: Raw JWT token string.
        settings: Optional Settings instance.

    Returns:
        Optional[dict]: Decoded payload dict if valid and unexpired; None otherwise.
    """
    cfg = settings or get_settings()
    try:
        payload = jwt.decode(
            token,
            cfg.JWT_SECRET_KEY,
            algorithms=[cfg.JWT_ALGORITHM],
        )
        return payload
    except jwt.PyJWTError:
        return None


def generate_refresh_token() -> str:
    """Generate a cryptographically secure opaque refresh token."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    """Return the SHA-256 hex digest of an opaque refresh token for DB storage."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
