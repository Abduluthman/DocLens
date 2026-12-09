# Starter documentation collection

## Selection

Five official Flask documentation source files from release **3.1.2**: project layout, application factories, blueprints, configuration, and testing. These topics match the scoped application and give us questions whose answers we can inspect manually.

This is a deliberately bounded historical snapshot, not a claim to use the latest Flask documentation. The Flask version running DocLens may differ from the version described by this corpus. Future answers must identify the corpus version.

`flask.json` records the exact Git commit, immutable source URLs, SHA-256 checksums, byte counts, and download timestamp. Its `reading_url` links are convenient human references to the maintained 3.1.x site; they are not the authoritative snapshot. Use `source_url` to verify exact content.

## Local files and reproduction

Original UTF-8 reStructuredText files are under `data/raw/flask/`. They preserve headings, Sphinx directives, references, and code examples; the implemented extraction preserves headings/code with documented limits. The license is metadata, not retrieval content.

From the project root:

```powershell
.\.venv\Scripts\python.exe scripts/download_corpus.py
```

The downloader reuses files with matching checksums. Missing or changed files are downloaded from the pinned commit and checked before saving. It uses Python's standard library and does not crawl the web.

Raw documents are ignored by Git. The manifest and downloader allow another developer to reproduce them.

## Attribution

Source: Pallets Flask, https://github.com/pallets/flask

License: BSD-3-Clause. The original copyright notice, terms, and disclaimer are retained in `data/raw/flask/LICENSE.txt`; reproduce them with redistributed copies. Every document's immutable upstream URL is recorded in the manifest.

## Inspect before processing

Open `data/raw/flask/docs__patterns__appfactories.rst`. Look for the document title, section headings, literal code blocks, and reference directives. The implemented splitter keeps code with source and heading metadata; see [passage extraction](../guides/passage-extraction.md).

This page describes collection provenance. Extraction, retrieval and local inference have since been implemented; see [current status](../implementation-status.md).

A publishable copy of the Flask licence is retained with the [design/source notices](../../design-kit/assets/Flask-LICENSE.txt), alongside the source excerpts preserved in evaluation reports.
