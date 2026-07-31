"""Tests for {% chart %}, {% datatable %}, {% export_button %} (REMAINING_ITEMS #11/#12)."""

import json
import re

from django.template import engines
from django.template.exceptions import TemplateSyntaxError

import pytest


def render(source: str, **context) -> str:
    return engines["django"].from_string(source).render(context)


def extract_attr_json(html: str, attr: str) -> dict:
    """Extract and parse the JSON payload of a data attribute."""
    match = re.search(attr + r"='([^']*)'", html)
    assert match, f"{attr} not found in: {html[:300]}"
    from html import unescape

    return json.loads(unescape(match.group(1)))


# ── {% chart %} ──


class TestChartTag:
    def test_dict_data(self):
        html = render('{% chart sales type="bar" label="Ventes" %}',
                      sales={"Jan": 10, "Feb": 20})
        cfg = extract_attr_json(html, "data-mango-chart")
        assert cfg["type"] == "bar"
        assert cfg["data"]["labels"] == ["Jan", "Feb"]
        assert cfg["data"]["datasets"] == [{"label": "Ventes", "data": [10, 20]}]
        assert "<canvas" in html

    def test_list_data_with_labels(self):
        html = render('{% chart values labels=months type="line" %}',
                      values=[1, 2, 3], months=["a", "b", "c"])
        cfg = extract_attr_json(html, "data-mango-chart")
        assert cfg["type"] == "line"
        assert cfg["data"]["labels"] == ["a", "b", "c"]
        assert cfg["data"]["datasets"][0]["data"] == [1, 2, 3]

    def test_explicit_datasets(self):
        series = [{"label": "A", "data": [1]}, {"label": "B", "data": [2]}]
        html = render("{% chart datasets=series labels=labels %}",
                      series=series, labels=["x"])
        cfg = extract_attr_json(html, "data-mango-chart")
        assert len(cfg["data"]["datasets"]) == 2
        assert cfg["data"]["datasets"][1]["label"] == "B"

    def test_options_json_string(self):
        html = render(
            "{% chart data options='{\"plugins\":{\"legend\":{\"display\":false}}}' %}",
            data=[1],
        )
        cfg = extract_attr_json(html, "data-mango-chart")
        assert cfg["options"]["plugins"]["legend"]["display"] is False

    def test_invalid_options_raises(self):
        with pytest.raises(TemplateSyntaxError):
            render("{% chart data options='not-json' %}", data=[1])

    def test_id_height_width(self):
        html = render('{% chart data id="sales" height=300 width=600 %}', data=[1])
        assert 'id="sales"' in html
        assert 'height="300"' in html
        assert 'width="600"' in html

    def test_bootstrap_injected_once(self):
        html = render("{% chart a %}{% chart b %}", a=[1], b=[2])
        assert html.count("<script data-mango-dataviz") == 1
        assert "data-chartjs-url=" in html

    def test_chartjs_lazy_loading_pattern(self):
        """#12 — Chart.js is imported dynamically, only when a chart exists."""
        html = render("{% chart data %}", data=[1])
        assert "import(" in html          # dynamic import
        assert "if (!els.length) return" in html  # skipped when no chart


# ── {% datatable %} ──


class TestDatatableTag:
    def test_renders_rows_from_dicts(self):
        rows = [{"title": "Un", "views": 5}, {"title": "Deux", "views": 9}]
        html = render("{% datatable rows %}", rows=rows)
        assert "<th>Title</th>" in html
        assert "<th>Views</th>" in html
        assert "<td>Un</td>" in html
        assert "<td>9</td>" in html

    def test_fields_with_labels_and_dotted_paths(self):
        class Author:
            name = "Ada"

        class Article:
            title = "Hello"
            author = Author()

        html = render('{% datatable rows fields="title:Titre,author.name:Auteur" %}',
                      rows=[Article()])
        assert "<th>Titre</th>" in html
        assert "<th>Auteur</th>" in html
        assert "<td>Hello</td>" in html
        assert "<td>Ada</td>" in html

    def test_config_json(self):
        rows = [{"a": 1}]
        html = render('{% datatable rows per_page=25 search=False id="t1" %}', rows=rows)
        cfg = extract_attr_json(html, "data-mango-table")
        assert cfg["perPage"] == 25
        assert cfg["search"] is False
        assert cfg["total"] == 1
        assert 'id="t1"' in html

    def test_empty_state(self):
        html = render('{% datatable rows empty="Rien ici" %}', rows=[])
        assert "data-mango-empty" in html
        assert "Rien ici" in html

    def test_values_escaped(self):
        rows = [{"title": "<script>alert(1)</script>"}]
        html = render("{% datatable rows %}", rows=rows)
        assert "<script>alert" not in html
        assert "&lt;script&gt;" in html

    def test_bootstrap_injected(self):
        html = render("{% datatable rows %}", rows=[{"a": 1}])
        assert "data-mango-dataviz" in html


# ── {% export_button %} ──


class TestExportButton:
    def test_renders_button(self):
        html = render(
            '{% export_button "articles" filename="articles.csv" label="Exporter" %}'
        )
        cfg = extract_attr_json(html, "data-mango-export")
        assert cfg["target"] == "articles"
        assert cfg["filename"] == "articles.csv"
        assert cfg["format"] == "csv"
        assert ">Exporter</button>" in html
        assert 'type="button"' in html

    def test_defaults(self):
        html = render('{% export_button "t" %}')
        cfg = extract_attr_json(html, "data-mango-export")
        assert cfg["filename"] == "export.csv"
        assert "Export CSV" in html

    def test_full_dashboard_page(self):
        """Acceptance: chart + paginated table + export button on one page."""
        rows = [{"month": "Jan", "total": 10}, {"month": "Feb", "total": 20}]
        html = render(
            '{% chart sales type="bar" %}'
            '{% datatable rows id="sales-table" per_page=1 %}'
            '{% export_button "sales-table" %}',
            sales={"Jan": 10, "Feb": 20},
            rows=rows,
        )
        assert "data-mango-chart" in html
        assert "data-mango-table" in html
        assert "data-mango-export" in html
        # Client bootstrap present exactly once for the three tags
        assert html.count("<script data-mango-dataviz") == 1
