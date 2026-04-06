"""Runtime N+1 query detection for development mode.

Monitors SQL queries during request processing and detects patterns
where the same query template is executed multiple times (N+1 problem).

Usage:
  Activated automatically in dev mode as a Django middleware.
  Can also be used as a context manager for testing.
"""

from __future__ import annotations

import logging
import re
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from django.conf import settings
from django.db import connection

logger = logging.getLogger("mangoflow.perf")


@dataclass
class NPlusOneWarning:
    """Describes a detected N+1 query pattern."""
    query_pattern: str  # Normalized SQL pattern
    count: int  # Number of times it was executed
    total_time_ms: float  # Total time spent on these queries
    sample_sql: str  # One example of the actual SQL


class NPlusOneDetector:
    """Context manager that detects N+1 queries within a scope.

    Usage:
        with NPlusOneDetector() as detector:
            # ... code that runs queries ...
        for warning in detector.warnings:
            print(warning)
    """

    threshold: int  # Minimum repeated queries to trigger a warning

    def __init__(self, threshold: int = 3):
        self.threshold = threshold
        self.warnings: list[NPlusOneWarning] = []
        self._initial_count: int = 0

    def __enter__(self) -> NPlusOneDetector:
        # Force debug cursor to capture queries
        self._old_force_debug = connection.force_debug_cursor
        connection.force_debug_cursor = True
        self._initial_count = len(connection.queries)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        queries = connection.queries[self._initial_count:]
        self._analyze(queries)
        connection.force_debug_cursor = self._old_force_debug
        return None

    def _analyze(self, queries: list[dict[str, str]]) -> None:
        """Analyze captured queries for N+1 patterns."""
        # Group queries by normalized pattern
        pattern_groups: dict[str, list[dict[str, str]]] = defaultdict(list)

        for query in queries:
            sql = query.get("sql", "")
            normalized = _normalize_sql(sql)
            pattern_groups[normalized].append(query)

        # Find patterns that repeat more than threshold times
        for pattern, group in pattern_groups.items():
            if len(group) >= self.threshold:
                total_time = sum(float(q.get("time", 0)) for q in group)
                self.warnings.append(NPlusOneWarning(
                    query_pattern=pattern,
                    count=len(group),
                    total_time_ms=total_time * 1000,
                    sample_sql=group[0].get("sql", ""),
                ))


class NPlusOneMiddleware:
    """Django middleware that detects N+1 queries per request in dev mode."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not settings.DEBUG:
            return self.get_response(request)

        with NPlusOneDetector(threshold=3) as detector:
            response = self.get_response(request)

        for warning in detector.warnings:
            logger.warning(
                "N+1 detected: %s (query repeated %d times, %.1fms total)\n"
                "  Sample: %s\n"
                "  Fix: add select_related or prefetch_related to the {% query %} tag,\n"
                "  or run: mango optimize",
                warning.query_pattern[:80],
                warning.count,
                warning.total_time_ms,
                warning.sample_sql[:120],
            )

        # Add header with query count for DevTools
        if hasattr(connection, "queries"):
            response["X-MangoFlow-Queries"] = str(len(connection.queries))

        return response


def _normalize_sql(sql: str) -> str:
    """Normalize SQL by replacing literal values with placeholders.

    This groups identical query structures together regardless of
    the specific parameter values.

    Example:
        SELECT ... WHERE id = 1  ->  SELECT ... WHERE id = ?
        SELECT ... WHERE id = 2  ->  SELECT ... WHERE id = ?
        Both map to the same pattern.
    """
    if not sql:
        return ""

    # Replace quoted strings
    normalized = re.sub(r"'[^']*'", "'?'", sql)
    # Replace numbers
    normalized = re.sub(r"\b\d+\b", "?", normalized)
    # Collapse whitespace
    normalized = re.sub(r"\s+", " ", normalized).strip()

    return normalized
