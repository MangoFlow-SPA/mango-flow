"""Data visualization template tags — {% chart %}, {% datatable %}, {% export_button %}.

Registered as builtins — no {% load %} required.

Progressive enhancement: {% datatable %} renders a full server-side <table>
that works without JavaScript; the client module adds pagination and search.
{% chart %} renders a <canvas data-mango-chart>; Chart.js is dynamically
imported ONLY when at least one chart is present on the page, so pages
without charts never download it (see REMAINING_ITEMS #12).
"""

from __future__ import annotations

import json
from pathlib import Path

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

_CLIENT_JS_PATH = Path(__file__).parent / "dataviz_client.js"
_BOOTSTRAP_FLAG = "__mango_dataviz_bootstrap__"

#: Default Chart.js ESM bundle, dynamically imported on demand.
#: Override with Config.build.chart_js_url or window.MANGO_CHARTJS_URL.
DEFAULT_CHARTJS_URL = "https://cdn.jsdelivr.net/npm/chart.js@4/auto/+esm"


def _bootstrap(context) -> str:
    """Return the dataviz client <script> exactly once per rendered page."""
    render_ctx = getattr(context, "render_context", None)
    if render_ctx is not None:
        if render_ctx.get(_BOOTSTRAP_FLAG):
            return ""
        render_ctx[_BOOTSTRAP_FLAG] = True

    try:
        js = _CLIENT_JS_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return "<!-- MangoFlow dataviz client missing -->"

    chartjs_url = DEFAULT_CHARTJS_URL
    try:
        from django.conf import settings

        config = getattr(settings, "MANGOFLOW_CONFIG", None)
        build = getattr(config, "build", None)
        chartjs_url = getattr(build, "chart_js_url", None) or DEFAULT_CHARTJS_URL
    except Exception:
        pass

    return (
        f'<script data-mango-dataviz data-chartjs-url="{escape(chartjs_url)}">{js}</script>'
    )


def _json_attr(payload: dict) -> str:
    """Serialize a payload for embedding in an HTML attribute."""
    return escape(json.dumps(payload, ensure_ascii=False, default=str))


# ── {% chart %} ──


def _normalize_chart_data(data, labels, datasets, label):
    """Accept a dict, a list of numbers, or explicit datasets."""
    if datasets is not None:
        return list(labels or []), datasets

    if isinstance(data, dict):
        return list(data.keys()), [{"label": label or "", "data": list(data.values())}]

    if data is not None:
        return list(labels or []), [{"label": label or "", "data": list(data)}]

    return list(labels or []), []


@register.simple_tag(takes_context=True)
def chart(context, data=None, type="bar", labels=None, datasets=None, label=None,
          id=None, height=None, width=None, options=None):
    """Render a Chart.js chart from Python data — no JavaScript to write.

    Usage:
        {% chart sales type="bar" label="Ventes" %}                {# dict {label: value} #}
        {% chart values labels=months type="line" label="CA" %}    {# list + labels #}
        {% chart datasets=series labels=months type="line" %}      {# multi-series #}
        {% chart sales options='{"plugins":{"legend":{"display":false}}}' %}
    """
    chart_labels, chart_datasets = _normalize_chart_data(data, labels, datasets, label)

    if isinstance(options, str):
        try:
            options = json.loads(options)
        except (TypeError, ValueError):
            raise template.TemplateSyntaxError(
                "{% chart %}: options= must be valid JSON."
            )

    payload = {
        "type": type,
        "data": {"labels": chart_labels, "datasets": chart_datasets},
        "options": options or {},
    }

    attrs = [f"data-mango-chart='{_json_attr(payload)}'"]
    if id:
        attrs.append(f'id="{escape(id)}"')
    if height:
        attrs.append(f'height="{escape(str(height))}"')
    if width:
        attrs.append(f'width="{escape(str(width))}"')

    html = (
        f'<div class="mango-chart"><canvas {" ".join(attrs)}></canvas></div>'
        f"{_bootstrap(context)}"
    )
    return mark_safe(html)


# ── {% datatable %} ──


def _parse_fields(fields: str | None, sample) -> list[tuple[str, str]]:
    """Parse 'title,author.name:Auteur' into [(path, label), ...]."""
    if fields:
        parsed = []
        for spec in str(fields).split(","):
            spec = spec.strip()
            if not spec:
                continue
            if ":" in spec:
                path, header = spec.split(":", 1)
            else:
                path, header = spec, spec.split(".")[-1].replace("_", " ").title()
            parsed.append((path.strip(), header.strip()))
        return parsed

    # Infer from the first row
    if sample is None:
        return []
    if isinstance(sample, dict):
        return [(k, k.replace("_", " ").title()) for k in sample.keys()]
    # Django model instance: use concrete fields
    meta = getattr(sample, "_meta", None)
    if meta is not None:
        return [
            (f.name, f.verbose_name.title() if hasattr(f, "verbose_name") else f.name)
            for f in meta.concrete_fields
        ]
    return []


def _resolve_path(row, path: str):
    """Resolve a dotted path ('author.name') on a dict or object."""
    value = row
    for part in path.split("."):
        if value is None:
            return ""
        if isinstance(value, dict):
            value = value.get(part, "")
        else:
            value = getattr(value, part, "")
            if callable(value):
                value = value()
    return "" if value is None else value


@register.simple_tag(takes_context=True)
def datatable(context, rows, fields=None, per_page=10, search=True, id=None,
              empty="No data.", css_class="mango-datatable"):
    """Render a paginated, searchable data table from a queryset or list.

    The full table is server-rendered (works without JavaScript); the client
    module adds pagination and instant search.

    Usage:
        {% datatable articles fields="title:Titre,author.name:Auteur,created_at" %}
        {% datatable stats per_page=25 search=False id="stats" %}
    """
    rows = list(rows) if rows is not None else []
    columns = _parse_fields(fields, rows[0] if rows else None)

    config = {
        "perPage": int(per_page),
        "search": bool(search),
        "total": len(rows),
    }

    parts = [
        f'<table class="{escape(css_class)}"'
        + (f' id="{escape(id)}"' if id else "")
        + f" data-mango-table='{_json_attr(config)}'>"
    ]

    if columns:
        parts.append("<thead><tr>")
        for _path, header in columns:
            parts.append(f"<th>{escape(header)}</th>")
        parts.append("</tr></thead>")

    parts.append("<tbody>")
    if rows and columns:
        for row in rows:
            parts.append("<tr>")
            for path, _header in columns:
                parts.append(f"<td>{escape(str(_resolve_path(row, path)))}</td>")
            parts.append("</tr>")
    else:
        colspan = max(len(columns), 1)
        parts.append(
            f'<tr data-mango-empty><td colspan="{colspan}">{escape(str(empty))}</td></tr>'
        )
    parts.append("</tbody></table>")

    parts.append(_bootstrap(context))
    return mark_safe("".join(parts))


# ── {% export_button %} ──


@register.simple_tag(takes_context=True)
def export_button(context, target, filename="export.csv", label="Export CSV",
                  css_class="mango-export-btn"):
    """Render a button that downloads a table's data as CSV, client-side.

    `target` is the id of a <table> on the page (typically a {% datatable %}
    with id=...). All rows are exported, not just the visible page.

    Usage:
        {% datatable articles id="articles" %}
        {% export_button "articles" filename="articles.csv" label="Exporter" %}
    """
    config = {"target": str(target), "filename": str(filename), "format": "csv"}
    html = (
        f'<button type="button" class="{escape(css_class)}"'
        f" data-mango-export='{_json_attr(config)}'>{escape(str(label))}</button>"
        f"{_bootstrap(context)}"
    )
    return mark_safe(html)
