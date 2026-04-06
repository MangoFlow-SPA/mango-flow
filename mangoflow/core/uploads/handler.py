"""File upload handling with validation."""

from __future__ import annotations

from typing import Any

from django.core.files.uploadedfile import UploadedFile


def handle_upload(
    file: UploadedFile,
    max_size: int = 10 * 1024 * 1024,  # 10 MB default
    allowed_types: list[str] | None = None,
) -> dict[str, Any]:
    """Validate and process an uploaded file.

    Returns dict with file metadata.
    Raises ValueError on validation failure.
    """
    # Size check
    if file.size and file.size > max_size:
        raise ValueError(
            f"File too large ({file.size} bytes). Maximum: {max_size} bytes."
        )

    # Type check
    if allowed_types and file.content_type:
        if file.content_type not in allowed_types:
            raise ValueError(
                f"File type '{file.content_type}' not allowed. "
                f"Allowed: {', '.join(allowed_types)}"
            )

    return {
        "name": file.name,
        "size": file.size,
        "content_type": file.content_type,
    }
