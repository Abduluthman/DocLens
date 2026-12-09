# DocLens identity and logo usage · 1.1

The identity remains **Focus folio**: reading a document with inspectable evidence. Personality: precise, curious and candid. The mark does not claim the model is correct; source inspection is an action, not a seal of certification.

## Construction and root cause

Original defects are documented in `original-audit.md`. The refined 64-unit symbol has a 14-unit tile radius and a consistent 4-unit visual weight. The page is a continuous, rounded contour with one chamfer. The optic has a 12-unit outer radius, an 8-unit inner radius and a rounded handle merged into the outer contour. No circle/handle seam, duplicated page edge or pinched fold is needed.

Production SVGs use filled contours and exact circular arcs. Editable SVGs retain the page's 4-unit centreline with round joins/caps, and the analytic optic silhouette. `tools/build_brand.py` reproduces them using Python stdlib; it retains the existing outlined Manrope wordmark instead of tracing a raster or inventing glyphs. Small raster differences across browser engines/device ratios are normal; source geometry must remain clean regardless.

## Variants and practical use

| Asset | Role / background | Minimum |
| --- | --- | --- |
| mark-primary.svg | Cobalt tile with white symbol; app identity | 32 CSS px |
| favicon.svg / mark-small.svg | Dedicated 16-unit optical master; tiny tab/icon | 16–24px; never enlarge for primary identity |
| mark-mono-dark.svg | Transparent ink contours, light field | 32px |
| mark-mono-light.svg | Transparent white contours, dark or branded field | 32px |
| lockup-primary.svg / wordmark-primary.svg | Ink wordmark with primary mark / standalone name | Horizontal lockup 150px; wordmark 110px |
| lockup-reversed.svg / wordmark-reversed.svg | White wordmark, dark field | Same sizes |
| lockup-stacked.svg / lockup-stacked-reversed.svg | Vertical arrangements, constrained square use | 120px width |
| app-icon-* / apple-touch-icon.png | Exact-size raster deliverables derived from vector | Use matching export; preserve safe area |
| social-card.png / og-card.svg | 1200×630 share image; SVG is editable source | Raster export freezes system/Georgia text appearance |

Clearspace: at least ¼ mark width around the tile or symbol; same space around the lockup's complete bounds. Keep wordmark/mark proportions and the 16-unit lockup gap. The silhouette is intentionally about one unit right/down of mathematical centre because the lens extends diagonally. Judge optical balance at actual size, not by forcing every path to a symmetric bounding box.

Use the 16-unit small master at 16 and 24px. Keep it separate from the full mark: scaling down the 64-unit SVG is not equivalent. Deliverable sizes include 16, 24, 32, 48, 64, 128, 256, 512 and 1024px. The comparison sheet also tests light, dark, neutral and cobalt backgrounds at actual display sizes. A favicon cannot communicate all the larger symbol's detail; recognition and clear separation take priority.

Do not stretch, rotate, add blur/glow, change contour thickness, crop the lens, or recolour the symbol with success/error meaning. Do not place the ink wordmark directly on a dark surface. Do not use a screenshot as the master. `comparisons/before/` and the historical ZIP are evidence, not approved new variants. `concepts.svg` records the original concept exploration, not the current production artwork.

## Colour, type and inclusive use

Identity cobalt is #234DE1; ink is #19263B; white is #FFFFFF. Interactive dark-theme brand text uses a lighter semantic colour and does not force the logo tile to change. Logotypes are exempt from WCAG's text-contrast criterion, but practical visibility still matters. UI text, source labels and controls remain subject to their own requirements. [W3C contrast explanation](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).

Manrope remains the interface typeface, Newsreader the editorial display face, and system mono the identifier face. The outlined logo is independent of installed fonts. Font binaries and OFL notices remain bundled. SVG editability does not require a particular commercial tool; common vector editors can change paths and colours.

Original DocLens geometry is supplied for this project, but the page/lens metaphor is common. No trademark clearance or global uniqueness has been established. Logo recognition should be evaluated with actual intended users before making brand-performance claims.

## Standard interface icons

Use the pinned **Lucide** subset under `assets/icons/`: 24×24 viewBox, 2-unit rounded strokes, familiar meanings. Licence and source/blob hashes are included; `assets/icons.svg` preserves the original eight symbol IDs. The custom brand mark is not a template for UI icons. Decorative icons get empty alt / aria-hidden; icon-only controls need a name; unfamiliar actions need visible text. External SVG sprites can be restricted on file origins: use supplied individual SVGs or inline approved symbols when necessary. [Lucide design language](https://lucide.dev/contribute/icons/design-principles).
