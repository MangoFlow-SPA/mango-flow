"""Optimistic versioning model mixin.

VersionedModel adds a `version` field that auto-increments on save.
Concurrent saves with stale versions raise ConflictError.
"""

from __future__ import annotations

from django.db import models


class ConflictError(Exception):
    """Raised when a concurrent modification is detected."""

    def __init__(self, model_name: str, pk: object, current_version: int, attempted_version: int):
        self.model_name = model_name
        self.pk = pk
        self.current_version = current_version
        self.attempted_version = attempted_version
        super().__init__(
            f"Conflict on {model_name} pk={pk}: "
            f"version {attempted_version} is stale (current: {current_version})"
        )


class VersionedModel(models.Model):
    """Mixin that adds optimistic versioning to a model.

    Usage:
        class Post(VersionedModel):
            title = models.CharField(max_length=200)
    """

    version = models.PositiveIntegerField(default=1, editable=False)

    class Meta:
        abstract = True

    def save(self, **kwargs):
        if self.pk:
            # Update with version check
            updated = type(self).objects.filter(
                pk=self.pk, version=self.version
            ).update(version=models.F("version") + 1)

            if updated == 0:
                # Version mismatch — someone else modified this
                try:
                    current = type(self).objects.get(pk=self.pk)
                    raise ConflictError(
                        type(self).__name__, self.pk,
                        current.version, self.version,
                    )
                except type(self).DoesNotExist:
                    raise ConflictError(
                        type(self).__name__, self.pk, -1, self.version,
                    )

            # Refresh version from DB
            self.version = type(self).objects.filter(pk=self.pk).values_list(
                "version", flat=True
            ).first() or self.version + 1

            # Save remaining fields (excluding version which was already updated)
            kwargs.setdefault("update_fields", None)
            super().save(**kwargs)
        else:
            # New object — just save normally
            super().save(**kwargs)
