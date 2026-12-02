from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class SitesConformesIaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "sites_conformes_ia"
    verbose_name = _("Content for AI agents")

    def ready(self):
        from django.db.models.signals import post_delete
        from wagtail.signals import page_published, page_unpublished

        from . import search

        # They do nothing unless SF_IA_SEMANTIC_SEARCH is on (search.enabled).
        page_published.connect(search.on_publish)
        page_unpublished.connect(search.on_remove)
        post_delete.connect(search.on_remove)
