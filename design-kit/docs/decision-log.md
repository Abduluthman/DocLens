# Decision log · 1.1.0

| Decision | Why | How / simpler alternative considered |
| --- | --- | --- |
| Preserve Focus folio | Scope and positioning remain appropriate | Refine geometry instead of renaming the product or creating a new visual identity |
| Expand page contour; unite ring/handle | Removes actual overlap and cap defects | Analytic SVG arcs and one outer silhouette; no raster tracing or smoothing |
| 16-unit small master below 32px | Full-size details crowd small favicons | Simplified pixel-grid bracket and optical weight; keep full mark at ≥32px |
| Transparent mono marks | Useful in single-colour reproduction | Ink/white contours without a redundant coloured tile |
| Retain font outlines and palette | Existing identity works when consistently applied | Use the same outlined lockup in the handbook and prototype; avoid unneeded font downloads or colour churn |
| Remove presentation effects | Reader attention belongs to content and evidence | Flat semantic surfaces; shadow remains only for an actual overlay |
| Lucide subset | Familiar controls should not need new metaphors | Eight existing public identifiers, pinned source revision and licence; no runtime dependency |
| 1rem body and canonical dimensions | User sizing and token source must work in practice | Repeated spacing/borders/components use generated properties; annotated media conditions are regenerated because var() cannot set CSS media breakpoints |
| Associate error IDs | Invalid text must be available when returning to the question | aria-describedby includes the error; visible red boundary plus text, never colour alone |
| Dismissible notice | Persistent content should remain controllable | Visible labelled dismissal; preserve triggering context, avoid timed disappearance |
| Navigation focus + coherent cancellation | Keyboard readers need context after view changes | Update title, focus heading after explicit navigation, cancel demo timer and reset hidden transient state |
| Retain authored fixture | Real generation remains unverified | No new model requests, no fabricated evaluation and no new backend features |

These are reversible design refinements. The backup and before/after sheet preserve reviewability. Brand familiarity, user comprehension and legal distinctiveness require independent work beyond this technical review.
