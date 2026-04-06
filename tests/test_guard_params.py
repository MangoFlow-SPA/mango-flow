"""Tests for parameterized guards."""

import pytest
from django.http import HttpResponse

from mangoflow.decorators import guard


class TestGuardDecorator:
    def test_bare_guard(self):
        """@guard without args should still work (backward compat)."""
        @guard
        def my_guard(request):
            return None

        assert my_guard._is_guard is True
        result = my_guard("fake_request")
        assert result is None

    def test_guard_with_params(self):
        """@guard(role='admin') should inject params into the function call."""
        @guard(role="admin")
        def require_role(request, role="user"):
            if role == "admin":
                return HttpResponse("Blocked", status=403)
            return None

        assert require_role._is_guard is True
        assert require_role._guard_kwargs == {"role": "admin"}

        # Should receive the role param
        result = require_role("fake_request")
        assert result.status_code == 403

    def test_guard_params_override(self):
        """Guard params should be overridable by url kwargs."""
        @guard(role="editor")
        def require_role(request, role="user"):
            return role

        # When called with url_kwargs that override
        result = require_role("fake_request", role="admin")
        assert result == "admin"

    def test_guard_without_params_still_callable(self):
        """@guard decorated function should remain callable."""
        @guard
        def check_auth(request):
            if request == "authenticated":
                return None
            return HttpResponse("Not auth", status=401)

        assert check_auth("authenticated") is None
        assert check_auth("anonymous").status_code == 401

    def test_guard_multiple_params(self):
        """@guard with multiple params."""
        @guard(min_age=18, country="US")
        def age_gate(request, min_age=0, country=""):
            return f"age={min_age}, country={country}"

        result = age_gate("fake_request")
        assert result == "age=18, country=US"
