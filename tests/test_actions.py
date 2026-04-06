"""Tests for the MangoFlow server actions system."""

import json
from pathlib import Path
from typing import Optional, Literal

import pytest
from django.test import RequestFactory

from mangoflow.core.actions.decorator import action, ActionMeta
from mangoflow.core.actions.registry import ActionRegistry
from mangoflow.core.actions.validation import validate_action_params, ValidationError


# ── Decorator ──


class TestActionDecorator:
    def test_bare_decorator(self):
        """@action without args should mark the function."""
        @action
        def my_action(request):
            pass

        assert my_action._is_action is True
        assert my_action._action_meta.atomic is True  # default

    def test_decorator_with_options(self):
        """@action(options) should store metadata."""
        @action(auth_required=True, rate_limit="10/m", atomic=False)
        def my_action(request):
            pass

        assert my_action._is_action is True
        assert my_action._action_meta.auth_required is True
        assert my_action._action_meta.rate_limit == "10/m"
        assert my_action._action_meta.atomic is False

    def test_function_still_callable(self):
        """Decorated function should still be callable."""
        @action
        def add(request, a: int = 0, b: int = 0):
            return a + b

        result = add(None, a=2, b=3)
        assert result == 5


# ── Registry ──


class TestActionRegistry:
    def test_scan_discovers_actions(self, tmp_path):
        actions_dir = tmp_path / "actions"
        actions_dir.mkdir()
        (actions_dir / "blog.py").write_text(
            "from mangoflow.core.actions.decorator import action\n\n"
            "@action\n"
            "def create_post(request, title: str):\n"
            "    return {'title': title}\n",
            encoding="utf-8",
        )

        registry = ActionRegistry()
        registry.scan(actions_dir)

        assert registry.get("blog.create_post") is not None

    def test_scan_ignores_non_decorated(self, tmp_path):
        actions_dir = tmp_path / "actions"
        actions_dir.mkdir()
        (actions_dir / "helpers.py").write_text(
            "def not_an_action():\n"
            "    pass\n",
            encoding="utf-8",
        )

        registry = ActionRegistry()
        registry.scan(actions_dir)

        assert registry.get("helpers.not_an_action") is None

    def test_get_or_raise(self, tmp_path):
        registry = ActionRegistry()
        with pytest.raises(ValueError, match="not found"):
            registry.get_or_raise("nonexistent")

    def test_scan_empty_dir(self, tmp_path):
        actions_dir = tmp_path / "actions"
        actions_dir.mkdir()

        registry = ActionRegistry()
        registry.scan(actions_dir)

        assert registry.all() == {}

    def test_nested_modules(self, tmp_path):
        actions_dir = tmp_path / "actions"
        (actions_dir / "shop").mkdir(parents=True)
        (actions_dir / "shop" / "cart.py").write_text(
            "from mangoflow.core.actions.decorator import action\n\n"
            "@action\n"
            "def add_item(request, product_id: int):\n"
            "    return {'added': product_id}\n",
            encoding="utf-8",
        )

        registry = ActionRegistry()
        registry.scan(actions_dir)

        assert registry.get("shop.cart.add_item") is not None


# ── Validation ──


class TestValidation:
    def test_validates_required_params(self):
        @action
        def my_action(request, title: str, count: int):
            pass

        with pytest.raises(ValidationError) as exc_info:
            validate_action_params(my_action, {})

        assert "title" in exc_info.value.errors
        assert "count" in exc_info.value.errors

    def test_coerces_int(self):
        @action
        def my_action(request, count: int):
            pass

        result = validate_action_params(my_action, {"count": "42"})
        assert result["count"] == 42
        assert isinstance(result["count"], int)

    def test_coerces_float(self):
        @action
        def my_action(request, price: float):
            pass

        result = validate_action_params(my_action, {"price": "9.99"})
        assert result["price"] == 9.99

    def test_coerces_bool(self):
        @action
        def my_action(request, published: bool):
            pass

        result = validate_action_params(my_action, {"published": "true"})
        assert result["published"] is True

    def test_optional_param(self):
        @action
        def my_action(request, title: str, subtitle: Optional[str] = None):
            pass

        result = validate_action_params(my_action, {"title": "Hello"})
        assert result["title"] == "Hello"
        assert result["subtitle"] is None

    def test_literal_param(self):
        @action
        def my_action(request, status: Literal["draft", "published"]):
            pass

        result = validate_action_params(my_action, {"status": "draft"})
        assert result["status"] == "draft"

    def test_literal_invalid(self):
        @action
        def my_action(request, status: Literal["draft", "published"]):
            pass

        with pytest.raises(ValidationError):
            validate_action_params(my_action, {"status": "invalid"})

    def test_default_value(self):
        @action
        def my_action(request, page: int = 1):
            pass

        result = validate_action_params(my_action, {})
        assert result["page"] == 1

    def test_invalid_int(self):
        @action
        def my_action(request, count: int):
            pass

        with pytest.raises(ValidationError):
            validate_action_params(my_action, {"count": "not_a_number"})


# ── RPC View ──


@pytest.mark.django_db
class TestActionView:
    @pytest.fixture
    def rf(self):
        return RequestFactory()

    @pytest.fixture
    def registry_with_action(self):
        """Set up a temporary action registry."""
        from mangoflow.core.actions import registry as reg_module

        old_registry = reg_module._registry
        test_registry = ActionRegistry()

        @action
        def echo(request, message: str):
            return {"echo": message}

        @action(auth_required=True)
        def protected(request):
            return {"user": "ok"}

        test_registry.register("test.echo", echo)
        test_registry.register("test.protected", protected)
        reg_module._registry = test_registry
        reg_module._registry._scanned = True

        yield test_registry

        reg_module._registry = old_registry

    def test_action_call(self, rf, registry_with_action):
        from mangoflow.core.actions.views import action_dispatch
        from django.contrib.auth.models import AnonymousUser
        from django.contrib.sessions.backends.db import SessionStore

        request = rf.post(
            "/_mango/action/test.echo",
            json.dumps({"params": {"message": "hello"}}),
            content_type="application/json",
        )
        request.user = AnonymousUser()
        request.session = SessionStore()

        response = action_dispatch(request, "test.echo")
        assert response.status_code == 200

        data = json.loads(response.content)
        assert data["status"] == "success"
        assert data["data"]["echo"] == "hello"

    def test_action_not_found(self, rf, registry_with_action):
        from mangoflow.core.actions.views import action_dispatch
        from django.contrib.auth.models import AnonymousUser

        request = rf.post("/_mango/action/nonexistent", "{}", content_type="application/json")
        request.user = AnonymousUser()

        response = action_dispatch(request, "nonexistent")
        assert response.status_code == 404

    def test_action_validation_error(self, rf, registry_with_action):
        from mangoflow.core.actions.views import action_dispatch
        from django.contrib.auth.models import AnonymousUser

        request = rf.post(
            "/_mango/action/test.echo",
            json.dumps({"params": {}}),  # Missing required 'message'
            content_type="application/json",
        )
        request.user = AnonymousUser()

        response = action_dispatch(request, "test.echo")
        assert response.status_code == 400

        data = json.loads(response.content)
        assert data["status"] == "validation_error"
        assert "message" in data["errors"]

    def test_action_auth_required(self, rf, registry_with_action):
        from mangoflow.core.actions.views import action_dispatch
        from django.contrib.auth.models import AnonymousUser

        request = rf.post("/_mango/action/test.protected", "{}", content_type="application/json")
        request.user = AnonymousUser()

        response = action_dispatch(request, "test.protected")
        assert response.status_code == 401

    def test_method_not_allowed(self, rf, registry_with_action):
        from mangoflow.core.actions.views import action_dispatch
        from django.contrib.auth.models import AnonymousUser

        request = rf.get("/_mango/action/test.echo")
        request.user = AnonymousUser()

        response = action_dispatch(request, "test.echo")
        assert response.status_code == 405
