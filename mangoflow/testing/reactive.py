"""ReactiveTestCase — assert against rendered SPA templates without a browser.

This is a server-side helper. It renders a Django template and exposes
assertions over the resulting HTML — directives, action references, and
DOM-like queries. For real browser tests, use Playwright separately.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Any

from django.template import Context, Template
from django.test import TestCase


def render_template(source: str, context: dict[str, Any] | None = None) -> str:
    """Render a Django template string with the given context."""
    return Template(source).render(Context(context or {}))


class _TagCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags: list[tuple[str, dict[str, str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append((tag, {k: (v or "") for k, v in attrs}))


def parse_tags(html: str) -> list[tuple[str, dict[str, str]]]:
    p = _TagCollector()
    p.feed(html)
    return p.tags


class ReactiveTestCase(TestCase):
    """Base class for tests asserting on rendered MangoFlow templates."""

    def render(self, source: str, **context: Any) -> str:
        return render_template(source, context)

    def assertHasDirective(self, html: str, directive: str) -> None:
        """Assert an x-* directive (or any attribute) appears in the HTML."""
        if directive not in html:
            raise AssertionError(f"directive {directive!r} not found in HTML")

    def assertHasAction(self, html: str, action_name: str) -> None:
        """Assert that x-action='<name>' appears."""
        pattern = rf'x-action=["\']{re.escape(action_name)}["\']'
        if not re.search(pattern, html):
            raise AssertionError(f"action {action_name!r} not bound in HTML")

    def assertTagCount(self, html: str, tag: str, count: int) -> None:
        tags = parse_tags(html)
        actual = sum(1 for t, _ in tags if t == tag)
        if actual != count:
            raise AssertionError(f"expected {count} <{tag}>, found {actual}")

    def assertHasAttr(self, html: str, tag: str, attr: str, value: str | None = None) -> None:
        for t, attrs in parse_tags(html):
            if t != tag:
                continue
            if attr in attrs and (value is None or attrs[attr] == value):
                return
        raise AssertionError(f"<{tag} {attr}={value!r}> not found")
