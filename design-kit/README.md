# DocLens design kit · Focus folio · 1.1.0

Open **index.html** for the interactive handbook and **prototype.html** for the workspace. Both are buildless and self-contained: no CDN, API key, model, package installation or internet is needed. Double-click either file, or from the project root run `python -m http.server 8765 --bind 127.0.0.1` and open `http://127.0.0.1:8765/design-kit/`.

The prototype is an authored fixture, not the connected Flask application. It does not submit questions, inspect live RAM, change configuration or load a model. External source links need internet. Clipboard access depends on browser permission and origin; failure has an explicit fallback. Actual API integration remains a separate development step.

## Package map

| Path | Purpose |
| --- | --- |
| `index.html` | Visual handbook, working component examples, theme toggle and modal |
| `prototype.html` | Workspace, collection, evaluation and read-only settings; all response states |
| `tokens/tokens.json` | Authoritative semantic values, both themes and foundation scales |
| `styles/` | Generated tokens, portable foundations/components and page layouts |
| `scripts/` | Theme preference and progressive browser interactions |
| `assets/brand/` | Original outlined wordmarks, marks, stacked/reversed lockups, tiny favicon and social source |
| `assets/fonts/` | Bundled Manrope/Newsreader variable fonts and SIL Open Font Licences |
| `assets/icons.svg` | Eight consistent reusable stroke symbols |
| `docs/` | Discovery, brand, foundations, component contracts, patterns, access, integration and audit |
| `previews/` | Curated browser screenshots, not substitutes for responsive HTML |
| `tools/` | Python standard-library token generator and contrast/link checker |

## Adoption order

Read `docs/discovery.md`, explore the prototype in both themes, then follow `docs/implementation.md`. Start with the question/answer/source journey. Preserve the API contract and source provenance. Add document management only when the backend supports it.

## Reproduce checks

From the project root: `python design-kit/tools/build_tokens.py`, then `python design-kit/tools/check.py`. These need only the Python standard library. Browser QA evidence and limits are recorded in `docs/audit.md`. Fonts and artwork are already built; fontTools/Brotli were authoring tools, not application dependencies.

This is an implementation-ready design reference, not evidence that the future interface or local generation is production-validated. Version 1.1.0, 6 December 2026.

## Documentation index

- [Discovery and reference review](docs/discovery.md)
- [Identity and asset rules](docs/brand.md)
- [Foundations and layout](docs/foundations.md)
- [Component contracts](docs/components.md)
- [User journeys and states](docs/patterns.md)
- [Content and voice](docs/content.md)
- [Accessibility](docs/accessibility.md)
- [Motion](docs/motion.md)
- [Data visualisation](docs/data-viz.md)
- [Flask integration](docs/implementation.md)
- [Governance](docs/governance.md)
- [Critical audit](docs/audit.md)

The frozen retrieval report and pinned corpus manifest are copied byte-for-byte into `fixtures/` for a portable handoff. They are provenance snapshots, not new evaluations. PNG icons and the social card accompany their vector masters.

## Refinement review

Start with [before / after](comparisons/index.html) and the [completion report](docs/completion-report.md). The [original audit](docs/original-audit.md), [AI slop research](docs/research/ai-slop.md), [quality framework](docs/quality-framework.md), [comparative study](docs/research/comparative.md), [decision log](docs/decision-log.md), [adversarial review](docs/devils-advocate.md) and [acceptance checklist](docs/qa-acceptance.md) explain the changes and their limits.

Original source/assets are preserved in `history/1.0.0-before-refinement.zip` with a SHA-256 sidecar; before captures and vectors remain under `comparisons/before/`. The original 1.0 distribution ZIP remains available in the project's dist directory. The backup intentionally excludes duplicated previews and unchanged font binaries.

Run `python design-kit/tools/build_brand.py` to rebuild approved SVG variants from analytic geometry. This retains the supplied outlined wordmark. Run `python design-kit/tools/build_tokens.py` after token changes; it also regenerates annotated breakpoint values. Re-export PNGs directly from SVG at the required pixel size with a transparent page background; inspect rather than smooth. See the brand guide and raster checks.

Current behaviour, layout and accessibility records use the `refinement-` prefix. Historical 1.0 machine records are labelled under `docs/history/`; their counts must not be presented as current coverage. Browser simulations are not independent human accessibility evidence. No backend integration or live generation is claimed.

Package a checked version with `python design-kit/tools/package_kit.py`. It regenerates the file-hash manifest, builds a versioned ZIP under the project dist folder, verifies every archived hash and CRC, and writes a SHA-256 sidecar. It never changes the application dependencies or loads a model.
