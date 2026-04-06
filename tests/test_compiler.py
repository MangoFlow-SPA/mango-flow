"""Tests for the MangoFlow template compiler (expression parser, query tags, security)."""

import pytest

from mangoflow.core.compiler.expression import (
    parse_filter,
    parse_annotate,
    parse_order,
    FilterCondition,
    ValueType,
)
from mangoflow.core.compiler.parser import parse_query_args, parse_fetch_args
from mangoflow.core.compiler.security import check_query_security
from mangoflow.core.compiler.query_node import QueryNode


# ── Expression Parser: filter= ──


class TestParseFilter:
    def test_simple_boolean(self):
        conditions = parse_filter("published=True")
        assert len(conditions) == 1
        assert conditions[0].field == "published"
        assert conditions[0].lookup == "exact"
        assert conditions[0].value.python_literal is True

    def test_multiple_conditions(self):
        conditions = parse_filter("published=True,author=request.user")
        assert len(conditions) == 2
        assert conditions[0].field == "published"
        assert conditions[1].field == "author"
        assert conditions[1].value.type == ValueType.REQUEST_REF

    def test_lookup_icontains(self):
        conditions = parse_filter("title__icontains=search")
        assert len(conditions) == 1
        assert conditions[0].field == "title"
        assert conditions[0].lookup == "icontains"
        assert conditions[0].orm_key == "title__icontains"

    def test_url_reference(self):
        conditions = parse_filter("slug=url.slug")
        assert conditions[0].value.type == ValueType.URL_REF
        assert conditions[0].value.resolved_path == "slug"

    def test_request_reference(self):
        conditions = parse_filter("author=request.user")
        assert conditions[0].value.type == ValueType.REQUEST_REF
        assert conditions[0].value.resolved_path == "user"

    def test_context_reference(self):
        conditions = parse_filter("post=post")
        assert conditions[0].value.type == ValueType.CONTEXT_REF
        assert conditions[0].value.resolved_path == "post"

    def test_integer_literal(self):
        conditions = parse_filter("created_at__year=2026")
        assert conditions[0].value.python_literal == 2026

    def test_none_literal(self):
        conditions = parse_filter("deleted_at__isnull=True")
        assert conditions[0].value.python_literal is True

    def test_string_literal(self):
        conditions = parse_filter("status='active'")
        assert conditions[0].value.python_literal == "active"

    def test_relation_field(self):
        conditions = parse_filter("author__is_staff=True")
        assert conditions[0].field == "author__is_staff"
        assert conditions[0].lookup == "exact"

    def test_empty_string(self):
        assert parse_filter("") == []
        assert parse_filter("  ") == []

    def test_missing_equals_raises(self):
        with pytest.raises(ValueError, match="missing '='"):
            parse_filter("published")


# ── Expression Parser: annotate= ──


class TestParseAnnotate:
    def test_single_annotation(self):
        annotations = parse_annotate("like_count=Count(likes)")
        assert len(annotations) == 1
        assert annotations[0].name == "like_count"
        assert annotations[0].func == "Count"
        assert annotations[0].field == "likes"

    def test_multiple_annotations(self):
        annotations = parse_annotate("like_count=Count(likes),avg_score=Avg(score)")
        assert len(annotations) == 2
        assert annotations[1].func == "Avg"

    def test_empty(self):
        assert parse_annotate("") == []


# ── Expression Parser: order= ──


class TestParseOrder:
    def test_single_ascending(self):
        specs = parse_order("title")
        assert len(specs) == 1
        assert specs[0].field == "title"
        assert specs[0].descending is False
        assert specs[0].orm_value == "title"

    def test_descending(self):
        specs = parse_order("-created_at")
        assert specs[0].descending is True
        assert specs[0].orm_value == "-created_at"

    def test_multiple(self):
        specs = parse_order("-created_at,title")
        assert len(specs) == 2
        assert specs[0].descending is True
        assert specs[1].descending is False

    def test_empty(self):
        assert parse_order("") == []


# ── Query Parser ──


class TestParseQueryArgs:
    def test_basic_query(self):
        node = parse_query_args("posts", {"from": "blog.Post"})
        assert node.variable == "posts"
        assert node.model_ref == "blog.Post"
        assert not node.is_get

    def test_query_with_filter(self):
        node = parse_query_args("posts", {
            "from": "blog.Post",
            "filter": "published=True",
            "order": "-created_at",
            "limit": "10",
        })
        assert len(node.filters) == 1
        assert len(node.ordering) == 1
        assert node.limit == 10

    def test_query_with_get(self):
        node = parse_query_args("post", {
            "from": "blog.Post",
            "get": "slug=url.slug",
        })
        assert node.is_get is True
        assert len(node.get_filters) == 1

    def test_query_with_relations(self):
        node = parse_query_args("posts", {
            "from": "blog.Post",
            "select_related": "author,category",
            "prefetch_related": "tags",
        })
        assert node.select_related == ["author", "category"]
        assert node.prefetch_related == ["tags"]

    def test_query_with_cache(self):
        node = parse_query_args("posts", {
            "from": "blog.Post",
            "cache": "300",
        })
        assert node.cache_ttl == 300

    def test_missing_from_raises(self):
        with pytest.raises(ValueError, match="missing the 'from' argument"):
            parse_query_args("posts", {})

    def test_invalid_limit_raises(self):
        with pytest.raises(ValueError, match="must be an integer"):
            parse_query_args("posts", {"from": "blog.Post", "limit": "abc"})


# ── Fetch Parser ──


class TestParseFetchArgs:
    def test_basic_fetch(self):
        node = parse_fetch_args("stats", {"from": "dashboard.get_stats"})
        assert node.variable == "stats"
        assert node.action_ref == "dashboard.get_stats"

    def test_missing_from_raises(self):
        with pytest.raises(ValueError, match="missing the 'from' argument"):
            parse_fetch_args("stats", {})


# ── Security ──


class TestSecurity:
    def test_blocks_password_field(self):
        node = QueryNode(
            variable="users",
            model_ref="auth.User",
            filters=[
                FilterCondition(
                    field="password",
                    lookup="exact",
                    value=type("V", (), {"type": ValueType.LITERAL, "raw": "test"})(),
                )
            ],
        )
        with pytest.raises(ValueError, match="not accessible"):
            check_query_security(node)

    def test_blocks_secret_field(self):
        node = QueryNode(
            variable="tokens",
            model_ref="auth.Token",
            filters=[
                FilterCondition(
                    field="api_secret",
                    lookup="exact",
                    value=type("V", (), {"type": ValueType.LITERAL, "raw": "test"})(),
                )
            ],
        )
        with pytest.raises(ValueError, match="not accessible"):
            check_query_security(node)

    def test_blocks_dangerous_lookup_on_sensitive(self):
        """Lookups like startswith should be blocked on fields with 'hash' in the name.

        Note: 'hash_value' triggers the hidden field check first since 'hash' is
        in _ALWAYS_HIDDEN_PATTERNS via 'secret'/'token'. We use a field name that
        only matches _SENSITIVE_FIELD_PATTERNS but not _ALWAYS_HIDDEN_PATTERNS.
        """
        # 'hash_code' contains 'hash' which is in sensitive patterns but NOT in hidden patterns
        # Actually 'hash' is not in _ALWAYS_HIDDEN_PATTERNS. Let's test directly.
        from mangoflow.core.compiler.security import _is_hidden_field, _is_sensitive_field

        # 'secure_hash' -> 'secret' matches hidden, so we need something else
        # 'pw_hash' -> doesn't match hidden patterns (no 'password', 'secret', 'token', 'api_key')
        # but 'hash' IS in _SENSITIVE_FIELD_PATTERNS
        assert not _is_hidden_field("pw_hash")
        assert _is_sensitive_field("pw_hash")

        node = QueryNode(
            variable="data",
            model_ref="app.Data",
            filters=[
                FilterCondition(
                    field="pw_hash",
                    lookup="startswith",
                    value=type("V", (), {"type": ValueType.LITERAL, "raw": "abc"})(),
                )
            ],
        )
        with pytest.raises(ValueError, match="blocked on sensitive field"):
            check_query_security(node)

    def test_allows_normal_field(self):
        node = QueryNode(
            variable="posts",
            model_ref="blog.Post",
            filters=[
                FilterCondition(
                    field="title",
                    lookup="icontains",
                    value=type("V", (), {"type": ValueType.LITERAL, "raw": "hello"})(),
                )
            ],
        )
        # Should not raise
        check_query_security(node)
