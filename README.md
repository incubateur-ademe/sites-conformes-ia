# sites-conformes-ia

Rend un site [sites-conformes](https://github.com/numerique-gouv/sites-conformes)
lisible par les agents IA. Demande Wagtail 8.1.

## Installation

```bash
uv add sites-conformes-ia
```

```python
# settings.py
INSTALLED_APPS = [
    "sites_conformes_ia",  # avant "sites_conformes"
    ...,
]
MIDDLEWARE = [
    ...,
    "sites_conformes_ia.middleware.MarkdownMiddleware",  # en dernier
]

# urls.py, avant les URL de Wagtail
urlpatterns = [
    path("", include("sites_conformes_ia.urls")),
    ...,
]
```

Puis `python manage.py migrate`.

## Réglages

Tout est désactivé par défaut.

| Réglage | Active |
|---|---|
| `SF_IA_MARKDOWN` | chaque page en Markdown : `/conseils.md`, `/index.md`, ou l'en-tête `Accept: text/markdown` |
| `SF_IA_LLMS_TXT` | [`/llms.txt`](https://llmstxt.org/), complété depuis **Réglages → llms.txt** dans l'administration |
| `SF_IA_WEBMCP` | des outils [WebMCP](https://webmachinelearning.github.io/webmcp/) de lecture du site |
| `SF_IA_SEMANTIC_SEARCH` | la recherche classée par l'[API Albert](https://albert.api.etalab.gouv.fr) |

## Recherche avec Albert

```python
SF_IA_SEMANTIC_SEARCH = True
ALBERT_API_KEY = "..."
ALBERT_COLLECTION_ID = 123  # affiché par albert_index à sa première exécution
SEARCH_VIEW = "sites_conformes_ia.search.SemanticSearchView"
```

`python manage.py albert_index` crée la collection si besoin et y envoie
toutes les pages. Ensuite, chaque publication met Albert à jour. Si Albert ne
répond pas, la recherche de sites-conformes prend le relais.

L'URL de recherche du projet doit passer par
`sites_conformes.core.search_view_loader.get_search_results_view()`.

## Développement

```bash
just install
just lint
just test
```
