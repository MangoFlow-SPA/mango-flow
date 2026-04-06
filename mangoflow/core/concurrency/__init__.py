"""MangoFlow concurrency — optimistic versioning."""

from mangoflow.core.concurrency.versioned import VersionedModel, ConflictError

__all__ = ["VersionedModel", "ConflictError"]
