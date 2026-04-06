"""Tests for the MangoFlow file-based router."""

from pathlib import Path

import pytest

from mangoflow.core.router.params import parse_params, RouteParam
from mangoflow.core.router.scanner import scan_pages, RouteNode
from mangoflow.core.router.naming import assign_names, get_full_name
from mangoflow.core.router.conflicts import detect_conflicts, sort_by_priority


# ── Param parsing ──


class TestParseParams:
    def test_slug_param(self):
        p = parse_params("[slug]")
        assert p.name == "slug"
        assert p.type == "slug"
        assert p.django_converter == "<slug:slug>"

    def test_id_param(self):
        p = parse_params("[id]")
        assert p.name == "id"
        assert p.type == "int"
        assert p.django_converter == "<int:id>"

    def test_pk_param(self):
        p = parse_params("[pk]")
        assert p.type == "int"

    def test_uuid_param(self):
        p = parse_params("[uuid]")
        assert p.name == "uuid"
        assert p.type == "uuid"

    def test_catch_all(self):
        p = parse_params("[...path]")
        assert p.name == "path"
        assert p.type == "path"
        assert p.is_catch_all is True

    def test_explicit_type(self):
        p = parse_params("[username:str]")
        assert p.name == "username"
        assert p.type == "str"

    def test_explicit_int(self):
        p = parse_params("[year:int]")
        assert p.name == "year"
        assert p.type == "int"

    def test_static_segment_returns_none(self):
        assert parse_params("about") is None
        assert parse_params("blog") is None

    def test_invalid_type_raises(self):
        with pytest.raises(ValueError, match="Invalid route parameter type"):
            parse_params("[name:invalid]")

    def test_post_id_infers_int(self):
        p = parse_params("[post_id]")
        assert p.type == "int"


# ── Scanner ──


def _make_pages(tmp_path: Path, files: list[str]) -> Path:
    """Create a pages/ directory with the given file list."""
    pages = tmp_path / "pages"
    pages.mkdir()
    for f in files:
        path = pages / f
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"<!-- {f} -->", encoding="utf-8")
    return pages


class TestScanner:
    def test_basic_scan(self, tmp_path):
        pages = _make_pages(tmp_path, ["index.html", "about.html"])
        routes = scan_pages(pages)
        assert len(routes) == 2

        names = {r.relative_path.replace("\\", "/") for r in routes}
        assert "index.html" in names
        assert "about.html" in names

    def test_index_url_pattern(self, tmp_path):
        pages = _make_pages(tmp_path, ["index.html"])
        routes = scan_pages(pages)
        assert routes[0].url_pattern == ""
        assert routes[0].is_index is True

    def test_static_url_pattern(self, tmp_path):
        pages = _make_pages(tmp_path, ["about.html"])
        routes = scan_pages(pages)
        assert routes[0].url_pattern == "about/"

    def test_nested_url_pattern(self, tmp_path):
        pages = _make_pages(tmp_path, ["blog/index.html", "blog/[slug].html"])
        routes = scan_pages(pages)
        patterns = {r.url_pattern for r in routes}
        assert "blog/" in patterns
        assert "blog/<slug:slug>/" in patterns

    def test_dynamic_params(self, tmp_path):
        pages = _make_pages(tmp_path, ["blog/[slug].html"])
        routes = scan_pages(pages)
        route = routes[0]
        assert len(route.params) == 1
        assert route.params[0].name == "slug"
        assert route.params[0].type == "slug"

    def test_catch_all(self, tmp_path):
        pages = _make_pages(tmp_path, ["docs/[...path].html"])
        routes = scan_pages(pages)
        route = routes[0]
        assert route.is_catch_all is True
        assert route.params[0].type == "path"

    def test_api_route(self, tmp_path):
        pages = _make_pages(tmp_path, ["api/users.py"])
        routes = scan_pages(pages)
        assert len(routes) == 1
        assert routes[0].is_api is True
        assert routes[0].url_pattern == "api/users/"

    def test_special_files_excluded(self, tmp_path):
        pages = _make_pages(
            tmp_path,
            ["index.html", "__layout.html", "__error.html", "__guard.py", "__middleware.py"],
        )
        routes = scan_pages(pages)
        assert len(routes) == 1  # Only index.html

    def test_layout_chain(self, tmp_path):
        pages = _make_pages(
            tmp_path,
            ["__layout.html", "blog/__layout.html", "blog/index.html"],
        )
        routes = scan_pages(pages)
        route = routes[0]
        assert len(route.layouts) == 2  # Root + blog layouts

    def test_guard_chain(self, tmp_path):
        pages = _make_pages(
            tmp_path,
            ["dashboard/__guard.py", "dashboard/index.html"],
        )
        routes = scan_pages(pages)
        route = routes[0]
        assert len(route.guards) == 1

    def test_route_group(self, tmp_path):
        pages = _make_pages(tmp_path, ["(auth)/login.html", "(auth)/register.html"])
        routes = scan_pages(pages)

        login = next(r for r in routes if "login" in r.relative_path)
        assert login.url_pattern == "login/"  # No "auth/" prefix
        assert login.group == "auth"

    def test_empty_pages_dir(self, tmp_path):
        pages = tmp_path / "pages"
        pages.mkdir()
        routes = scan_pages(pages)
        assert routes == []

    def test_nonexistent_pages_dir(self, tmp_path):
        routes = scan_pages(tmp_path / "nonexistent")
        assert routes == []

    def test_deeply_nested(self, tmp_path):
        pages = _make_pages(tmp_path, ["admin/settings/security/index.html"])
        routes = scan_pages(pages)
        assert routes[0].url_pattern == "admin/settings/security/"


# ── Naming ──


class TestNaming:
    def test_index_name(self, tmp_path):
        pages = _make_pages(tmp_path, ["index.html"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert routes[0].route_name == "index"
        assert routes[0].namespace == ""

    def test_static_page_name(self, tmp_path):
        pages = _make_pages(tmp_path, ["about.html"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert routes[0].route_name == "about"

    def test_nested_namespace(self, tmp_path):
        pages = _make_pages(tmp_path, ["blog/index.html"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert routes[0].route_name == "index"
        assert routes[0].namespace == "blog"
        assert get_full_name(routes[0]) == "blog:index"

    def test_param_detail_name(self, tmp_path):
        pages = _make_pages(tmp_path, ["blog/[slug].html"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert routes[0].route_name == "detail"
        assert get_full_name(routes[0]) == "blog:detail"

    def test_catch_all_name(self, tmp_path):
        pages = _make_pages(tmp_path, ["docs/[...path].html"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert routes[0].route_name == "catch_all"

    def test_group_namespace(self, tmp_path):
        pages = _make_pages(tmp_path, ["(auth)/login.html"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert routes[0].namespace == "auth"
        assert get_full_name(routes[0]) == "auth:login"

    def test_disambiguate_params(self, tmp_path):
        """Two param routes in same dir should get disambiguated names."""
        pages = _make_pages(tmp_path, ["blog/[id].html", "blog/[slug].html"])
        routes = scan_pages(pages)
        assign_names(routes)
        names = {get_full_name(r) for r in routes}
        # Should be disambiguated (not both "blog:detail")
        assert len(names) == 2

    def test_api_name(self, tmp_path):
        pages = _make_pages(tmp_path, ["api/users.py"])
        routes = scan_pages(pages)
        assign_names(routes)
        assert get_full_name(routes[0]) == "api:users"


# ── Conflicts ──


class TestConflicts:
    def test_no_conflicts(self, tmp_path):
        pages = _make_pages(tmp_path, ["index.html", "about.html", "blog/index.html"])
        routes = scan_pages(pages)
        conflicts = detect_conflicts(routes)
        assert conflicts == []

    def test_duplicate_about(self, tmp_path):
        """about.html and about/index.html -> same URL = conflict."""
        pages = _make_pages(tmp_path, ["about.html", "about/index.html"])
        routes = scan_pages(pages)
        conflicts = detect_conflicts(routes)
        assert len(conflicts) == 1
        assert "conflict" in conflicts[0].message.lower() or "same URL" in conflicts[0].message

    def test_ambiguous_same_type_params(self, tmp_path):
        """[post_id].html and [user_id].html in same dir = both int = ambiguous."""
        pages = _make_pages(tmp_path, ["blog/[post_id].html", "blog/[user_id].html"])
        routes = scan_pages(pages)
        conflicts = detect_conflicts(routes)
        assert len(conflicts) >= 1


# ── Priority sorting ──


class TestPriority:
    def test_static_before_dynamic(self, tmp_path):
        pages = _make_pages(tmp_path, ["blog/featured.html", "blog/[slug].html"])
        routes = scan_pages(pages)
        sorted_routes = sort_by_priority(routes)
        # Static "featured" should come before dynamic [slug]
        assert "featured" in sorted_routes[0].relative_path.replace("\\", "/")

    def test_int_before_slug(self, tmp_path):
        pages = _make_pages(tmp_path, ["blog/[slug].html", "blog/[id].html"])
        routes = scan_pages(pages)
        sorted_routes = sort_by_priority(routes)
        # int should come before slug
        int_route = next(r for r in sorted_routes if any(p.type == "int" for p in r.params))
        slug_route = next(r for r in sorted_routes if any(p.type == "slug" for p in r.params))
        assert sorted_routes.index(int_route) < sorted_routes.index(slug_route)

    def test_catch_all_last(self, tmp_path):
        pages = _make_pages(
            tmp_path,
            ["docs/index.html", "docs/[slug].html", "docs/[...path].html"],
        )
        routes = scan_pages(pages)
        sorted_routes = sort_by_priority(routes)
        assert sorted_routes[-1].is_catch_all is True
