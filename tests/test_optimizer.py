"""Tests for the relation optimizer and N+1 detection."""

import pytest

from mangoflow.core.compiler.optimizer import (
    analyze_template_relations,
    apply_optimizations,
    RelationSuggestion,
)
from mangoflow.core.compiler.query_node import QueryNode
from mangoflow.core.compiler.n_plus_one import NPlusOneDetector, _normalize_sql


# ── L1: Direct access detection ──


class TestL1DirectAccess:
    def test_detects_fk_access(self):
        """{{ post.author.name }} should suggest select_related('author')."""
        source = "<h1>{{ post.title }}</h1><p>By {{ post.author.name }}</p>"
        queries = {"post": QueryNode(variable="post", model_ref="blog.Post", is_get=True)}

        suggestions = analyze_template_relations(source, queries)

        assert len(suggestions) == 1
        assert suggestions[0].query_variable == "post"
        assert suggestions[0].relation == "author"
        assert suggestions[0].level == "L1"

    def test_detects_deep_fk_access(self):
        """{{ post.author.profile.avatar }} should suggest select_related('author__profile')."""
        source = "<img src='{{ post.author.profile.avatar }}'>"
        queries = {"post": QueryNode(variable="post", model_ref="blog.Post", is_get=True)}

        suggestions = analyze_template_relations(source, queries)

        assert any(s.relation == "author__profile" for s in suggestions)

    def test_no_suggestion_for_simple_field(self):
        """{{ post.title }} should NOT generate a suggestion (no relation)."""
        source = "<h1>{{ post.title }}</h1>"
        queries = {"post": QueryNode(variable="post", model_ref="blog.Post", is_get=True)}

        suggestions = analyze_template_relations(source, queries)
        assert len(suggestions) == 0

    def test_ignores_unknown_variables(self):
        """{{ other.field.name }} should be ignored if 'other' is not a query var."""
        source = "<p>{{ other.field.name }}</p>"
        queries = {"post": QueryNode(variable="post", model_ref="blog.Post")}

        suggestions = analyze_template_relations(source, queries)
        assert len(suggestions) == 0


# ── L2: Loop access detection ──


class TestL2LoopAccess:
    def test_detects_fk_in_for_loop(self):
        """{{ p.author.name }} inside {% for p in posts %} should detect relation."""
        source = (
            '{% for p in posts %}'
            '<p>{{ p.author.name }}</p>'
            '{% endfor %}'
        )
        queries = {"posts": QueryNode(variable="posts", model_ref="blog.Post")}

        suggestions = analyze_template_relations(source, queries)

        assert len(suggestions) >= 1
        assert suggestions[0].query_variable == "posts"
        assert suggestions[0].relation == "author"
        assert suggestions[0].level == "L2"

    def test_detects_multiple_relations_in_loop(self):
        """Multiple relation accesses in a loop."""
        source = (
            '{% for p in posts %}'
            '<p>{{ p.author.name }} in {{ p.category.title }}</p>'
            '{% endfor %}'
        )
        queries = {"posts": QueryNode(variable="posts", model_ref="blog.Post")}

        suggestions = analyze_template_relations(source, queries)
        relations = {s.relation for s in suggestions}

        assert "author" in relations
        assert "category" in relations

    def test_loop_var_not_from_query_ignored(self):
        """Loop over a non-query variable should be ignored."""
        source = (
            '{% for item in manual_list %}'
            '<p>{{ item.field.sub }}</p>'
            '{% endfor %}'
        )
        queries = {"posts": QueryNode(variable="posts", model_ref="blog.Post")}

        suggestions = analyze_template_relations(source, queries)
        assert len(suggestions) == 0


# ── Apply optimizations ──


class TestApplyOptimizations:
    def test_applies_select_related(self):
        node = QueryNode(variable="posts", model_ref="blog.Post")
        suggestions = [
            RelationSuggestion(
                query_variable="posts",
                relation="author",
                relation_type="select_related",
                source="post.author.name",
                level="L2",
            ),
        ]

        apply_optimizations(node, suggestions)
        assert "author" in node.select_related

    def test_respects_auto_relations_false(self):
        node = QueryNode(variable="posts", model_ref="blog.Post", auto_relations=False)
        suggestions = [
            RelationSuggestion(
                query_variable="posts",
                relation="author",
                relation_type="select_related",
                source="test",
                level="L2",
            ),
        ]

        apply_optimizations(node, suggestions)
        assert node.select_related == []

    def test_no_duplicates(self):
        node = QueryNode(
            variable="posts",
            model_ref="blog.Post",
            select_related=["author"],
        )
        suggestions = [
            RelationSuggestion(
                query_variable="posts",
                relation="author",
                relation_type="select_related",
                source="test",
                level="L2",
            ),
        ]

        apply_optimizations(node, suggestions)
        assert node.select_related.count("author") == 1

    def test_ignores_other_query_variable(self):
        node = QueryNode(variable="posts", model_ref="blog.Post")
        suggestions = [
            RelationSuggestion(
                query_variable="comments",  # Different variable
                relation="author",
                relation_type="select_related",
                source="test",
                level="L2",
            ),
        ]

        apply_optimizations(node, suggestions)
        assert node.select_related == []


# ── Deduplication ──


class TestDeduplication:
    def test_deduplicates_same_relation(self):
        """Same relation accessed multiple times should produce one suggestion."""
        source = (
            '{% for p in posts %}'
            '<p>{{ p.author.name }}</p>'
            '<p>{{ p.author.email }}</p>'
            '{% endfor %}'
        )
        queries = {"posts": QueryNode(variable="posts", model_ref="blog.Post")}

        suggestions = analyze_template_relations(source, queries)
        author_suggestions = [s for s in suggestions if s.relation == "author"]
        assert len(author_suggestions) == 1


# ── SQL Normalization ──


class TestSQLNormalization:
    def test_normalizes_integers(self):
        assert _normalize_sql("SELECT * FROM post WHERE id = 42") == \
               "SELECT * FROM post WHERE id = ?"

    def test_normalizes_strings(self):
        assert _normalize_sql("SELECT * FROM post WHERE slug = 'hello'") == \
               "SELECT * FROM post WHERE slug = '?'"

    def test_same_pattern_different_values(self):
        sql1 = _normalize_sql("SELECT * FROM post WHERE id = 1")
        sql2 = _normalize_sql("SELECT * FROM post WHERE id = 2")
        assert sql1 == sql2


# ── N+1 Detector ──


@pytest.mark.django_db
class TestNPlusOneDetector:
    def test_detects_repeated_queries(self):
        """Detector should flag queries repeated >= threshold times."""
        from tests.testapp.models import Article

        # Create articles
        for i in range(5):
            Article.objects.create(title=f"Art {i}", slug=f"art-{i}", published=True)

        with NPlusOneDetector(threshold=3) as detector:
            # Simulate N+1: fetch each article individually
            for slug in [f"art-{i}" for i in range(5)]:
                Article.objects.get(slug=slug)

        # Should detect the repeated SELECT pattern
        assert len(detector.warnings) >= 1
        assert detector.warnings[0].count >= 3

    def test_no_warning_for_few_queries(self):
        """Should not warn for queries below threshold."""
        from tests.testapp.models import Article

        Article.objects.create(title="Solo", slug="solo", published=True)

        with NPlusOneDetector(threshold=5) as detector:
            Article.objects.get(slug="solo")
            Article.objects.filter(published=True).count()

        assert len(detector.warnings) == 0
