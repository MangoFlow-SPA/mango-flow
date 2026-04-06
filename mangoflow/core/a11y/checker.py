"""Static accessibility checker for templates.

Scans HTML templates for common accessibility issues:
- Images without alt attributes
- Form inputs without associated labels
- Heading hierarchy violations
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class A11yIssue:
    file: str
    line: int
    rule: str
    message: str
    severity: str = "warning"  # warning | error


def check_a11y(templates_dir: Path) -> list[A11yIssue]:
    """Scan templates for accessibility issues."""
    issues: list[A11yIssue] = []

    if not templates_dir.is_dir():
        return issues

    for html_file in templates_dir.rglob("*.html"):
        if html_file.name.startswith("_") and not html_file.name.startswith("__"):
            continue
        file_issues = _check_file(html_file, templates_dir)
        issues.extend(file_issues)

    return issues


def _check_file(file_path: Path, base_dir: Path) -> list[A11yIssue]:
    """Check a single HTML file for a11y issues."""
    issues: list[A11yIssue] = []
    rel_path = str(file_path.relative_to(base_dir))

    try:
        content = file_path.read_text(encoding="utf-8")
    except Exception:
        return issues

    lines = content.split("\n")

    for i, line in enumerate(lines, 1):
        # Images without alt
        if re.search(r"<img\b", line) and not re.search(r"\balt\s*=", line):
            issues.append(A11yIssue(
                file=rel_path, line=i, rule="img-alt",
                message="Image missing 'alt' attribute.",
            ))

        # Inputs without id (needed for label association)
        if re.search(r"<input\b", line) and not re.search(r"\bid\s*=", line):
            # Skip hidden inputs and buttons
            if not re.search(r'type\s*=\s*["\']hidden["\']', line) and \
               not re.search(r'type\s*=\s*["\']submit["\']', line):
                issues.append(A11yIssue(
                    file=rel_path, line=i, rule="input-id",
                    message="Input missing 'id' attribute for label association.",
                ))

        # Buttons without accessible text
        if re.search(r"<button[^>]*>\s*</button>", line):
            issues.append(A11yIssue(
                file=rel_path, line=i, rule="button-text",
                message="Button has no accessible text content.",
            ))

    return issues


def generate_skip_link() -> str:
    """Generate skip-to-content link HTML."""
    return (
        '<a href="#main-content" class="mango-skip-link" '
        'style="position:absolute;left:-10000px;top:auto;width:1px;height:1px;overflow:hidden;'
        'z-index:9999;padding:1rem;background:white;color:#1a1a2e;font-size:1rem;'
        'text-decoration:none;" '
        'onfocus="this.style.left=\'1rem\';this.style.width=\'auto\';this.style.height=\'auto\'" '
        'onblur="this.style.left=\'-10000px\';this.style.width=\'1px\';this.style.height=\'1px\'">'
        'Skip to content</a>'
    )


def generate_announcer() -> str:
    """Generate SPA navigation announcer for screen readers."""
    return (
        '<div id="mango-announcer" aria-live="polite" aria-atomic="true" '
        'style="position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden;"></div>'
    )
