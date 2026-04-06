"""MangoFlow test client for testing actions and pages."""

from __future__ import annotations

import json
from typing import Any

from django.test import Client, RequestFactory

from mangoflow.core.actions.validation import validate_action_params, ValidationError


class MangoTestClient:
    """Enhanced test client for MangoFlow projects."""

    def __init__(self, user=None):
        self.client = Client()
        self.rf = RequestFactory()
        self.user = user
        if user:
            self.client.force_login(user)

    def get_page(self, path: str, **kwargs) -> Any:
        """GET a page and return the response."""
        return self.client.get(path, **kwargs)

    def spa_navigate(self, path: str) -> Any:
        """GET a page as SPA navigation (fragment response)."""
        return self.client.get(path, HTTP_X_MANGOFLOW_SPA="true")

    def call_action(self, action_name: str, **params: Any) -> dict:
        """Call a server action via HTTP POST and return the parsed JSON response."""
        response = self.client.post(
            f"/_mango/action/{action_name}",
            json.dumps({"params": params}),
            content_type="application/json",
        )
        return json.loads(response.content)

    def call_action_direct(self, action_name: str, **params: Any) -> Any:
        """Call a server action directly (bypass HTTP). Faster for unit tests."""
        from mangoflow.core.actions.registry import ensure_actions_scanned, get_action_registry

        ensure_actions_scanned()
        registry = get_action_registry()
        fn = registry.get_or_raise(action_name)

        validated = validate_action_params(fn, params)

        # Build a fake request
        request = self.rf.post("/")
        if self.user:
            request.user = self.user
        else:
            from django.contrib.auth.models import AnonymousUser
            request.user = AnonymousUser()

        return fn(request, **validated)
