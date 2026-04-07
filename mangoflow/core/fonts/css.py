"""Font CSS generation with self-hosting and fallback metrics.

Reduces CLS (Cumulative Layout Shift) by providing metric-matched
fallback fonts and font-display: swap by default.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FallbackMetrics:
    """Override metrics for a fallback font, mimicking the target font."""
    family: str
    fallback: str  # System font to use (e.g., 'Arial')
    ascent_override: float  # %
    descent_override: float  # %
    line_gap_override: float  # %
    size_adjust: float  # %


# Pre-computed metrics for popular Google Fonts.
# Numbers from https://github.com/seek-oss/capsize and Next.js font optimizations.
_FALLBACK_METRICS: dict[str, FallbackMetrics] = {
    "Inter": FallbackMetrics(
        family="Inter",
        fallback="Arial",
        ascent_override=90.49,
        descent_override=22.56,
        line_gap_override=0.0,
        size_adjust=107.06,
    ),
    "Roboto": FallbackMetrics(
        family="Roboto",
        fallback="Arial",
        ascent_override=92.77,
        descent_override=24.41,
        line_gap_override=0.0,
        size_adjust=100.30,
    ),
    "Open Sans": FallbackMetrics(
        family="Open Sans",
        fallback="Arial",
        ascent_override=101.55,
        descent_override=27.83,
        line_gap_override=0.0,
        size_adjust=105.18,
    ),
    "Lato": FallbackMetrics(
        family="Lato",
        fallback="Arial",
        ascent_override=98.18,
        descent_override=21.18,
        line_gap_override=0.0,
        size_adjust=100.66,
    ),
    "Poppins": FallbackMetrics(
        family="Poppins",
        fallback="Arial",
        ascent_override=92.0,
        descent_override=30.66,
        line_gap_override=8.66,
        size_adjust=113.46,
    ),
}


def get_fallback_metrics(family: str) -> FallbackMetrics | None:
    """Get fallback metrics for a font family, or None if not in our table."""
    return _FALLBACK_METRICS.get(family)


def generate_font_css(
    families: list[str],
    display: str = "swap",
    weights: list[int] | None = None,
) -> str:
    """Generate CSS @font-face rules + fallback metrics for a list of font families.

    Args:
        families: List of font family names (e.g., ['Inter', 'Roboto'])
        display: font-display value (swap, auto, block, fallback, optional)
        weights: List of font weights to include (default: [400, 700])
    """
    weights = weights or [400, 700]
    parts: list[str] = []

    for family in families:
        family_slug = family.replace(" ", "-").lower()

        for weight in weights:
            parts.append(
                f"@font-face {{\n"
                f"  font-family: '{family}';\n"
                f"  font-style: normal;\n"
                f"  font-weight: {weight};\n"
                f"  font-display: {display};\n"
                f"  src: url('/static/fonts/{family_slug}-{weight}.woff2') format('woff2');\n"
                f"}}\n"
            )

        # Generate fallback @font-face if we have metrics
        metrics = get_fallback_metrics(family)
        if metrics:
            parts.append(
                f"@font-face {{\n"
                f"  font-family: '{family}-fallback';\n"
                f"  src: local('{metrics.fallback}');\n"
                f"  ascent-override: {metrics.ascent_override}%;\n"
                f"  descent-override: {metrics.descent_override}%;\n"
                f"  line-gap-override: {metrics.line_gap_override}%;\n"
                f"  size-adjust: {metrics.size_adjust}%;\n"
                f"}}\n"
            )

    return "\n".join(parts)


def get_preload_links(families: list[str], weights: list[int] | None = None) -> str:
    """Generate <link rel='preload'> tags for critical fonts."""
    weights = weights or [400]
    parts: list[str] = []

    for family in families:
        family_slug = family.replace(" ", "-").lower()
        for weight in weights:
            parts.append(
                f'<link rel="preload" '
                f'href="/static/fonts/{family_slug}-{weight}.woff2" '
                f'as="font" type="font/woff2" crossorigin>'
            )

    return "\n".join(parts)
