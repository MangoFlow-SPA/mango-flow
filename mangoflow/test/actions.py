"""Test utilities for server actions."""

from __future__ import annotations

from typing import Any

from django.test import RequestFactory

from mangoflow.core.actions.validation import validate_action_params


class ActionTestCase:
    """Mixin for testing server actions."""

    @staticmethod
    def call_action(fn: Any, user=None, **params: Any) -> Any:
        """Call an action function directly with validated params.

        Usage:
            result = ActionTestCase.call_action(my_action, title='Hello')
        """
        validated = validate_action_params(fn, params)

        rf = RequestFactory()
        request = rf.post("/")

        if user:
            request.user = user
        else:
            from django.contrib.auth.models import AnonymousUser
            request.user = AnonymousUser()

        from django.contrib.sessions.backends.db import SessionStore
        request.session = SessionStore()

        return fn(request, **validated)
