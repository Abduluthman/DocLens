# AI slop: evidence and implications for DocLens

Research reviewed 6 December 2026. This is a design-quality investigation, not an authorship detector. No user interviews or independent human panel were conducted for DocLens. Observations about this kit are explicitly distinguished from published research.

## What the term usefully describes

Merriam-Webster's account connects the term to low-quality AI-produced digital material made at scale. It describes a quality/incentive problem, not a specific font, palette or radius. [Merriam-Webster, Word of the Year 2025](https://www.merriam-webster.com/wordplay/word-of-the-year).

For this review, the operational definition is work produced without resolving the product's constraints, content, construction and behaviour. AI involvement is disclosed; it does not excuse defects. A human-made template can suffer the same weaknesses, while an AI-assisted implementation can be carefully resolved.

## Current original research

NN/g's November 2026 study compared generated interfaces using raw user comments with interfaces using researcher-synthesised findings and recommendations. Across two tasks, the latter met more scorecard criteria. This is evidence for deliberate synthesis before generation; it is not proof that a particular style or model produces universally better design. DocLens therefore begins with its actual scope, source contract and runtime constraints instead of an unconstrained visual brief. [Chan and Banawa, NN/g](https://www.nngroup.com/articles/raw-data-vs-synthesized-data/).

Contra Labs' November 2026 benchmark reports professional-designer preference evaluation across real-world-inspired briefs, supplemented by a critique rubric and a classifier of recurring output features. Its useful lesson here is to make critiques actionable and examine constraint satisfaction. The study and classifier are publisher-run; their rankings do not establish universal taste, product usability, or AI authorship of an individual page. DocLens does not import a detector score as a quality certificate. [Contra Labs, Frontier Design Benchmark](https://contralabs.com/research/frontier-design-benchmark).

Practitioner catalogues such as [Slop Patterns](https://sloppatterns.com/research) describe recurring design tells. We used these to formulate questions, not to adopt their commercial prevalence estimates or to blacklist common styles. Their evidence is separate from standards and from independently reproduced studies.

## Warning signs by discipline

| Area | Weak execution | Test used here |
| --- | --- | --- |
| Identity | interchangeable sparkle/brain; unsupported uniqueness claims | Can the symbol explain reading and inspecting a document? Is it distinguished by coherent execution and use? |
| Logo geometry | doubled edges, cap mismatches, tiny gaps, accidental overlap | Inspect SVG paths, joined contours, actual-size renders and backgrounds; keep source/master reproducible |
| Website/UI | repeated card grids regardless of task; effects competing with content | Ask/read/inspect must remain dominant; group only related content; remove tilt/glow with no communication role |
| System | tokens advertised but unused; inconsistent responsive boundaries | Generate real media conditions and bind repeated component values to semantic/foundation tokens |
| Type/colour | fashionable pairing without reading hierarchy; muted text too faint | Retain the display/UI distinction only because the reading task benefits; check actual text sizes and colour pairs |
| Icons | inconsistent handmade metaphors for familiar controls | Adopt a small pinned Lucide subset; keep custom geometry for brand assets |
| Illustration | generic synthetic people/abstract blobs unrelated to the task | No new illustration is needed; show real source metadata and authored, labelled examples |
| Content | slogans replacing information; invented confidence or readiness | Demonstrate pinned release, real corpus, authored example, evidence gap and operational failure distinctly |
| Interaction | picture of a control with no behaviour; hidden keyboard failures | Exercise keyboard tabs, dialogs, validation, notifications, navigation and cancellation |

Gradients, rounded surfaces, serif headings and shadows are not defects by themselves. The decision depends on purpose, hierarchy and execution. DocLens retains modest rounding for controls and a display serif for editorial hierarchy; it removes the angled specimen and atmospheric gradient because they do not explain the product. The social card uses identity and text, not a decorative floating lens.

## Relevance to graphics, content and systems

Low-quality generation is often structurally coherent at a glance yet locally wrong: a logo corner joins badly, a field's error is not associated with it, or a saved-setting label performs no save. These failures are more consequential than similarity to a popular palette. The framework therefore uses blocking technical/behavioural requirements and a separate, candid aesthetic review. No aggregate “anti-slop percentage” is claimed.

See [the quality framework](../quality-framework.md), [the original audit](../original-audit.md) and [the decision log](../decision-log.md) for how these findings changed this kit.
