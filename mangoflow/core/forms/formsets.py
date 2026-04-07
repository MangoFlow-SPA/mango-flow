"""Dynamic formsets for MangoFlow.

Renders a Django-style formset with client-side add/remove rows.
Uses x-data for reactive row management.
"""

from __future__ import annotations

from typing import Any

from django.utils.html import escape


def render_formset(
    name: str,
    fields: list[dict[str, Any]],
    initial: list[dict[str, Any]] | None = None,
    extra: int = 1,
    can_delete: bool = True,
    max_num: int = 0,
    min_num: int = 0,
) -> str:
    """Render a dynamic formset.

    Args:
        name: Formset name (used as field prefix: items-0-field, items-1-field, ...)
        fields: List of field specs [{name, type, label, required}]
        initial: Initial data rows
        extra: Number of empty extra rows
        can_delete: Allow row deletion
        max_num: Maximum allowed rows (0 = unlimited)
        min_num: Minimum required rows
    """
    initial = initial or []
    initial_count = len(initial)
    total_count = initial_count + extra

    parts: list[str] = []
    parts.append(
        f'<div class="mango-formset" '
        f'x-data="{{ '
        f'  count: {total_count}, '
        f'  rows: Array.from({{length: {total_count}}}, (_, i) => i), '
        f'  addRow() {{ this.rows.push(this.count++); }}, '
        f'  removeRow(idx) {{ this.rows = this.rows.filter(r => r !== idx); }} '
        f'}}" '
        f'data-formset="{escape(name)}">'
    )

    # Management form (Django-compatible)
    parts.append(
        f'  <input type="hidden" name="{escape(name)}-TOTAL_FORMS" :value="rows.length">'
        f'  <input type="hidden" name="{escape(name)}-INITIAL_FORMS" value="{initial_count}">'
    )
    if min_num:
        parts.append(f'  <input type="hidden" name="{escape(name)}-MIN_NUM_FORMS" value="{min_num}">')
    if max_num:
        parts.append(f'  <input type="hidden" name="{escape(name)}-MAX_NUM_FORMS" value="{max_num}">')

    # Render rows
    parts.append(
        f'  <template x-for="(idx, i) in rows" :key="idx">'
        f'    <div class="mango-formset-row" :data-row-index="idx">'
    )

    for field in fields:
        field_name = field["name"]
        field_type = field.get("type", "text")
        label = field.get("label", field_name.title())
        required_attr = "required" if field.get("required") else ""

        parts.append(
            f'      <label>'
            f'        <span>{escape(label)}</span>'
            f'        <input type="{escape(field_type)}" '
            f'          :name="`{escape(name)}-${{idx}}-{escape(field_name)}`" '
            f'          {required_attr}>'
            f'      </label>'
        )

    if can_delete:
        parts.append(
            f'      <button type="button" @click="removeRow(idx)" '
            f'        class="mango-formset-remove">Remove</button>'
        )

    parts.append("    </div>")
    parts.append("  </template>")

    # Add button
    add_check = ""
    if max_num:
        add_check = f' x-show="rows.length < {max_num}"'

    parts.append(
        f'  <button type="button" @click="addRow()" '
        f'    class="mango-formset-add"{add_check}>Add row</button>'
    )
    parts.append("</div>")

    return "\n".join(parts)
