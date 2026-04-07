"""Custom Django model fields for MangoFlow.

ProcessedImageField extends ImageField with automatic processing pipeline.
"""

from __future__ import annotations

from typing import Any

from django.db import models
from django.db.models.signals import post_save


class ImageProcessor:
    """Base class for image processors."""

    def process(self, image_path: str) -> None:
        raise NotImplementedError


class ResizeToFit(ImageProcessor):
    """Resize an image to fit within max dimensions, preserving aspect ratio."""

    def __init__(self, width: int | None = None, height: int | None = None):
        self.width = width
        self.height = height

    def process(self, image_path: str) -> None:
        try:
            from PIL import Image
        except ImportError:
            return

        img = Image.open(image_path)
        img.thumbnail(
            (self.width or 9999, self.height or 9999),
            Image.Resampling.LANCZOS,
        )
        img.save(image_path)


class OptimizeWebP(ImageProcessor):
    """Save the image as WebP at the given quality."""

    def __init__(self, quality: int = 85):
        self.quality = quality

    def process(self, image_path: str) -> None:
        try:
            from PIL import Image
        except ImportError:
            return

        img = Image.open(image_path)
        webp_path = image_path.rsplit(".", 1)[0] + ".webp"
        img.save(webp_path, "WEBP", quality=self.quality)


class GenerateThumbnail(ImageProcessor):
    """Create a thumbnail variant."""

    def __init__(self, width: int, name: str = "thumbnail"):
        self.width = width
        self.name = name

    def process(self, image_path: str) -> None:
        try:
            from PIL import Image
        except ImportError:
            return

        img = Image.open(image_path)
        img.thumbnail((self.width, self.width * 10), Image.Resampling.LANCZOS)
        thumb_path = image_path.rsplit(".", 1)[0] + f"_{self.name}." + image_path.rsplit(".", 1)[1]
        img.save(thumb_path)


class StripMetadata(ImageProcessor):
    """Remove EXIF and other metadata for privacy."""

    def process(self, image_path: str) -> None:
        try:
            from PIL import Image
        except ImportError:
            return

        img = Image.open(image_path)
        data = list(img.getdata())
        clean = Image.new(img.mode, img.size)
        clean.putdata(data)
        clean.save(image_path)


class ProcessedImageField(models.ImageField):
    """ImageField with automatic post-save processing pipeline.

    Usage:
        cover = ProcessedImageField(
            upload_to='covers/',
            processors=[
                ResizeToFit(width=1200),
                OptimizeWebP(quality=85),
                GenerateThumbnail(width=300, name='thumb'),
            ],
        )
    """

    def __init__(self, *args, processors: list[ImageProcessor] | None = None, **kwargs):
        self.processors = processors or []
        super().__init__(*args, **kwargs)

    def deconstruct(self) -> tuple:
        name, path, args, kwargs = super().deconstruct()
        if self.processors:
            kwargs["processors"] = self.processors
        return name, path, args, kwargs

    def contribute_to_class(self, cls: type, name: str, **kwargs: Any) -> None:
        super().contribute_to_class(cls, name, **kwargs)
        # Connect a post_save signal to run processors
        post_save.connect(self._run_processors, sender=cls, weak=False)

    def _run_processors(self, sender: type, instance: Any, **kwargs: Any) -> None:
        if not self.processors:
            return
        file_attr = getattr(instance, self.attname, None)
        if not file_attr or not file_attr.path:
            return
        for processor in self.processors:
            try:
                processor.process(file_attr.path)
            except Exception:
                pass
