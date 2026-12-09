# Discovery and decisions

## Product truth

DocLens helps Python developers learn from a small pinned Flask documentation collection. Primary journey: ask a focused question → read a supported answer → inspect the source → continue learning. Secondary users include the developer evaluating retrieval and the maintainer diagnosing local runtime failures. Readers need a comprehensible answer; maintainers need provenance and honest status.

Reviewed the README, project metadata, implementation-status, Flask API, answer contract, frozen held-out report and corpus manifest. The running app has `/health` and `POST /api/ask`, but no browser workspace yet. Retrieval, service contracts and API are implemented. Live Qwen generation remains unverified because of the available-memory gate. The design kit adds no application routes or Python dependencies and changes no evaluation input.

The collection is Flask 3.1.2 pinned to `2c1b30d0503cfb064f1cb252e6614a06915a362a`: tutorial/layout, patterns/appfactories, blueprints, config and testing. There are 55 extracted passages, 97 semantic windows, and 30 labelled evaluation questions. These are scope limits, not broad Flask expertise.

## Review of the four prior kits

Reviewed HTML guides, READMEs, identity SVGs and archive inventories under `Downloads/Archives/Design Kits`. Review was source-based, not an interactive accessibility certification of those kits.

| Reference | Retained | Improved for DocLens |
| --- | --- | --- |
| DubaFlow | Explicit brand rationale; mark variants, tiny-size simplification, asset taxonomy | Add working application patterns, keyboard support and reduced motion; avoid very small operational labels |
| NIDEX | Editorial display/UI/data hierarchy; domain-specific evidence components | Implement real light/dark themes; bundle fonts; outline wordmarks rather than relying on live SVG text |
| OilShare | State specifications, responsive grid guidance, governance and handoff depth | Use Flask/native HTML instead of React assumptions; make the documented responsive behaviour executable |
| StatNG | One primary action per task, semantic restraint, path-based portable wordmarks | Test exact role pairs; its #16A34A with white normal text is about 3.3:1 and fails 4.5:1 |

DubaFlow's SVG suite advertises 71 assets; NIDEX includes favicon/PWA/social formats; OilShare includes logo/app/PNG exports; StatNG includes useful architecture/API/testing companion documents. DocLens chooses a compact, named asset suite, not a large set of redundant variants. No reference artwork or proprietary text was copied.

## Direction: Focus folio

The page-and-lens mark connects the product name to a concrete activity: reading with inspection. Citation brackets were explored and rejected as too editor-like. A book/lens concept was rejected for weaker tiny-size clarity. See `assets/brand/concepts.svg`.

Cobalt establishes a clear action hierarchy without repeating the green/gold institutional references. Amber marks source material and caution, always with labels. Newsreader gives headings an editorial voice; Manrope keeps controls legible. Code and identifiers retain the user's familiar system monospace. Self-hosted variable fonts keep the kit offline and avoid third-party font requests.

The interface is intentionally a reading workspace, not a chat feed: the bounded collection, question and source inspection matter more than personas, avatars or decorative chat bubbles. No fake model confidence, typing effect, latency or readiness indicator is shown.
