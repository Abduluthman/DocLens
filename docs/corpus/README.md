# Starter documentation collection

## Selection

Five official Flask documentation source files from release **3.1.2**: project layout, application factories, blueprints, configuration, and testing. These topics match our starter application and give us questions whose answers we can inspect manually.

This is a deliberately bounded historical snapshot, not a claim to use the latest Flask documentation. The Flask version running DocLens may differ from the version described by this corpus. Future answers must identify the corpus version.

`flask.json` records the exact Git commit, immutable source URLs, SHA-256 checksums, byte counts, and download timestamp. Its `reading_url` links are convenient human references to the maintained 3.1.x site; they are not the authoritative snapshot. Use `source_url` to verify exact content.

## Local files and reproduction

Original UTF-8 reStructuredText files are under `data/raw/flask/`. They preserve headings, Sphinx directives, references, and code examples; parsing these structures is a later step. The license is metadata, not retrieval content.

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

Open `data/raw/flask/docs__patterns__appfactories.rst`. Look for the document title, section headings, literal code blocks, and reference directives. A future passage splitter must keep code together and attach the source document and heading to each passage.

At this stage, nothing has been embedded or indexed and no model is called.
