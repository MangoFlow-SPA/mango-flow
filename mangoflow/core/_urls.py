"""Internal root URLconf for MangoFlow projects.

This module is set as ROOT_URLCONF by the settings generator.
It assembles URL patterns from the file-based router and extra_urlpatterns.
"""

from django.http import HttpResponse
from django.urls import path


def _placeholder_index(request):
    """Temporary index view until the router is implemented."""
    return HttpResponse(
        "<h1>MangoFlow</h1>"
        "<p>The framework is installed. Create <code>pages/index.html</code> to get started.</p>",
        content_type="text/html",
    )


# Placeholder — the file-based router (Step 3) will populate this dynamically.
urlpatterns = [
    path("", _placeholder_index, name="index"),
]
