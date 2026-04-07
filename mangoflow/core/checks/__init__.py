"""Custom check registry — @check decorator + auto-discovery."""

from mangoflow.core.checks.registry import (
    CheckIssue,
    check,
    get_checks,
    clear_checks,
    run_all_checks,
    autodiscover_checks,
)

__all__ = [
    "CheckIssue",
    "check",
    "get_checks",
    "clear_checks",
    "run_all_checks",
    "autodiscover_checks",
]
