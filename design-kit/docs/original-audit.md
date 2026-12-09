# Original 1.0 audit and disposition

Baseline preserved in `history/1.0.0-before-refinement.zip`, its SHA-256 sidecar, original artwork under `comparisons/before/`, and the existing 1.0 distribution archive. The backup excludes duplicated preview screenshots and unchanged bundled font binaries; original editable source, asset variants, token source, scripts and documentation are included.

| Element | Disposition | Evidence / reason |
| --- | --- | --- |
| Document + inspection concept | Retain | Matches the name and source-reading journey; complexity, not the concept, was the defect |
| Primary symbol geometry | Redesign within existing identity | Original path repeats the left edge and uses separate top/fold segments; white strokes create a visible protrusion and uneven folded corner. Circle/handle use different weights and have an unresolved junction |
| Tiny favicon | Replace with optical master | A scaled full page/fold becomes crowded at 16px; simpler grid-aligned bracket and heavier optic retain legibility |
| Manrope outlined wordmark | Retain / standardise use | Actual curves are valid font outlines, not a low-resolution trace. Navigation used different live text weight/tracking; now uses the same outline lockup |
| Cobalt / ink / semantic palette | Retain / extend | Existing inspected pairs pass; fill active, chart and backdrop roles rather than selecting a new fashionable hue |
| Newsreader + Manrope | Retain | Distinguishes editorial headings from controls. Bundled licences and offline fallbacks already exist |
| Body sizing | Refine | Fixed 16px ignored root-size changes. Use 1rem; re-test actual computed body size rather than counting only a root override |
| Gradient / angled specimen / presentation shadow | Remove | No source, hierarchy or status function; unnecessary imitation risk in a reference kit |
| Bordered surfaces | Retain | Useful grouping; do not place every text fragment in a card or add a radius variant without need |
| Custom UI icons | Replace | Existing settings symbol resembles spokes more than a familiar gear. Standard Lucide subset improves consistency and maintenance |
| Tabs and native dialog | Retain / test more deeply | Roving tab state and native modal are appropriate. Check new-response panel reset, panel focus, Escape, Shift+Tab and focus return |
| Validation | Refine | Error was not part of the question's accessible description; add the association and visible error text |
| Toast | Refine | Persistent overlay lacked dismissal and could obstruct later content. Add a labelled dismissal and keyboard focus handling; test obscured focus |
| Pending demo on navigation | Refine | Timer could complete after leaving the view. Cancel the demo when changing views and restore a coherent workspace state |
| Token source | Refine | Names existed for many values while CSS repeated literals. Add missing sizing/border/opacity/elevation/state roles; generate real breakpoint conditions |
| Theme handling | Refine | Stored arbitrary strings could select undefined themes; OS changes were not tracked without a saved preference. Validate stored values and follow OS changes when appropriate |
| Provenance and honest examples | Retain | Actual pinned source, separate operational errors and explicit example labels are strong product-specific decisions |
| Release claims | Refine | The prior bounded checks were useful but did not establish conformance or production runtime validation. Keep exact scopes and pending human checks visible |

## Root-cause analysis of the rough edges

The inspected 512px PNG reproduced the SVG's irregular page joins; increasing resolution did not remove them. It is lossless PNG, so lossy compression is not the cause. Source paths are simple analytic shapes, not dense automatic tracing; excessive anchors and irregular Bézier fitting are not the primary cause. Duplicate segments, stroke joins/caps and unresolved intersections are verified source defects.

At small sizes, fractional CSS pixels and browser anti-aliasing add a separate raster effect. SVG cannot promise a perfectly identical pixel edge at every device ratio. The remedy is clean source geometry plus an optical small variant and exact-size exports, not blur, aggressive sharpening, artificial upscaling or disabling normal anti-aliasing. Browser/device differences remain a release consideration.

The new production symbol uses filled page and optic contours. The circular arcs and handle form one outer silhouette with one inner hole; a stroked page master is included for editing. The wordmark is retained because its curves were not defective. [Visual comparison](../comparisons/index.html).
