from django.conf import settings
from django.http import Http404, HttpResponse
from sites_conformes.core.models import CmsDsfrConfig
from wagtail.models import Page, Site

from .middleware import markdown_url
from .models import LlmsTxtSettings


def llms_txt(request):
    """The published public pages of the site, as https://llmstxt.org/ describes."""
    if not getattr(settings, "SF_IA_LLMS_TXT", False):
        raise Http404
    # Without the Markdown versions, the list points to the HTML pages.
    link = markdown_url if getattr(settings, "SF_IA_MARKDOWN", False) else str
    site = Site.find_for_request(request)
    config = CmsDsfrConfig.for_request(request)
    lines = [f"# {config.site_title}", ""]
    if config.site_tagline:
        lines += [f"> {config.site_tagline}", ""]
    # Written by the editors in the admin (Settings > llms.txt).
    if extra := LlmsTxtSettings.for_request(request).content.strip():
        lines += [extra.replace("\r\n", "\n"), ""]
    lines += ["## Pages", ""]
    # ponytail: one flat list in tree order. Split it into sections by top-level
    # page if a site grows past a few hundred pages.
    pages = Page.objects.descendant_of(site.root_page, inclusive=True).live().public()
    for page in pages.order_by("path"):
        url = page.get_full_url(request)
        if not url:
            continue
        description = f": {page.search_description}" if page.search_description else ""
        lines.append(f"- [{page.title}]({link(url)}){description}")
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")
