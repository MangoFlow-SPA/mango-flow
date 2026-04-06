"""Secret key management for MangoFlow."""

from pathlib import Path

from django.utils.crypto import get_random_string


def resolve_secret_key(secret_key: str, debug: bool, project_dir: Path) -> str:
    """Resolve the secret key value.

    - 'auto' in dev: generate and persist in .mango/secret_key
    - 'auto' in prod: raise error
    - any other string: use as-is
    """
    if secret_key != "auto":
        return secret_key

    if not debug:
        raise RuntimeError(
            "secret_key='auto' is not allowed in production (debug=False).\n"
            "Set MANGO_SECRET_KEY in your environment or .env file.\n"
            "Generate one with: mango generate secret_key"
        )

    # Dev mode: generate and persist
    mango_dir = project_dir / ".mango"
    key_file = mango_dir / "secret_key"

    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()

    # Generate new key
    mango_dir.mkdir(exist_ok=True)
    key = get_random_string(50, "abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)")
    key_file.write_text(key, encoding="utf-8")

    return key
