"""Multi-step form wizards.

Renders a multi-step form with client-side step navigation,
data accumulation, and final submission to a server action.
"""

from __future__ import annotations

from typing import Any

from django.utils.html import escape


def render_wizard(
    name: str,
    action: str,
    steps: list[dict[str, Any]],
    persist_session: bool = True,
) -> str:
    """Render a multi-step wizard form.

    Args:
        name: Wizard identifier
        action: Server action to call on final submit
        steps: List of step specs [{key, title, fields: [...]}]
        persist_session: Save partial data to sessionStorage
    """
    if not steps:
        return ""

    storage_key = f"mango_wizard_{name}"

    parts: list[str] = []
    parts.append(
        f'<div class="mango-wizard" '
        f'x-data="{{ '
        f'  step: 0, '
        f'  data: {{}}, '
        f'  steps: {len(steps)}, '
        f'  init() {{ '
        f'    {"const saved = sessionStorage.getItem(`" + storage_key + "`); if (saved) try { this.data = JSON.parse(saved) } catch {}" if persist_session else ""}'
        f'  }}, '
        f'  next() {{ if (this.step < this.steps - 1) this.step++; '
        f'    {"sessionStorage.setItem(`" + storage_key + "`, JSON.stringify(this.data));" if persist_session else ""}'
        f'  }}, '
        f'  prev() {{ if (this.step > 0) this.step--; }}, '
        f'  goToStep(s) {{ this.step = s; }} '
        f'}}" '
        f'data-wizard="{escape(name)}">'
    )

    # Progress bar
    parts.append('  <div class="mango-wizard-progress">')
    for i, step in enumerate(steps):
        title = step.get("title", f"Step {i + 1}")
        parts.append(
            f'    <div class="mango-wizard-step-indicator" '
            f'      :class="{{ active: step === {i}, completed: step > {i} }}" '
            f'      @click="goToStep({i})">'
            f'      <span class="step-num">{i + 1}</span>'
            f'      <span class="step-title">{escape(title)}</span>'
            f'    </div>'
        )
    parts.append("  </div>")

    # Steps
    for i, step in enumerate(steps):
        parts.append(f'  <div class="mango-wizard-step" x-show="step === {i}">')
        parts.append(f'    <h2>{escape(step.get("title", ""))}</h2>')

        for field in step.get("fields", []):
            field_name = field["name"]
            field_type = field.get("type", "text")
            label = field.get("label", field_name.title())
            required = "required" if field.get("required") else ""

            parts.append(
                f'    <label>'
                f'      <span>{escape(label)}</span>'
                f'      <input type="{escape(field_type)}" '
                f'        x-model="data.{escape(field_name)}" {required}>'
                f'    </label>'
            )

        # Step navigation
        parts.append('    <div class="mango-wizard-nav">')
        if i > 0:
            parts.append('      <button type="button" @click="prev()">Back</button>')
        if i < len(steps) - 1:
            parts.append('      <button type="button" @click="next()">Next</button>')
        else:
            parts.append(
                f'      <button type="button" '
                f'        x-action="{escape(action)}" '
                f'        :x-params="JSON.stringify(data)" '
                f'        x-loading="Submitting...">Submit</button>'
            )
        parts.append("    </div>")
        parts.append("  </div>")

    parts.append("</div>")
    return "\n".join(parts)
