# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-02

### Added

- Markdown version of every page, at its address followed by `.md` or with
  the `Accept: text/markdown` header.
- `/llms.txt`, the list of the published pages of the site.
- WebMCP tools (`search_site`, `read_page`, `list_pages`) for the agents of
  browsers that support them.
- A Markdown text written in the admin (Settings > llms.txt) is added to
  `/llms.txt`.
- Semantic search with the Albert API: pages are indexed when published, and
  the search results follow Albert's ranking.
- One setting per feature, all off by default: `SF_IA_MARKDOWN`,
  `SF_IA_LLMS_TXT`, `SF_IA_WEBMCP`, `SF_IA_SEMANTIC_SEARCH`.
