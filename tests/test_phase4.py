"""Tests for Phase 4: test utilities, auth, pagination."""

import pytest
from django.test import RequestFactory

from mangoflow.core.actions.decorator import action
from mangoflow.test import ActionTestCase, render_component, MangoTestClient
from mangoflow.core.pagination.paginator import paginate_queryset
from mangoflow.core.pagination.styles import render_pagination


# ── Step 1: Test Utilities ──


class TestActionTestCase:
    def test_call_action_returns_result(self):
        @action
        def echo(request, msg: str):
            return {"echo": msg}

        result = ActionTestCase.call_action(echo, msg="hello")
        assert result == {"echo": "hello"}

    def test_call_action_validates_params(self):
        @action
        def strict(request, count: int):
            return count

        from mangoflow.core.actions.validation import ValidationError

        with pytest.raises(ValidationError):
            ActionTestCase.call_action(strict)  # missing required 'count'

    def test_call_action_with_user(self):
        @action
        def whoami(request):
            return {"user": str(request.user)}

        result = ActionTestCase.call_action(whoami)
        assert "Anonymous" in result["user"]


class TestMangoTestClient:
    @pytest.mark.django_db
    def test_client_get_page(self):
        client = MangoTestClient()
        response = client.get_page("/")
        # Should get some response (may be 200 or 404 depending on routes)
        assert response.status_code in (200, 404, 302)


# ── Step 2: Auth Guards ──


class TestAuthGuards:
    def test_require_auth_blocks_anonymous(self):
        from mangoflow.core.auth.guards import require_auth

        rf = RequestFactory()
        request = rf.get("/protected")
        from django.contrib.auth.models import AnonymousUser

        request.user = AnonymousUser()

        result = require_auth(request)
        assert result is not None  # Should return redirect
        assert result.status_code == 302

    def test_require_auth_allows_authenticated(self):
        from mangoflow.core.auth.guards import require_auth

        rf = RequestFactory()
        request = rf.get("/protected")

        class FakeUser:
            is_authenticated = True

        request.user = FakeUser()
        result = require_auth(request)
        assert result is None  # Access granted

    def test_require_permission_factory(self):
        from mangoflow.core.auth.guards import require_permission

        guard_fn = require_permission("blog.add_post")
        assert guard_fn._is_guard is True


@pytest.mark.django_db
class TestAuthActions:
    def test_register_creates_user(self):
        from mangoflow.core.auth.actions import auth_register
        from django.contrib.auth import get_user_model

        User = get_user_model()
        initial_count = User.objects.count()

        result = ActionTestCase.call_action(
            auth_register,
            email="test@example.com",
            password="securepass123",
            name="Test",
        )

        assert "redirect" in result
        assert User.objects.count() == initial_count + 1

    def test_register_duplicate_email(self):
        from mangoflow.core.auth.actions import auth_register
        from django.contrib.auth import get_user_model

        User = get_user_model()
        User.objects.create_user(username="dupe@test.com", email="dupe@test.com", password="pass")

        result = ActionTestCase.call_action(
            auth_register,
            email="dupe@test.com",
            password="pass123",
        )

        assert result.get("status") == "error"

    def test_login_invalid_credentials(self):
        from mangoflow.core.auth.actions import auth_login

        result = ActionTestCase.call_action(
            auth_login,
            email="nobody@test.com",
            password="wrongpass",
        )

        assert result.get("status") == "error"

    def test_logout_action(self):
        from mangoflow.core.auth.actions import auth_logout

        result = ActionTestCase.call_action(auth_logout)
        assert "redirect" in result


# ── Step 3: Pagination ──


class TestPaginator:
    def test_basic_pagination(self):
        items = list(range(25))
        result = paginate_queryset(items, None, per_page=10)

        assert result["page"] == 1
        assert result["pages"] == 3
        assert result["total"] == 25
        assert len(result["items"]) == 10
        assert result["has_next"] is True
        assert result["has_prev"] is False

    def test_page_from_request(self):
        rf = RequestFactory()
        request = rf.get("/?page=2")

        items = list(range(25))
        result = paginate_queryset(items, request, per_page=10)

        assert result["page"] == 2
        assert result["has_prev"] is True

    def test_empty_queryset(self):
        result = paginate_queryset([], None, per_page=10)
        assert result["total"] == 0
        assert result["pages"] == 1
        assert result["items"] == []

    def test_out_of_range_page(self):
        rf = RequestFactory()
        request = rf.get("/?page=999")

        result = paginate_queryset(list(range(5)), request, per_page=10)
        assert result["page"] == 1  # Falls back to last page


class TestPaginationStyles:
    def _make_page_data(self, page=1, pages=3, total=25):
        return {
            "page": page, "pages": pages, "total": total,
            "has_next": page < pages, "has_prev": page > 1,
            "next_page": page + 1 if page < pages else None,
            "prev_page": page - 1 if page > 1 else None,
            "page_range": list(range(1, pages + 1)),
            "items": [],
        }

    def test_numbered_style(self):
        html = render_pagination(self._make_page_data(), "numbered")
        assert "mango-pagination" in html
        assert 'aria-current="page"' in html
        assert "page=2" in html

    def test_simple_style(self):
        html = render_pagination(self._make_page_data(page=2), "simple")
        assert "Previous" in html
        assert "Next" in html

    def test_infinite_style(self):
        html = render_pagination(self._make_page_data(), "infinite")
        assert 'data-mango-pagination="infinite"' in html

    def test_load_more_style(self):
        html = render_pagination(self._make_page_data(), "load_more")
        assert "Load more" in html
        assert 'data-mango-pagination="load_more"' in html

    def test_no_next_page_empty(self):
        html = render_pagination(self._make_page_data(page=3, pages=3), "infinite")
        assert html == ""  # No more pages

    def test_paginate_template_tag(self):
        from django.template import Template, Context

        tpl = Template("{% paginate items per_page=2 style='numbered' %}")
        html = tpl.render(Context({"items": list(range(10))}))
        assert "mango-pagination" in html
