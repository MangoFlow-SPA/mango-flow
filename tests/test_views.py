"""Integration tests for layouts, guards, SPA middleware, and the view factory."""

from pathlib import Path

from django.conf import settings
from django.test import RequestFactory, override_settings

import pytest

from mangoflow.core.router.scanner import scan_pages
from mangoflow.core.router.naming import assign_names
from mangoflow.core.views import make_view


def _make_request(rf, path, spa=False, authenticated=False):
    """Helper to create a request with required attributes."""
    kwargs = {}
    if spa:
        kwargs["HTTP_X_MANGOFLOW_SPA"] = "true"
    request = rf.get(path, **kwargs)
    request.is_spa_request = spa

    from django.contrib.sessions.backends.db import SessionStore
    from django.contrib.auth.models import AnonymousUser

    request.session = SessionStore()
    if authenticated:
        class FakeUser:
            is_authenticated = True
        request.user = FakeUser()
    else:
        request.user = AnonymousUser()
    return request


@pytest.fixture
def pages_dir(tmp_path):
    """Create a pages/ tree for testing."""
    pages = tmp_path / "pages"
    pages.mkdir()

    (pages / "__layout.html").write_text(
        '<html><head>{% framework_head %}</head><body>'
        '<nav>NAVBAR</nav><main>{% page %}</main>'
        '{% framework_scripts %}</body></html>',
        encoding="utf-8",
    )
    (pages / "index.html").write_text("<h1>Home</h1>", encoding="utf-8")
    (pages / "about.html").write_text("<h1>About</h1>", encoding="utf-8")

    (pages / "blog").mkdir()
    (pages / "blog" / "__layout.html").write_text(
        '<div class="blog-wrapper">{% page %}</div>', encoding="utf-8"
    )
    (pages / "blog" / "index.html").write_text("<h1>Blog</h1>", encoding="utf-8")
    (pages / "blog" / "[slug].html").write_text(
        "<h1>Post: {{ url.slug }}</h1>", encoding="utf-8"
    )

    (pages / "dashboard").mkdir()
    (pages / "dashboard" / "__guard.py").write_text(
        "from mangoflow import guard\n"
        "from django.http import HttpResponse\n\n"
        "@guard\n"
        "def require_auth(request):\n"
        "    if not request.user.is_authenticated:\n"
        "        return HttpResponse('Login required', status=401)\n",
        encoding="utf-8",
    )
    (pages / "dashboard" / "index.html").write_text("<h1>Dashboard</h1>", encoding="utf-8")

    (pages / "api_section").mkdir()
    (pages / "api_section" / "__middleware.py").write_text(
        "from mangoflow import middleware\n\n"
        "@middleware\n"
        "def add_custom_header(request, response):\n"
        "    response['X-MangoFlow-Test'] = 'middleware-works'\n"
        "    return response\n",
        encoding="utf-8",
    )
    (pages / "api_section" / "index.html").write_text("<h1>API Section</h1>", encoding="utf-8")

    (pages / "__error.html").write_text(
        "<h1>Error {{ error.status }}</h1><p>{{ error.message }}</p>", encoding="utf-8"
    )

    # Override Django template dirs to include this temp directory
    new_templates = settings.TEMPLATES.copy()
    new_templates[0] = {**new_templates[0], "DIRS": [str(pages)]}

    return pages, new_templates


@pytest.fixture
def rf():
    return RequestFactory()


def _get_route(pages, name, namespace=""):
    routes = scan_pages(pages)
    assign_names(routes)
    return next(
        r for r in routes
        if r.route_name == name and r.namespace == namespace
    )


class TestLayoutCascade:
    def test_index_with_root_layout(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "index")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/"))
            content = response.content.decode()
            assert "<h1>Home</h1>" in content
            assert "NAVBAR" in content
            assert "<html>" in content

    def test_blog_nested_layout(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "index", "blog")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/blog/"))
            content = response.content.decode()
            assert "<h1>Blog</h1>" in content
            assert "blog-wrapper" in content
            assert "NAVBAR" in content

    def test_dynamic_param_in_template(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "detail", "blog")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/blog/hello/"), slug="hello-world")
            content = response.content.decode()
            assert "Post: hello-world" in content


class TestSPAFragment:
    def test_spa_request_no_layout(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "index")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/", spa=True))
            content = response.content.decode()
            assert "<h1>Home</h1>" in content
            assert "NAVBAR" not in content
            assert "<html>" not in content


class TestGuards:
    def test_guard_blocks_unauthenticated(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "index", "dashboard")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/dashboard/"))
            assert response.status_code == 401

    def test_guard_allows_authenticated(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "index", "dashboard")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/dashboard/", authenticated=True))
            assert response.status_code == 200
            assert "Dashboard" in response.content.decode()


class TestRouteMiddleware:
    def test_middleware_adds_header(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            route = _get_route(pages, "index", "api_section")
            view = make_view(route, pages)
            response = view(_make_request(rf, "/api_section/"))
            assert response["X-MangoFlow-Test"] == "middleware-works"


class TestErrorPages:
    def test_find_error_template(self, pages_dir):
        pages, _ = pages_dir
        from mangoflow.core.special_files import find_error_template
        result = find_error_template(pages, "/nonexistent")
        assert result is not None
        assert result[0].name == "__error.html"

    def test_render_error_page(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            from mangoflow.core.special_files import render_error_page
            request = _make_request(rf, "/nonexistent")
            response = render_error_page(pages, request, 404, "Page not found")
            assert response is not None
            assert response.status_code == 404
            assert "Error 404" in response.content.decode()
