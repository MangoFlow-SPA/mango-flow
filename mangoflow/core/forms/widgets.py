"""Enriched form widgets for MangoFlow.

Each widget renders HTML with progressive enhancement: works without JS,
enhanced when the runtime is loaded.
"""

from __future__ import annotations

from typing import Any

from django.utils.html import escape


def render_date_picker(name: str, value: str = "", min_value: str = "", max_value: str = "", **attrs: Any) -> str:
    """Native HTML5 date input with min/max constraints."""
    parts = [
        f'<input type="date" name="{escape(name)}" id="field-{escape(name)}"',
        f'value="{escape(value)}"' if value else "",
        f'min="{escape(min_value)}"' if min_value else "",
        f'max="{escape(max_value)}"' if max_value else "",
    ]
    for k, v in attrs.items():
        parts.append(f'{k}="{escape(str(v))}"')
    parts.append("class=\"mango-date-picker\">")
    return " ".join(p for p in parts if p)


def render_color_picker(name: str, value: str = "#000000", **attrs: Any) -> str:
    """Native HTML5 color input with hex preview."""
    return (
        f'<input type="color" name="{escape(name)}" id="field-{escape(name)}" '
        f'value="{escape(value)}" class="mango-color-picker">'
    )


def render_tags_input(name: str, value: list[str] | None = None, suggestions: list[str] | None = None, **attrs: Any) -> str:
    """Tags input with comma-separated values and optional suggestions.

    Uses x-data for client-side reactive list management.
    """
    initial = value or []
    suggestions_attr = ",".join(suggestions or [])

    initial_json = "[" + ",".join(f'&quot;{escape(t)}&quot;' for t in initial) + "]"

    return (
        f'<div class="mango-tags-input" '
        f'x-data="{{ tags: {initial_json}, current: \'\' }}" '
        f'data-name="{escape(name)}" '
        f'data-suggestions="{escape(suggestions_attr)}">'
        f'  <div class="mango-tags-list">'
        f'    <template x-for="(tag, i) in tags" :key="i">'
        f'      <span class="mango-tag">'
        f'        <span x-text="tag"></span>'
        f'        <button type="button" @click="tags.splice(i, 1)">&times;</button>'
        f'      </span>'
        f'    </template>'
        f'  </div>'
        f'  <input type="text" x-model="current" '
        f'    @keydown.enter.prevent="if(current) {{ tags.push(current); current = \'\' }}" '
        f'    @keydown.comma.prevent="if(current) {{ tags.push(current); current = \'\' }}" '
        f'    placeholder="Add tag and press Enter" />'
        f'  <input type="hidden" name="{escape(name)}" :value="tags.join(\',\')">'
        f'</div>'
    )


def render_autocomplete(
    name: str,
    value: str = "",
    source_url: str = "",
    placeholder: str = "Start typing...",
    **attrs: Any,
) -> str:
    """Autocomplete input that fetches suggestions from a server URL.

    The server URL is called with ?q=<query> and should return JSON {results: [...]}.
    """
    return (
        f'<div class="mango-autocomplete" '
        f'x-data="{{ query: \'{escape(value)}\', results: [], open: false }}" '
        f'data-source="{escape(source_url)}">'
        f'  <input type="text" name="{escape(name)}" '
        f'    x-model="query" '
        f'    @input.debounce.300ms="if(query.length>=2) {{ '
        f'      fetch(\'{escape(source_url)}?q=\'+encodeURIComponent(query))'
        f'      .then(r => r.json())'
        f'      .then(d => {{ results = d.results || []; open = true }})'
        f'    }}" '
        f'    @blur="setTimeout(() => open = false, 200)" '
        f'    placeholder="{escape(placeholder)}">'
        f'  <ul x-show="open && results.length" class="mango-autocomplete-results">'
        f'    <template x-for="r in results" :key="r.id || r">'
        f'      <li @click="query = r.label || r; open = false" x-text="r.label || r"></li>'
        f'    </template>'
        f'  </ul>'
        f'</div>'
    )


def render_file_upload(
    name: str,
    accept: str = "",
    multiple: bool = False,
    max_size: str = "10MB",
    drag_drop: bool = True,
    **attrs: Any,
) -> str:
    """File upload with drag & drop, preview, and progress."""
    multiple_attr = "multiple" if multiple else ""
    accept_attr = f'accept="{escape(accept)}"' if accept else ""

    return (
        f'<div class="mango-file-upload" '
        f'x-data="{{ files: [], dragging: false }}" '
        f'@dragover.prevent="dragging = true" '
        f'@dragleave.prevent="dragging = false" '
        f'@drop.prevent="dragging = false; files = Array.from($event.dataTransfer.files); '
        f'  $refs.input.files = $event.dataTransfer.files">'
        f'  <input type="file" name="{escape(name)}" id="field-{escape(name)}" '
        f'    {multiple_attr} {accept_attr} '
        f'    x-ref="input" '
        f'    @change="files = Array.from($event.target.files)" '
        f'    style="display:none">'
        f'  <label for="field-{escape(name)}" '
        f'    class="mango-file-drop-zone" '
        f'    :class="{{ \'dragging\': dragging }}">'
        f'    <span x-show="!files.length">Drop files here or click to browse</span>'
        f'    <span x-show="files.length">'
        f'      <strong x-text="files.length"></strong> file(s) selected'
        f'    </span>'
        f'  </label>'
        f'  <ul class="mango-file-list" x-show="files.length">'
        f'    <template x-for="f in files" :key="f.name">'
        f'      <li>'
        f'        <span x-text="f.name"></span>'
        f'        (<span x-text="(f.size/1024).toFixed(1)"></span> KB)'
        f'      </li>'
        f'    </template>'
        f'  </ul>'
        f'  <small class="mango-help">Max size: {escape(max_size)}</small>'
        f'</div>'
    )
