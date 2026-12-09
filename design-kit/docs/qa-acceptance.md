# Acceptance checklist · 1.1

Status meanings: **met** means the stated bounded check was executed successfully; **qualified** means a design judgment or simulation supports the decision but stronger evidence remains needed; **pending** is not a pass. Machine records are adjacent JSON files. This is a design/prototype acceptance record, not a certificate for the future connected application.

| Area | Acceptance criterion | Status / evidence |
| --- | --- | --- |
| Original preservation | Original source/assets remain recoverable | Met: historical ZIP and SHA-256; before artwork and captures |
| Logo construction | No doubled page edge or unresolved optic seam | Met in inspected SVGs and actual-size renders; analytic builder and editable masters |
| Scaling | Render 16/24/32/48/64/128/256/512/1024px; inspect backgrounds | Met: nine PNG dimensions, comparison matrix, SVG variants; subjective recognition remains qualified |
| Brand relevance | Identity relates to reading and source inspection | Qualified: reasoned product fit; no user recognition or trademark-clearance study |
| Originality | No competitor artwork copied; no unsubstantiated uniqueness claim | Qualified: original geometry, documented comparisons and licensed icon subset; global uniqueness unverified |
| Typography | Hierarchy, fallbacks, licences and user sizing work | Met in inspected pages: self-hosted faces, outlined wordmark, 1rem body and computed 32px at 200% |
| Colour | Intended normal/hover/active and boundary roles meet thresholds | Met: 54 generated colour pairs, including chart marks, active buttons and raised fields |
| Iconography | Consistent familiar symbols and attributable sources | Met: eight Lucide icons, upstream revision/blob hashes and licence |
| Components | Relevant controls and all response states remain operable | Met: 28 behaviour assertions, plus targeted final fixes |
| Reflow | No whole-page overflow across relevant widths/themes/views | Met: 67 layout/resize/spacing assertions, with local scroll allowed for deliberately oversized logo specimens |
| Automated access | No detected violations in the configured scan scope | Met: 17 Axe scans; incomplete chevron-field cases retained and reviewed, not suppressed |
| Keyboard / focus | Modal, tabs, citations, recovery and navigation work | Met in scripted keyboard checks; actual screen-reader usability pending |
| Forced colours | System-role CSS preserves visible surfaces and logo | Qualified: browser emulation and visual inspection; real Windows High Contrast session pending |
| Colour-vision differences | Meaning does not depend on hue alone | Qualified: four browser simulations and labelled metrics; not a user study |
| Intentionality | Effects and complexity have a defensible product purpose | Met in heuristic review: unnecessary tilt/glow removed; card grouping and reading typography retained |
| Maintainability | Tokens, assets, licences, source builders and upgrade rules supplied | Met: reproducible SVG/token builders; complete guide and version backup |
| Application safety | Backend and frozen experiment remain unchanged | Verified separately by current application tests and freeze record; no inference requested |
| Implementation release | Connected Flask UI and live answer quality validated | Pending; deliberately outside this visual-refinement task |
| Inclusive human evaluation | NVDA/JAWS/VoiceOver, real touch devices and disabled users | Pending; do not claim full accessibility compliance |

## Automated contrast incompletes

Axe reported no violations but could not determine the background of `#sample-select` and `#scenario`, because their inset chevrons use CSS gradients. The gradients draw only the small chevron at the far right; the text lies on the solid semantic surface. Observed stable colours: light text #19263B on #FFFFFF, border #7D8BA0; dark text #EFF3FB on #182438, border #7D8EA8. These exact text/control pairs are included in the 54-pair report. The chevron uses the text colour. Raw incomplete findings remain in `refinement-axe.json`.

## Records and limits

`refinement-behavior.json`, `refinement-layout.json`, `refinement-axe.json`, `refinement-final-visual.json`, `refinement-visual.json`, `contrast.json`, and `raster-checks.json` record execution. The four vision simulations are protanopia, deuteranopia, tritanopia and achromatopsia; they are rendered inspection aids, not mathematical or human conformance proofs. Real browser chrome zoom and other browser engines are not represented by root text-size or viewport tests.
