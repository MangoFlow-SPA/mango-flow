"""Tests for the Long Tail Completion sprint."""

import pytest
from django.test import RequestFactory


# ── Fonts ──


class TestFonts:
    def test_inter_metrics(self):
        from mangoflow.core.fonts import get_fallback_metrics

        m = get_fallback_metrics("Inter")
        assert m is not None
        assert m.fallback == "Arial"
        assert m.size_adjust > 100

    def test_unknown_font(self):
        from mangoflow.core.fonts import get_fallback_metrics
        assert get_fallback_metrics("NonexistentFont") is None

    def test_generate_font_css(self):
        from mangoflow.core.fonts import generate_font_css

        css = generate_font_css(["Inter"], display="swap")
        assert "@font-face" in css
        assert "Inter" in css
        assert "font-display: swap" in css
        assert "size-adjust" in css  # Has fallback metrics

    def test_generate_font_css_no_metrics(self):
        from mangoflow.core.fonts import generate_font_css

        css = generate_font_css(["Helvetica"], display="swap")
        assert "Helvetica" in css

    def test_preload_links(self):
        from mangoflow.core.fonts.css import get_preload_links

        html = get_preload_links(["Inter"], weights=[400, 700])
        assert "rel=\"preload\"" in html
        assert "inter-400" in html
        assert "inter-700" in html


# ── Syndication ──


class TestFeed:
    @pytest.mark.django_db
    def test_feed_decorator(self):
        from mangoflow.core.syndication import feed
        from tests.testapp.models import Article

        @feed(title="Test Feed", link="/blog", description="A test")
        def my_feed():
            return Article.objects.all()

        assert hasattr(my_feed, "_is_feed")
        assert my_feed.title == "Test Feed"

    @pytest.mark.django_db
    def test_atom_feed(self):
        from mangoflow.core.syndication import feed
        from tests.testapp.models import Article

        @feed(title="Test", link="/", format="atom")
        def my_atom():
            return Article.objects.all()

        assert hasattr(my_atom, "_is_feed")


# ── api.paginate ──


@pytest.mark.django_db
class TestApiPaginate:
    def test_paginate_basic(self):
        from mangoflow.core.api import paginate
        from tests.testapp.models import Article

        Article.objects.all().delete()
        for i in range(15):
            Article.objects.create(title=f"P{i}", slug=f"p{i}", published=True)

        result = paginate(Article.objects.all(), page=1, per_page=5)

        assert "data" in result
        assert "meta" in result
        assert len(result["data"]) == 5
        assert result["meta"]["total"] == 15
        assert result["meta"]["pages"] == 3
        assert result["meta"]["has_next"] is True

    def test_paginate_empty(self):
        from mangoflow.core.api import paginate
        from tests.testapp.models import Article

        Article.objects.all().delete()
        result = paginate(Article.objects.all(), page=1, per_page=10)

        assert result["data"] == []
        assert result["meta"]["total"] == 0


# ── api.respond ──


class TestApiRespond:
    def test_json_default(self):
        from mangoflow.core.api import respond

        rf = RequestFactory()
        request = rf.get("/")
        response = respond({"hello": "world"}, request)

        assert "json" in response["Content-Type"]

    def test_csv_format(self):
        from mangoflow.core.api import respond

        rf = RequestFactory()
        request = rf.get("/", HTTP_ACCEPT="text/csv")
        response = respond([{"a": 1, "b": 2}], request, formats=["json", "csv"])

        assert "csv" in response["Content-Type"]


# ── ProcessedImageField ──


class TestProcessedImageField:
    def test_field_init(self):
        from mangoflow.fields import ProcessedImageField, ResizeToFit

        field = ProcessedImageField(
            upload_to="test/",
            processors=[ResizeToFit(width=800)],
        )
        assert len(field.processors) == 1

    def test_processors_classes(self):
        from mangoflow.fields import (
            ResizeToFit, ResizeToFit, OptimizeWebP, GenerateThumbnail, StripMetadata
        )

        assert ResizeToFit(width=800).width == 800
        assert OptimizeWebP(quality=90).quality == 90
        assert GenerateThumbnail(width=300).width == 300


# ── Humanize ──


class TestHumanize:
    def test_intcomma(self):
        from mangoflow.humanize import intcomma
        assert intcomma(1000000) == "1,000,000"
        assert intcomma(42) == "42"

    def test_naturaltime_just_now(self):
        from mangoflow.humanize import naturaltime
        from datetime import datetime, timezone
        assert "just now" in naturaltime(datetime.now(timezone.utc))

    def test_naturaltime_past(self):
        from mangoflow.humanize import naturaltime
        from datetime import datetime, timezone, timedelta
        past = datetime.now(timezone.utc) - timedelta(hours=5)
        assert "5 hour" in naturaltime(past)

    def test_naturalday_today(self):
        from mangoflow.humanize import naturalday
        from datetime import date
        assert naturalday(date.today()) == "today"

    def test_naturalday_yesterday(self):
        from mangoflow.humanize import naturalday
        from datetime import date, timedelta
        assert naturalday(date.today() - timedelta(days=1)) == "yesterday"

    def test_ordinal(self):
        from mangoflow.humanize import ordinal
        assert ordinal(1) == "1st"
        assert ordinal(2) == "2nd"
        assert ordinal(3) == "3rd"
        assert ordinal(4) == "4th"
        assert ordinal(11) == "11th"
        assert ordinal(21) == "21st"


# ── Geo ──


class TestGeo:
    def test_haversine_paris_london(self):
        from mangoflow.geo import haversine_distance

        # Paris (48.8566, 2.3522) to London (51.5074, -0.1278)
        d = haversine_distance(48.8566, 2.3522, 51.5074, -0.1278)
        # ~344 km
        assert 340 < d < 350

    def test_haversine_miles(self):
        from mangoflow.geo import haversine_distance

        d = haversine_distance(0, 0, 0, 1, unit="mi")
        # 1 degree of longitude at equator ~ 69 miles
        assert 65 < d < 75

    def test_bbox_contains(self):
        from mangoflow.geo import bbox_contains

        bbox = (40.0, -75.0, 41.0, -74.0)  # NYC area
        assert bbox_contains(bbox, 40.7128, -74.0060) is True
        assert bbox_contains(bbox, 0, 0) is False

    def test_geojson_point(self):
        from mangoflow.geo import to_geojson_point

        feature = to_geojson_point(48.8566, 2.3522, {"name": "Paris"})
        assert feature["type"] == "Feature"
        assert feature["geometry"]["type"] == "Point"
        assert feature["geometry"]["coordinates"] == [2.3522, 48.8566]
        assert feature["properties"]["name"] == "Paris"


# ── Public API ──


class TestSprintExports:
    def test_feed_exported(self):
        from mangoflow import feed
        assert callable(feed)

    def test_api_namespace(self):
        from mangoflow import api
        assert hasattr(api, "paginate")
        assert hasattr(api, "respond")
