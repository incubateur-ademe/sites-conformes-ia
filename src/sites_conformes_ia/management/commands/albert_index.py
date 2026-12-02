from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from wagtail.models import Page, Site

from sites_conformes_ia import search


class Command(BaseCommand):
    help = "Send every published public page to the Albert collection, creating it if needed."

    def handle(self, *args, **options):
        if not getattr(settings, "ALBERT_API_KEY", ""):
            raise CommandError("ALBERT_API_KEY is not set.")
        if not getattr(settings, "ALBERT_COLLECTION_ID", None):
            site = Site.objects.get(is_default_site=True)
            collection_id = search.create_collection(site.hostname)
            # Only for this run: the setting is what the site reads afterwards.
            settings.ALBERT_COLLECTION_ID = collection_id
            self.stdout.write(f"Collection created: set ALBERT_COLLECTION_ID={collection_id}")

        failed = 0
        for page in Page.objects.live().public().filter(depth__gt=1).specific().iterator():
            try:
                search.index_page(page)
            except Exception as error:
                failed += 1
                self.stderr.write(f"{page.url_path}: {error}")
            else:
                self.stdout.write(page.url_path)
        if failed:
            raise CommandError(f"{failed} page(s) not indexed.")
