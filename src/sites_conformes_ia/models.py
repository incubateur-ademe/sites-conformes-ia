from django.db import models
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting


@register_setting(icon="doc-full")
class LlmsTxtSettings(BaseSiteSetting):
    content = models.TextField(
        "Texte en Markdown",
        blank=True,
        help_text=(
            "Ajouté à /llms.txt entre la présentation du site et la liste des pages : "
            "ce qu'un agent IA doit savoir pour bien utiliser le site (public visé, "
            "pages à lire en premier, vocabulaire). Écrit en Markdown, sans titre de "
            "niveau 1 ; un titre de niveau 2 ouvre une section de liens."
        ),
    )

    class Meta:
        verbose_name = "llms.txt"
