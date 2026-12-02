"""Markdown version of any HTML page, for the agents that ask for it.

Two ways to ask: the address of the page followed by ``.md`` (``/conseils.md``
for ``/conseils/``, ``/index.md`` for the home page), as the llms.txt proposal
recommends, or the ``Accept: text/markdown`` header on the address itself.

The page is rendered as usual, then its ``<main>`` goes through the HTML to
Markdown converter of Wagtail 8.1. Working on the rendered page rather than on
the page models covers every page type, and the search results too.
"""

from urllib.parse import urlsplit

from django.conf import settings
from django.utils.cache import patch_vary_headers
from wagtail.admin.rich_text.converters.html_markdown import html_to_markdown

MEDIA_TYPES = ["text/html", "text/markdown"]


def markdown_url(url: str) -> str:
    """Address of the Markdown version of the page at ``url`` (no query string)."""
    stem = url.rstrip("/")
    # The root of a site has no name to add ".md" to.
    return f"{stem}.md" if urlsplit(stem).path else f"{stem}/index.md"


def html_path(path: str) -> str:
    """Path of the page whose Markdown version is at ``path``."""
    path = path.removesuffix(".md")
    return path.removesuffix("index") if path.endswith("/index") else f"{path}/"


class MarkdownMiddleware:
    """Goes last in MIDDLEWARE: it rewrites the path before the URL is resolved."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not getattr(settings, "SF_IA_MARKDOWN", False):
            return self.get_response(request)
        by_suffix = request.path_info.endswith(".md")
        if by_suffix:
            request.path_info = html_path(request.path_info)
            request.path = html_path(request.path)
        response = self.get_response(request)

        if (
            response.status_code != 200
            or response.streaming
            or not response.get("Content-Type", "").startswith("text/html")
        ):
            return response
        if not by_suffix:
            # Same address, two representations: caches must tell them apart.
            patch_vary_headers(response, ["Accept"])
            # Without a preference (browsers, `Accept: */*`), HTML wins.
            if request.get_preferred_type(MEDIA_TYPES) != "text/markdown":
                return response

        html_url = request.build_absolute_uri()
        response.content = html_to_markdown(
            response.content.decode(response.charset), base_url=html_url
        )
        response["Content-Type"] = "text/markdown; charset=utf-8"
        # Search engines index the HTML page, not this copy of it.
        response["Link"] = f'<{html_url}>; rel="canonical"'
        return response
