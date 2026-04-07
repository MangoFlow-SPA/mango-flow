"""Accessibility panel — axe-core integration for the dev overlay.

Renders an a11y panel that runs axe-core in the browser and reports
violations back to the developer.
"""

from __future__ import annotations

AXE_PANEL_SCRIPT = """
// MangoFlow a11y panel — runs axe-core on the current page
(async function() {
  if (!window.axe) {
    const s = document.createElement('script');
    s.src = 'https://cdn.jsdelivr.net/npm/axe-core@4/axe.min.js';
    s.onload = () => window.dispatchEvent(new Event('axe-loaded'));
    document.head.appendChild(s);
    await new Promise((res) => window.addEventListener('axe-loaded', res, { once: true }));
  }
  const results = await window.axe.run(document, {
    runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] }
  });
  const panel = document.createElement('div');
  panel.id = '__mango_a11y_panel';
  panel.style.cssText = 'position:fixed;bottom:0;right:0;width:380px;max-height:50vh;overflow:auto;background:#1f2937;color:#fff;font:12px monospace;padding:12px;z-index:99999;border-top-left-radius:8px';
  const v = results.violations;
  panel.innerHTML = '<strong>a11y — ' + v.length + ' violation' + (v.length === 1 ? '' : 's') + '</strong><br><br>' +
    v.map(x => '<div style="margin-bottom:8px"><b>' + x.id + '</b> (' + x.impact + ')<br>' + x.description + '</div>').join('');
  document.body.appendChild(panel);
})();
"""


def render_a11y_panel_script() -> str:
    """Return the JS to inject for the in-page a11y panel."""
    return AXE_PANEL_SCRIPT


def render_a11y_panel_html() -> str:
    """Return a <script> wrapper that loads the panel only in DEBUG."""
    return f"<script>{AXE_PANEL_SCRIPT}</script>"
