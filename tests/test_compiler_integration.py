"""Integration tests for the template compiler with actual ORM queries."""

from pathlib import Path

from django.conf import settings
from django.test import RequestFactory, override_settings

import pytest

from mangoflow.core.router.scanner import scan_pages
from mangoflow.core.router.naming import assign_names
from mangoflow.core.views import make_view


def _make_request(rf, path):
    request = rf.get(path)
    request.is_spa_request = False
    from django.contrib.sessions.backends.db import SessionStore
    from django.contrib.auth.models import AnonymousUser

    request.session = SessionStore()
    request.user = AnonymousUser()
    return request


@pytest.fixture
def pages_dir(tmp_path):
    """Create pages that use {% query %} and @page_context."""
    pages = tmp_path / "pages"
    pages.mkdir()

    (pages / "articles.html").write_text(
        '{% query "articles" from="testapp.Article" filter="published=True" order="-created_at" limit=5 %}'
        "{% for a in articles %}<p>{{ a.title }}</p>{% endfor %}",
        encoding="utf-8",
    )

    (pages / "blog").mkdir()
    (pages / "blog" / "[slug].html").write_text(
        '{% query "article" from="testapp.Article" get="slug=url.slug" %}'
        "<h1>{{ article.title }}</h1>",
        encoding="utf-8",
    )

    (pages / "custom.html").write_text(
        "<h1>{{ greeting }}</h1><p>Count: {{ count }}</p>",
        encoding="utf-8",
    )
    (pages / "custom.py").write_text(
        "from mangoflow import page_context\n\n"
        "@page_context\n"
        "def context(request):\n"
        "    return {'greeting': 'Hello from page_context', 'count': 42}\n",
        encoding="utf-8",
    )

    new_templates = settings.TEMPLATES.copy()
    new_templates[0] = {**new_templates[0], "DIRS": [str(pages)]}

    return pages, new_templates


@pytest.fixture
def rf():
    return RequestFactory()


@pytest.fixture
def sample_articles(db):
    """Create sample articles in the test database."""
    from tests.testapp.models import Article

    Article.objects.all().delete()
    articles = []
    for i in range(3):
        a = Article.objects.create(
            title=f"Article {i}",
            slug=f"article-{i}",
            content=f"Content {i}",
            published=(i < 2),
        )
        articles.append(a)
    return articles


@pytest.mark.django_db
class TestQueryTag:
    def test_query_filters_and_renders(self, pages_dir, rf, sample_articles):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            routes = scan_pages(pages)
            assign_names(routes)
            route = next(r for r in routes if "articles" in r.relative_path.replace("\\", "/"))
            view = make_view(route, pages)

            response = view(_make_request(rf, "/articles/"))
            content = response.content.decode()

            assert "Article 0" in content
            assert "Article 1" in content
            assert "Article 2" not in content  # Not published

    def test_query_get_with_url_param(self, pages_dir, rf, sample_articles):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            routes = scan_pages(pages)
            assign_names(routes)
            route = next(r for r in routes if "[slug]" in r.relative_path.replace("\\", "/"))
            view = make_view(route, pages)

            response = view(_make_request(rf, "/blog/article-0/"), slug="article-0")
            content = response.content.decode()

            assert "Article 0" in content


class TestPageContext:
    def test_page_context_provides_data(self, pages_dir, rf):
        pages, templates = pages_dir
        with override_settings(TEMPLATES=templates):
            routes = scan_pages(pages)
            assign_names(routes)
            route = next(r for r in routes if "custom" in r.relative_path.replace("\\", "/"))
            view = make_view(route, pages)

            response = view(_make_request(rf, "/custom/"))
            content = response.content.decode()

            assert "Hello from page_context" in content
            assert "Count: 42" in content
