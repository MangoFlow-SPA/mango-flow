"""Image processing pipeline — resize, convert, thumbnail.

Uses Pillow when available. Falls back gracefully when not installed
(returning the original bytes unchanged so callers don't break in dev).
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Any


@dataclass
class ImageInfo:
    width: int
    height: int
    format: str
    size_bytes: int


def has_pillow() -> bool:
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


def get_image_info(data: bytes) -> ImageInfo | None:
    """Inspect an image and return its dimensions/format. None if not an image."""
    if not has_pillow():
        return None
    from PIL import Image
    try:
        with Image.open(io.BytesIO(data)) as img:
            return ImageInfo(
                width=img.width,
                height=img.height,
                format=(img.format or "").lower(),
                size_bytes=len(data),
            )
    except Exception:
        return None


def resize_image(
    data: bytes,
    max_width: int,
    max_height: int,
    format: str = "webp",
    quality: int = 85,
) -> bytes:
    """Resize an image preserving aspect ratio. Returns the encoded bytes."""
    if not has_pillow():
        return data
    from PIL import Image
    with Image.open(io.BytesIO(data)) as img:
        img.thumbnail((max_width, max_height))
        buf = io.BytesIO()
        save_format = format.upper()
        if save_format == "JPG":
            save_format = "JPEG"
        if save_format in ("JPEG", "WEBP") and img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(buf, format=save_format, quality=quality)
        return buf.getvalue()


def make_thumbnail(data: bytes, size: int = 256) -> bytes:
    """Square-ish thumbnail at the given max edge."""
    return resize_image(data, size, size, format="webp")


def convert_to_webp(data: bytes, quality: int = 85) -> bytes:
    """Convert any supported image to WebP."""
    if not has_pillow():
        return data
    from PIL import Image
    with Image.open(io.BytesIO(data)) as img:
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="WEBP", quality=quality)
        return buf.getvalue()
