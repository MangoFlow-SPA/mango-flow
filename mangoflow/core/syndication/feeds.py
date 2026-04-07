"""@feed decorator for RSS/Atom syndication.

Wraps Django's syndication framework with a decorator-based API.

Usage:
    @feed(title='My Blog', link='/blog')
    def blog_feed():
        return Post.objects.filter(published=True).order_by('-created_at')[:20]
"""

from __future__ import annotations

from typing import Any, Callable

from django.contrib.syndication.views import Feed
from django.utils.feedgenerator import Atom1Feed


def feed(
    title: str,
    link: str,
    description: str = "",
    format: str = "rss",
    item_title: str = "title",
    item_description: str = "excerpt",
    item_link: str | None = None,
    item_pubdate: str = "created_at",
) -> Callable:
    """Decorator that turns a function into a Django syndication Feed view.

    Args:
        title: Feed title
        link: URL of the site
        description: Feed description
        format: 'rss' or 'atom'
        item_title: Model attribute for item title
        item_description: Model attribute for item description
        item_link: Attribute or method for item URL (defaults to get_absolute_url)
        item_pubdate: Attribute for item publication date
    """
    def decorator(fn: Callable) -> Callable:
        feed_class_attrs = {
            "title": title,
            "link": link,
            "description": description,
            "items": lambda self: fn(),
            "item_title": lambda self, item: getattr(item, item_title, str(item)),
            "item_description": lambda self, item: getattr(item, item_description, ""),
            "item_pubdate": lambda self, item: getattr(item, item_pubdate, None),
        }

        # Item link
        if item_link:
            feed_class_attrs["item_link"] = lambda self, item: (
                getattr(item, item_link)() if callable(getattr(item, item_link, None))
                else getattr(item, item_link, "/")
            )
        else:
            feed_class_attrs["item_link"] = lambda self, item: (
                item.get_absolute_url() if hasattr(item, "get_absolute_url") else "/"
            )

        # Atom format
        if format == "atom":
            feed_class_attrs["feed_type"] = Atom1Feed
            feed_class_attrs["subtitle"] = description

        FeedClass = type(f"{fn.__name__.title()}Feed", (Feed,), feed_class_attrs)

        # Return a Django view (Feed instance is a callable)
        instance = FeedClass()
        instance._is_feed = True
        instance._feed_fn = fn
        return instance

    return decorator
