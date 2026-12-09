# Foundations

`tokens/tokens.json` is the canonical source; `styles/tokens.css` is generated. Repeated component spacing/borders/sizing use those variables; annotated CSS media conditions are regenerated from breakpoint tokens because CSS variables do not substitute into media-query conditions. Semantic names describe roles, not colours: surface, raised, ink, muted, brand, on-brand, source, success and danger. Paired backgrounds are mandatory for semantic text. A surface divider may be subtle; a control boundary must use `control`. Disabled opacity applies only to inactive controls, not explanatory text.

## Typography and layout

| Role | Typeface | Size / line height | Weight |
| --- | --- | --- | --- |
| Display | Newsreader | clamp(48px, 6vw, 88px) / 1.06 | 500 |
| Section | Newsreader | clamp(32px, 4vw, 56px) / 1.06 | 500 |
| Body | Manrope | 1rem (16px default) / 1.65 | 400 |
| Answer | Manrope | 17px / 1.8 | 400 |
| Control label | Manrope | 14px / inherited | 650 |
| Secondary metadata | Manrope | 13px / inherited | 400 |
| Identifiers | Consolas / Cascadia Code / monospace | 13–14px / 1.65 | 400 |

No essential meaning relies on font loading. Newsreader falls back to Georgia, Manrope to system-ui. Reading width max 68ch; preserve paragraphs and wrap long identifiers. Do not truncate a question or evidence passage without an explicit expand control.

Foundation rhythm: 4, 8, 12, 16, 24, 32, 48, 64, 96px. Grids use 12 desktop / 8 tablet / 4 mobile conceptual columns, with 24/24/16px gutters. App navigation is 210px on desktop, horizontal below 900px; evidence stacks below 1250px. Supporting cards become a single column below 900px. Handbook navigation collapses below 700px. These are content-driven breakpoints, not device detection.

Radius: 6px small, 12px medium, 20px large; 8px control radius is a component override. Elevation: base borders, optional low presentation shadow, modal backdrop. No shadow is needed on every card. Layers: normal flow 0, notification 20, skip link 100; native modal uses the browser top layer. Border widths: 1px structure, 2px selected tab, 3px status accent/focus.

Theme changes preserve role semantics. User selection persists locally where storage is allowed; otherwise it applies for the page only. Initial theme follows the system. OS changes are followed while no valid explicit selection is stored.

## Role reference · 1.1

| Role | Light | Dark | Intended use |
| --- | --- | --- | --- |
| `bg` | #F5F7FB | #101827 | Reading canvas |
| `surface` | #FFFFFF | #182438 | Cards and fields |
| `raised` | #EDF1FF | #24344D | Selected/supporting surfaces |
| `ink` | #19263B | #EFF3FB | Primary text |
| `muted` | #596980 | #B2BED0 | Readable metadata |
| `line` | #DDE3EE | #35445B | Decorative separation |
| `control` | #7D8BA0 | #7D8EA8 | Required control boundary |
| `brand` | #234DE1 | #ADC0FF | Interactive action/link |
| `brand-hover` | #1535AA | #D1DBFF | Action hover |
| `brand-active` | #102B91 | #91AAFA | Action pressed |
| `on-brand` | #FFFFFF | #101827 | Text on action fill |
| `source` | #7C4C00 | #FFD893 | Source and caution labels; always named |
| `source-bg` | #FFF4D9 | #3C2D18 | Source excerpts and caution field |
| `success` | #146044 | #9AE0BA | Success label |
| `success-bg` | #E7F5EE | #14392B | Success field |
| `danger` | #A92332 | #FFB8B3 | Error label and invalid fields |
| `danger-bg` | #FFF0F1 | #422326 | Error field |
| `focus` | #234DE1 | #ADC0FF | Keyboard focus outline |
| `chart-teal` | #007B70 | #74D4C3 | Named MiniLM chart series |
| `chart-ochre` | #A55A00 | #FFCD7D | Named Hybrid chart series |
| `backdrop` | #081225AA | #000000B3 | Modal scrim; alpha, not a text pair |

No second brand hue is added without a product need. Amber remains a labelled source/caution accent, not a correctness signal. `breakpoint.*` is the authoritative media-condition source; legacy `layout.tablet` and `layout.desktop` values are reference sizes, not executable breakpoint settings. Brand glyph geometry is controlled by its SVG builder rather than UI radius tokens.
