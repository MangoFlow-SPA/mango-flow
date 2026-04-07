"""Tests for the Performance & Static sprint."""

import time
from pathlib import Path

import pytest


# ── SSG Detector ──


class TestStaticDetector:
    def test_detects_static_directive(self):
        from mangoflow.core.static_gen.detector import parse_static_directive

        source = "{# @static #}\n<h1>Static page</h1>"
        directive = parse_static_directive(source)
        assert directive.enabled is True
        assert directive.revalidate == 0

    def test_detects_isr_directive(self):
        from mangoflow.core.static_gen.detector import parse_static_directive

        source = "{# @static revalidate=3600 #}\n<h1>ISR page</h1>"
        directive = parse_static_directive(source)
        assert directive.enabled is True
        assert directive.revalidate == 3600

    def test_no_directive(self):
        from mangoflow.core.static_gen.detector import parse_static_directive

        source = "<h1>Regular page</h1>"
        directive = parse_static_directive(source)
        assert directive.enabled is False

    def test_is_static_page_from_file(self, tmp_path):
        from mangoflow.core.static_gen.detector import is_static_page

        f = tmp_path / "test.html"
        f.write_text("{# @static #}\n<h1>Test</h1>", encoding="utf-8")

        directive = is_static_page(f)
        assert directive.enabled is True


# ── SSG Cache ──


class TestStaticCache:
    def setup_method(self):
        from mangoflow.core.static_gen.cache import clear_all
        clear_all()

    def test_set_and_get(self):
        from mangoflow.core.static_gen.cache import set_static_html, get_static_html

        set_static_html("blog:index", "<h1>Cached</h1>")
        assert get_static_html("blog:index") == "<h1>Cached</h1>"

    def test_cache_miss(self):
        from mangoflow.core.static_gen.cache import get_static_html

        assert get_static_html("nonexistent") is None

    def test_isr_not_stale_immediately(self):
        from mangoflow.core.static_gen.cache import set_static_html, get_static_meta

        set_static_html("page", "<p>html</p>", revalidate=3600)
        meta = get_static_meta("page")
        assert meta is not None
        assert meta["is_stale"] is False

    def test_pure_ssg_never_stale(self):
        from mangoflow.core.static_gen.cache import set_static_html, get_static_meta

        set_static_html("page", "<p>html</p>", revalidate=0)
        meta = get_static_meta("page")
        assert meta["is_stale"] is False

    def test_invalidate_page(self):
        from mangoflow.core.static_gen.cache import (
            set_static_html, get_static_html, invalidate_page,
        )

        set_static_html("blog:detail(slug=hello)", "<p>cached</p>")
        assert get_static_html("blog:detail(slug=hello)") is not None

        invalidate_page("blog:detail", slug="hello")
        assert get_static_html("blog:detail(slug=hello)") is None

    def test_stats(self):
        from mangoflow.core.static_gen.cache import set_static_html, stats

        set_static_html("a", "html")
        set_static_html("b", "html")

        s = stats()
        assert s["entries"] == 2


# ── @static_paths ──


class TestStaticPaths:
    def test_decorator_marks_function(self):
        from mangoflow.core.static_gen import static_paths

        @static_paths
        def get_paths():
            return [{"slug": "a"}, {"slug": "b"}]

        assert get_paths._is_static_paths is True
        assert get_paths() == [{"slug": "a"}, {"slug": "b"}]


# ── Lazy image filter ──


class TestLazyImg:
    def test_adds_loading_lazy(self):
        from django.template import Template, Context

        tpl = Template('{{ html|lazy_img }}')
        result = tpl.render(Context({"html": '<img src="photo.jpg">'}))
        assert 'loading="lazy"' in result

    def test_preserves_existing_loading(self):
        from django.template import Template, Context

        tpl = Template('{{ html|lazy_img }}')
        result = tpl.render(Context({"html": '<img src="x.jpg" loading="eager">'}))
        # Should not add a second loading attribute
        assert result.count("loading=") == 1
        assert "eager" in result

    def test_multiple_images(self):
        from django.template import Template, Context

        tpl = Template('{{ html|lazy_img }}')
        result = tpl.render(Context({"html": '<img src="a.jpg"><p>x</p><img src="b.jpg">'}))
        assert result.count('loading="lazy"') == 2


# ── GZip middleware ──


class TestGZipMiddleware:
    def test_gzip_in_middleware_list(self, tmp_path):
        from mangoflow.conf.config import Config
        from mangoflow.conf.settings_generator import generate_settings

        config = Config(secret_key="test")
        settings = generate_settings(config, tmp_path)

        assert "django.middleware.gzip.GZipMiddleware" in settings["MIDDLEWARE"]


# ── Build analyze ──


class TestBuildAnalyze:
    def test_analyze_function_exists(self):
        from mangoflow.cli.build import _analyze_bundle

        # Should not crash
        _analyze_bundle()


# ── View integration: serves cached SSG ──


class TestSSGViewIntegration:
    def setup_method(self):
        from mangoflow.core.static_gen.cache import clear_all
        clear_all()

    def test_view_serves_cached_html(self, tmp_path):
        from django.test import RequestFactory
        from django.conf import settings as django_settings
        from django.test import override_settings

        from mangoflow.core.router.scanner import scan_pages
        from mangoflow.core.router.naming import assign_names
        from mangoflow.core.views import make_view

        pages = tmp_path / "pages"
        pages.mkdir()
        (pages / "static_page.html").write_text(
            "{# @static #}\n<h1>Static {{ url.x|default:'' }}</h1>",
            encoding="utf-8",
        )

        new_templates = django_settings.TEMPLATES.copy()
        new_templates[0] = {**new_templates[0], "DIRS": [str(pages)]}

        with override_settings(TEMPLATES=new_templates):
            routes = scan_pages(pages)
            assign_names(routes)
            route = routes[0]
            view = make_view(route, pages)

            rf = RequestFactory()
            request = rf.get("/static_page/")
            request.is_spa_request = False
            from django.contrib.auth.models import AnonymousUser
            from django.contrib.sessions.backends.db import SessionStore
            request.user = AnonymousUser()
            request.session = SessionStore()

            # First request: renders + caches
            response1 = view(request)
            assert response1.status_code == 200
            assert b"Static" in response1.content

            # Second request: served from cache
            response2 = view(request)
            assert response2.status_code == 200
            assert response1.content == response2.content


# ── Public API ──


class TestSprintExports:
    def test_static_paths_exported(self):
        from mangoflow import static_paths

        assert callable(static_paths)

    def test_invalidate_page_exported(self):
        from mangoflow import invalidate_page

        assert callable(invalidate_page)
