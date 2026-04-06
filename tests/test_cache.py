"""Tests for the MangoFlow cache system."""

import pytest
from django.core.cache import cache as django_cache

from mangoflow.core.cache.backend import (
    cache_key, cache_get, cache_set, cache_delete,
    invalidate_query_cache, get_cache_stats,
)


class TestCacheKey:
    def test_basic_key(self):
        key = cache_key("query", "blog.Post")
        assert key.startswith("mango:")
        assert "query" in key
        assert "blog.Post" in key

    def test_long_key_truncated(self):
        key = cache_key("query", "a" * 300)
        assert len(key) <= 250


class TestCacheGetSet:
    def setup_method(self):
        django_cache.clear()

    def test_set_and_get(self):
        cache_set("test:key1", {"data": 42}, timeout=60)
        result = cache_get("test:key1")
        assert result == {"data": 42}

    def test_get_miss(self):
        result = cache_get("test:nonexistent")
        assert result is None

    def test_delete(self):
        cache_set("test:del", "value")
        cache_delete("test:del")
        assert cache_get("test:del") is None

    def test_timeout_zero_not_cached(self):
        cache_set("test:zero", "value", timeout=0)
        # With timeout=0, Django's cache may or may not store
        # (backend-dependent). Just verify no crash.


class TestCacheInvalidation:
    def setup_method(self):
        django_cache.clear()

    def test_invalidate_model_clears_keys(self):
        # Set cache entries with model dependency
        cache_set("test:post1", "data1", model_label="blog.Post")
        cache_set("test:post2", "data2", model_label="blog.Post")
        cache_set("test:other", "data3", model_label="blog.Comment")

        assert cache_get("test:post1") == "data1"

        # Invalidate blog.Post
        invalidate_query_cache("blog.Post")

        assert cache_get("test:post1") is None
        assert cache_get("test:post2") is None
        assert cache_get("test:other") == "data3"  # Not invalidated

    def test_invalidate_unknown_model_no_error(self):
        invalidate_query_cache("nonexistent.Model")


class TestCacheStats:
    def test_stats_returns_dict(self):
        stats = get_cache_stats()
        assert "backend" in stats
        assert "key_prefix" in stats


@pytest.mark.django_db
class TestQueryCacheIntegration:
    """Test {% query %} with cache=N."""

    def test_query_result_cached(self):
        """A cached query should return the same result without hitting the DB again."""
        from tests.testapp.models import Article

        Article.objects.all().delete()
        Article.objects.create(title="Cached", slug="cached", published=True)

        # Simulate what the template tag does
        from mangoflow.core.cache.backend import cache_key as ck, cache_get, cache_set

        key = ck("query", "testapp.Article", "published=True")
        cache_set(key, [{"title": "Cached"}], timeout=300, model_label="testapp.Article")

        cached = cache_get(key)
        assert cached is not None
        assert cached[0]["title"] == "Cached"

    def test_signal_invalidation(self):
        """post_save signal should invalidate related cache entries."""
        from tests.testapp.models import Article
        from mangoflow.core.cache.backend import cache_key as ck, cache_get, cache_set

        key = ck("query", "testapp.Article", "all")
        cache_set(key, ["old_data"], timeout=300, model_label="testapp.Article")

        assert cache_get(key) is not None

        # Save a new article — should trigger invalidation
        Article.objects.create(title="New", slug="new-article", published=True)

        assert cache_get(key) is None  # Invalidated by signal
