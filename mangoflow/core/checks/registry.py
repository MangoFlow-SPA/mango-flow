"""Custom check registry.

Usage:
    from mangoflow.core.checks import check, CheckIssue

    @check(name="no_print", severity="warning")
    def no_print_statements():
        # return None if OK, or a CheckIssue
        return CheckIssue("Found print() in production code", hint="use logging")
"""

from __future__ import annotations

import importlib
import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable


@dataclass
class CheckIssue:
    message: str
    hint: str = ""
    severity: str = "warning"  # info | warning | error


@dataclass
class CheckEntry:
    name: str
    fn: Callable[[], CheckIssue | list[CheckIssue] | None]
    severity: str
    description: str = ""


_registry: list[CheckEntry] = []


def check(
    name: str | None = None,
    severity: str = "warning",
    description: str = "",
):
    """Register a check function. Can be used as @check or @check(name=...)."""
    def decorator(fn: Callable):
        entry = CheckEntry(
            name=name or fn.__name__,
            fn=fn,
            severity=severity,
            description=description or (fn.__doc__ or "").strip().split("\n")[0],
        )
        _registry.append(entry)
        return fn

    # Allow bare @check usage
    if callable(name):
        fn = name
        name = None
        return decorator(fn)
    return decorator


def get_checks() -> list[CheckEntry]:
    return list(_registry)


def clear_checks() -> None:
    _registry.clear()


def run_all_checks() -> list[tuple[CheckEntry, CheckIssue]]:
    """Run every registered check. Returns a list of (entry, issue) tuples."""
    results: list[tuple[CheckEntry, CheckIssue]] = []
    for entry in _registry:
        try:
            outcome = entry.fn()
        except Exception as e:
            results.append((
                entry,
                CheckIssue(
                    message=f"check raised: {e}",
                    severity="error",
                ),
            ))
            continue
        if outcome is None:
            continue
        if isinstance(outcome, CheckIssue):
            outcome.severity = outcome.severity or entry.severity
            results.append((entry, outcome))
        elif isinstance(outcome, Iterable):
            for issue in outcome:
                if isinstance(issue, CheckIssue):
                    issue.severity = issue.severity or entry.severity
                    results.append((entry, issue))
    return results


def autodiscover_checks(project_dir: Path | str) -> int:
    """Import every .py file in `<project_dir>/checks/` so decorators run."""
    project_dir = Path(project_dir)
    checks_dir = project_dir / "checks"
    if not checks_dir.is_dir():
        return 0
    loaded = 0
    for path in checks_dir.glob("*.py"):
        if path.name.startswith("_"):
            continue
        module_name = f"_mangoflow_checks_{path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        loaded += 1
    return loaded
