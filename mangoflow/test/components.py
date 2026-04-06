"""Test utilities for components."""

from __future__ import annotations

from typing import Any

from django.test import RequestFactory

from mangoflow.core.components.renderer import render_component as _render


def render_component(
    name: str,
    props: dict[str, Any] | None = None,
    slot_content: str = "",
    named_slots: dict[str, str] | None = None,
) -> str:
    """Render a component in isolation for testing.

    Returns the rendered HTML string.

    Usage:
        html = render_component('ui/card', {'title': 'Hello', 'variant': 'primary'})
        assert 'Hello' in html
    """
    rf = RequestFactory()
    request = rf.get("/")

    from django.contrib.auth.models import AnonymousUser
    from django.contrib.sessions.backends.db import SessionStore

    request.user = AnonymousUser()
    request.session = SessionStore()

    return _render(
        name=name,
        props=props or {},
        request=request,
        slot_content=slot_content,
        named_slots=named_slots,
    )
