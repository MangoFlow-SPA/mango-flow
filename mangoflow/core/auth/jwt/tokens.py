"""JWT token creation and verification.

Pure-Python HMAC-SHA256 implementation. No external dependency.
For RS256/ES256, install PyJWT and the implementation can be swapped.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any


class JWTError(Exception):
    """Raised on JWT verification or parsing errors."""


# Token revocation list (in-memory; production: Redis or DB)
_revoked_tokens: set[str] = set()


def _b64encode(data: bytes) -> str:
    """URL-safe base64 encode without padding."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64decode(data: str) -> bytes:
    """URL-safe base64 decode with padding."""
    padding = 4 - len(data) % 4
    if padding != 4:
        data += "=" * padding
    return base64.urlsafe_b64decode(data)


def _get_secret() -> str:
    """Get the JWT signing secret from settings."""
    from django.conf import settings

    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    if config and hasattr(config, "auth") and hasattr(config.auth, "jwt_secret"):
        return config.auth.jwt_secret
    return getattr(settings, "SECRET_KEY", "")


def encode_token(payload: dict[str, Any], secret: str | None = None) -> str:
    """Encode a payload as a JWT (HS256)."""
    if secret is None:
        secret = _get_secret()

    header = {"alg": "HS256", "typ": "JWT"}
    header_b64 = _b64encode(json.dumps(header, separators=(",", ":")).encode())
    payload_b64 = _b64encode(json.dumps(payload, separators=(",", ":")).encode())

    message = f"{header_b64}.{payload_b64}".encode()
    signature = hmac.new(secret.encode(), message, hashlib.sha256).digest()
    sig_b64 = _b64encode(signature)

    return f"{header_b64}.{payload_b64}.{sig_b64}"


def decode_token(token: str, secret: str | None = None, verify: bool = True) -> dict[str, Any]:
    """Decode and verify a JWT. Returns the payload dict."""
    if secret is None:
        secret = _get_secret()

    parts = token.split(".")
    if len(parts) != 3:
        raise JWTError("Invalid token format")

    header_b64, payload_b64, sig_b64 = parts

    if verify:
        message = f"{header_b64}.{payload_b64}".encode()
        expected = hmac.new(secret.encode(), message, hashlib.sha256).digest()
        provided = _b64decode(sig_b64)

        if not hmac.compare_digest(expected, provided):
            raise JWTError("Invalid signature")

    try:
        payload = json.loads(_b64decode(payload_b64))
    except Exception as e:
        raise JWTError(f"Invalid payload: {e}")

    # Check expiration
    exp = payload.get("exp")
    if verify and exp and time.time() > exp:
        raise JWTError("Token expired")

    return payload


def verify_token(token: str) -> dict[str, Any] | None:
    """Verify a token and return payload, or None on failure."""
    if is_revoked(token):
        return None
    try:
        return decode_token(token)
    except JWTError:
        return None


def create_access_token(user_id: int | str, lifetime: int = 300, **claims: Any) -> str:
    """Create a short-lived access token."""
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + lifetime,
        "type": "access",
        **claims,
    }
    return encode_token(payload)


def create_refresh_token(user_id: int | str, lifetime: int = 604800, **claims: Any) -> str:
    """Create a long-lived refresh token (default: 7 days)."""
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + lifetime,
        "type": "refresh",
        **claims,
    }
    return encode_token(payload)


def revoke_token(token: str) -> None:
    """Add a token to the revocation list."""
    _revoked_tokens.add(token)


def is_revoked(token: str) -> bool:
    """Check if a token is in the revocation list."""
    return token in _revoked_tokens


def clear_revoked() -> None:
    """Clear the revocation list (for testing)."""
    _revoked_tokens.clear()
