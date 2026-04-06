"""Integration tests for layouts, guards, SPA middleware, and the view factory.

These tests bootstrap a full Django environment with a temporary project.
"""

from pathlib import Path

import django
from django.conf import settings
from django.test import RequestFactory

import pytest

from mangoflow.conf.config import Config
from mangoflow.conf.settings_generator import generate_settings
from mangoflow.core.router.scanner import scan_pages
from mangoflow.core.router.naming import assign_names
from mangoflow.core.views import make_view


def _setup_django(project_dir: Path):
    """Configure Django for a temporary project directory."""
    if settings.configured:
        return
    config = Config(name="testproject", debug=True, secret_key="test-secret-key-12345")
    settings_dict = generate_settings(config, project_dir)
    settings.configure(**settings_dict)
    django.setup()


@pytest.fixture(scope="module")
def project_dir(tmp_path_factory):
    """Create a full temporary MangoFlow project for integration tests."""
    base = tmp_path_factory.mktemp("project")

    # Required dirs
    (base / "static").mkdir()
    (base / "templates").mkdir()
    (base / "components").mkdir()
    pages = base / "pages"
    pages.mkdir()

    # Root layout
    (pages / "__layout.html").write_text(
        '<html><head>{% framework_head %}</head><body>'
        '<nav>NAVBAR</nav><main>{% page %}</main>'
        '{% framework_scripts %}</body></html>',
        encoding="utf-8",
    )

    # Index page
    (pages / "index.html").write_text(
        "<h1>Home</h1>",
        encoding="utf-8",
    )

    # About page
    (pages / "about.html").write_text(
        "<h1>About</h1>",
        encoding="utf-8",
    )

    # Blog section with nested layout
    (pages / "blog").mkdir()
    (pages / "blog" / "__layout.html").write_text(
        '<div class="blog-wrapper">{% page %}</div>',
        encoding="utf-8",
    )
    (pages / "blog" / "index.html").write_text(
        "<h1>Blog</h1>",
        encoding="utf-8",
    )
    (pages / "blog" / "[slug].html").write_text(
        "<h1>Post: {{ url.slug }}</h1>",
        encoding="utf-8",
    )

    # Dashboard with guard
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
    (pages / "dashboard" / "index.html").write_text(
        "<h1>Dashboard</h1>",
        encoding="utf-8",
    )

    # Section with middleware
    (pages / "api_section").mkdir()
    (pages / "api_section" / "__middleware.py").write_text(
        "from mangoflow import middleware\n\n"
        "@middleware\n"
        "def add_custom_header(request, response):\n"
        "    response['X-MangoFlow-Test'] = 'middleware-works'\n"
        "    return response\n",
        encoding="utf-8",
    )
    (pages / "api_section" / "index.html").write_text(
        "<h1>API Section</h1>",
        encoding="utf-8",
    )

    # Error page
    (pages / "__error.html").write_text(
        "<h1>Error {{ error.status }}</h1><p>{{ error.message }}</p>",
        encoding="utf-8",
    )

    _setup_django(base)

    return base


@pytest.fixture
def rf():
    """Django RequestFactory."""
    return RequestFactory()


# ── Layout tests ──


class TestLayoutCascade:
    def test_index_with_root_layout(self, project_dir, rf):
        """Index page should be wrapped by root layout."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        index_route = next(r for r in routes if r.route_name == "index" and not r.namespace)
        view = make_view(index_route, pages)

        request = rf.get("/")
        request.is_spa_request = False
        # Add required attributes for Django template rendering
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = view(request)
        content = response.content.decode()

        assert "<h1>Home</h1>" in content
        assert "NAVBAR" in content
        assert "<html>" in content

    def test_blog_nested_layout(self, project_dir, rf):
        """Blog page should have both root and blog layouts."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        blog_route = next(
            r for r in routes if r.route_name == "index" and r.namespace == "blog"
        )
        view = make_view(blog_route, pages)

        request = rf.get("/blog/")
        request.is_spa_request = False
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = view(request)
        content = response.content.decode()

        assert "<h1>Blog</h1>" in content
        assert "blog-wrapper" in content  # Blog layout
        assert "NAVBAR" in content  # Root layout

    def test_dynamic_param_in_template(self, project_dir, rf):
        """Dynamic params should be available as url.* in templates."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        slug_route = next(r for r in routes if r.route_name == "detail")
        view = make_view(slug_route, pages)

        request = rf.get("/blog/hello-world/")
        request.is_spa_request = False
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = view(request, slug="hello-world")
        content = response.content.decode()

        assert "Post: hello-world" in content


# ── SPA fragment tests ──


class TestSPAFragment:
    def test_spa_request_no_layout(self, project_dir, rf):
        """SPA request should return page content without layouts."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        index_route = next(r for r in routes if r.route_name == "index" and not r.namespace)
        view = make_view(index_route, pages)

        request = rf.get("/", HTTP_X_MANGOFLOW_SPA="true")
        request.is_spa_request = True
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = view(request)
        content = response.content.decode()

        assert "<h1>Home</h1>" in content
        assert "NAVBAR" not in content  # No layout!
        assert "<html>" not in content  # No layout!


# ── Guard tests ──


class TestGuards:
    def test_guard_blocks_unauthenticated(self, project_dir, rf):
        """Dashboard guard should block unauthenticated users."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        dash_route = next(
            r for r in routes if r.route_name == "index" and r.namespace == "dashboard"
        )
        view = make_view(dash_route, pages)

        request = rf.get("/dashboard/")
        request.is_spa_request = False
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = view(request)
        assert response.status_code == 401
        assert "Login required" in response.content.decode()

    def test_guard_allows_authenticated(self, project_dir, rf):
        """Dashboard guard should allow authenticated users."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        dash_route = next(
            r for r in routes if r.route_name == "index" and r.namespace == "dashboard"
        )
        view = make_view(dash_route, pages)

        request = rf.get("/dashboard/")
        request.is_spa_request = False
        from django.contrib.sessions.backends.db import SessionStore

        request.session = SessionStore()

        # Mock authenticated user
        class FakeUser:
            is_authenticated = True

        request.user = FakeUser()

        response = view(request)
        assert response.status_code == 200
        assert "Dashboard" in response.content.decode()


# ── Route middleware tests ──


class TestRouteMiddleware:
    def test_middleware_adds_header(self, project_dir, rf):
        """Route middleware should add custom header to response."""
        pages = project_dir / "pages"
        routes = scan_pages(pages)
        assign_names(routes)

        api_route = next(
            r for r in routes if r.route_name == "index" and r.namespace == "api_section"
        )
        view = make_view(api_route, pages)

        request = rf.get("/api_section/")
        request.is_spa_request = False
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = view(request)
        assert response.status_code == 200
        assert response["X-MangoFlow-Test"] == "middleware-works"


# ── Error page tests ──


class TestErrorPages:
    def test_find_error_template(self, project_dir):
        """Should find root __error.html."""
        from mangoflow.core.special_files import find_error_template

        pages = project_dir / "pages"
        result = find_error_template(pages, "/nonexistent")
        assert result is not None
        path, layouts = result
        assert path.name == "__error.html"

    def test_render_error_page(self, project_dir, rf):
        """Should render error page with status and message."""
        from mangoflow.core.special_files import render_error_page

        pages = project_dir / "pages"
        request = rf.get("/nonexistent")
        request.is_spa_request = False
        from django.contrib.sessions.backends.db import SessionStore
        from django.contrib.auth.models import AnonymousUser

        request.session = SessionStore()
        request.user = AnonymousUser()

        response = render_error_page(pages, request, 404, "Page not found")
        assert response is not None
        assert response.status_code == 404
        assert "Error 404" in response.content.decode()
