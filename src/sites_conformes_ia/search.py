"""Semantic search with the Albert API (https://albert.api.etalab.gouv.fr).

Each published public page is sent as Markdown to an Albert collection, which
splits and embeds it. A search asks Albert for the closest chunks (hybrid:
meaning and words), and shows their pages in that order.

Settings: SF_IA_SEMANTIC_SEARCH, ALBERT_API_KEY, ALBERT_COLLECTION_ID (created
by ``manage.py albert_index``), and SEARCH_VIEW pointing to SemanticSearchView.
"""

import json
import logging

import requests
from django.conf import settings
from django.db.models import Case, IntegerField, When
from sites_conformes.core.views import SearchResultsView
from wagtail.admin.rich_text.converters.html_markdown import html_to_markdown
from wagtail.models import Page, Site

logger = logging.getLogger(__name__)

API = "https://albert.api.etalab.gouv.fr/v1"
# Chunks asked for one search: several often come from the same page.
CHUNKS = 50


def enabled() -> bool:
    return bool(
        getattr(settings, "SF_IA_SEMANTIC_SEARCH", False)
        and getattr(settings, "ALBERT_API_KEY", "")
        and getattr(settings, "ALBERT_COLLECTION_ID", None)
    )


def call(method: str, path: str, **kwargs):
    response = requests.request(
        method,
        f"{API}{path}",
        headers={"Authorization": f"Bearer {settings.ALBERT_API_KEY}"},
        timeout=kwargs.pop("timeout", 10),
        **kwargs,
    )
    response.raise_for_status()
    return response.json() if response.content else None


def create_collection(name: str) -> int:
    return call("POST", "/collections", json={"name": name, "visibility": "private"})["id"]


def remove_page(page) -> None:
    name = f"page-{page.pk}"
    found = call(
        "GET",
        "/documents",
        params={"name": name, "collection_id": settings.ALBERT_COLLECTION_ID, "limit": 100},
    )
    for document in found["data"]:
        if document["name"] == name:
            call("DELETE", f"/documents/{document['id']}")


def index_page(page) -> None:
    """Replaces the page in the collection: Albert has no document update."""
    remove_page(page)
    if not page.live or page.get_view_restrictions().exists():
        return
    # The page as visitors see it, whatever its type and blocks.
    response = page.make_preview_request()
    markdown = html_to_markdown(response.content.decode(), base_url=page.get_full_url())
    if not markdown.strip():
        return
    call(
        "POST",
        "/documents",
        files={"file": (f"page-{page.pk}.md", markdown.encode(), "text/markdown")},
        data={
            "name": f"page-{page.pk}",
            "collection_id": settings.ALBERT_COLLECTION_ID,
            # Copied on every chunk: how a search result finds its page.
            "metadata": json.dumps({"page_id": page.pk}),
        },
        timeout=60,
    )


def search_page_ids(query: str) -> list[int]:
    """Ids of the pages matching the query, best first."""
    found = call(
        "POST",
        "/search",
        json={
            "collection_ids": [settings.ALBERT_COLLECTION_ID],
            "query": query,
            "method": "hybrid",
            "limit": CHUNKS,
        },
    )
    ids = [result["chunk"]["metadata"]["page_id"] for result in found["data"]]
    return list(dict.fromkeys(ids))


# ponytail: Albert is called while the editor waits for the publication. Move
# these to a background task if publishing gets slow.
def on_publish(sender, instance, **kwargs):
    sync(index_page, instance)


def on_remove(sender, instance, **kwargs):
    if isinstance(instance, Page):
        sync(remove_page, instance)


def sync(action, page) -> None:
    if not enabled():
        return
    try:
        action(page)
    except Exception:
        # Publishing must not fail because Albert does: `albert_index` catches up.
        logger.exception("Albert: %s failed for page %s", action.__name__, page.pk)


class SemanticSearchView(SearchResultsView):
    """The search of sites-conformes, ranked by Albert. Without Albert, the usual one."""

    def get_queryset(self):
        query = self.request.GET.get("q")
        if not query or not enabled():
            return super().get_queryset()
        try:
            ids = search_page_ids(query)
        except Exception:
            logger.exception("Albert: search failed, falling back to the default search")
            return super().get_queryset()
        if not ids:
            return Page.objects.none()
        # Albert's answer is not trusted on what may be shown: only live public
        # pages of this site, as in the default search.
        root = Site.find_for_request(self.request).root_page.localized
        rank = Case(
            *(When(pk=pk, then=position) for position, pk in enumerate(ids)),
            output_field=IntegerField(),
        )
        pages = Page.objects.descendant_of(root, inclusive=True).live().public()
        return pages.filter(pk__in=ids).order_by(rank)
