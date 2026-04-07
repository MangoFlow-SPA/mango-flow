"""MangoFlow admin suite — theme, dashboard, audit log, tasks panel."""

from mangoflow.core.admin.dashboard import (
    DashboardWidget,
    register_widget,
    get_widgets,
    clear_widgets,
)
from mangoflow.core.admin.audit import (
    AuditEntry,
    log_audit,
    get_audit_log,
    clear_audit_log,
)

__all__ = [
    "DashboardWidget",
    "register_widget",
    "get_widgets",
    "clear_widgets",
    "AuditEntry",
    "log_audit",
    "get_audit_log",
    "clear_audit_log",
]
