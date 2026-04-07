"""Audit log — track who did what in the admin.

In-memory implementation. For production, persist to a model
or external log aggregator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class AuditEntry:
    """A single audit log entry."""
    user: str
    action: str  # create | update | delete | login | logout | custom
    target: str  # e.g. "blog.Post:42"
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "user": self.user,
            "action": self.action,
            "target": self.target,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


_log: list[AuditEntry] = []
_MAX_ENTRIES = 10_000


def log_audit(
    user: str,
    action: str,
    target: str,
    **metadata: Any,
) -> AuditEntry:
    """Record an audit entry."""
    entry = AuditEntry(user=user, action=action, target=target, metadata=metadata)
    _log.append(entry)
    # Trim if too large
    if len(_log) > _MAX_ENTRIES:
        del _log[: len(_log) - _MAX_ENTRIES]
    return entry


def get_audit_log(
    user: str | None = None,
    action: str | None = None,
    limit: int = 100,
) -> list[AuditEntry]:
    """Return entries, most recent first, optionally filtered."""
    results = list(reversed(_log))
    if user:
        results = [e for e in results if e.user == user]
    if action:
        results = [e for e in results if e.action == action]
    return results[:limit]


def clear_audit_log() -> None:
    _log.clear()


def setup_audit_signals() -> None:
    """Wire Django auth signals to audit log."""
    from django.contrib.auth.signals import user_logged_in, user_logged_out

    def _on_login(sender, request, user, **kwargs):
        log_audit(str(user), "login", "auth.User")

    def _on_logout(sender, request, user, **kwargs):
        if user:
            log_audit(str(user), "logout", "auth.User")

    user_logged_in.connect(_on_login, dispatch_uid="mangoflow.admin.audit.login")
    user_logged_out.connect(_on_logout, dispatch_uid="mangoflow.admin.audit.logout")
