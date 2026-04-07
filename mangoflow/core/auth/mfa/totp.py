"""Pure-Python TOTP implementation (RFC 6238).

No external dependency. Compatible with Google Authenticator,
Authy, 1Password, and any RFC 6238 compliant authenticator.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote


def generate_secret(length: int = 20) -> str:
    """Generate a random base32-encoded secret for TOTP."""
    return base64.b32encode(secrets.token_bytes(length)).decode().rstrip("=")


def get_totp(secret: str, timestep: int = 30, digits: int = 6, t: int | None = None) -> str:
    """Compute the current TOTP code for a base32 secret."""
    if t is None:
        t = int(time.time())

    counter = t // timestep

    # Decode base32 secret
    padding = "=" * (8 - len(secret) % 8) if len(secret) % 8 else ""
    key = base64.b32decode(secret + padding)

    # HMAC-SHA1 of counter (8-byte big-endian)
    msg = struct.pack(">Q", counter)
    h = hmac.new(key, msg, hashlib.sha1).digest()

    # Dynamic truncation
    offset = h[-1] & 0x0F
    binary = (
        ((h[offset] & 0x7F) << 24)
        | ((h[offset + 1] & 0xFF) << 16)
        | ((h[offset + 2] & 0xFF) << 8)
        | (h[offset + 3] & 0xFF)
    )

    code = binary % (10 ** digits)
    return str(code).zfill(digits)


def verify_totp(secret: str, code: str, window: int = 1) -> bool:
    """Verify a TOTP code, allowing ±window timesteps for clock drift."""
    code = code.strip()
    if not code or not code.isdigit():
        return False

    now = int(time.time())
    timestep = 30

    for i in range(-window, window + 1):
        expected = get_totp(secret, t=now + (i * timestep))
        if hmac.compare_digest(expected, code):
            return True

    return False


def get_qr_uri(secret: str, account_name: str, issuer: str = "MangoFlow") -> str:
    """Generate the otpauth:// URI for QR code generation.

    Use a QR library (qrcode, segno) on the client to render this as an image.
    """
    label = quote(f"{issuer}:{account_name}")
    params = f"secret={secret}&issuer={quote(issuer)}"
    return f"otpauth://totp/{label}?{params}"


def generate_recovery_codes(count: int = 10) -> list[str]:
    """Generate a list of single-use recovery codes."""
    codes = []
    for _ in range(count):
        # Format: XXXX-XXXX-XXXX
        raw = secrets.token_hex(6).upper()
        formatted = f"{raw[:4]}-{raw[4:8]}-{raw[8:12]}"
        codes.append(formatted)
    return codes
