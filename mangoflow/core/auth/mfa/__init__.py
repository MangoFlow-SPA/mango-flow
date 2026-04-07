"""Multi-factor authentication for MangoFlow.

Currently supports TOTP (Time-based One-Time Password, RFC 6238).
Compatible with Google Authenticator, Authy, 1Password, etc.
"""

from mangoflow.core.auth.mfa.totp import (
    generate_secret,
    get_totp,
    verify_totp,
    get_qr_uri,
    generate_recovery_codes,
)

__all__ = [
    "generate_secret", "get_totp", "verify_totp",
    "get_qr_uri", "generate_recovery_codes",
]
