# Comparative product and system review

Reviewed 6 December 2026. Method: public official documentation; public 1440px browser captures of AnythingLLM, Obsidian and Khoj; measured public-page font declarations. No signed-in product sessions, competitive accessibility certification or user studies were performed. Initial public captures can precede animated media loading; empty animation frames are not diagnosed as product defects. Sources and public-page metadata are recorded in `public-observations.json`.

## Comparable products

| Reference | Verified or observed approach | Lesson / limit for DocLens |
| --- | --- | --- |
| [Gemini Notebook, formerly NotebookLM](https://support.google.com/gemininotebook/answer/16179559?hl=en) | Official chat guide describes citations that can be selected to navigate to a quote in context and source selection for questions. It distinguishes unavailable source-based answers. | Keep one-action citation inspection; expose source identity. Avoid hover-only dependence. This is a workflow reference, not an inspection of the authenticated UI or a claim that citations guarantee correctness. |
| [AnythingLLM](https://anythingllm.com/) | Public identity uses a compact linear mark and sans-serif wordmark. Captured page declares Jakarta UI and Clash Display headings; muted blue-gray surfaces and dark action contrast establish hierarchy. | Typeface hierarchy can support an on-device product without spectacle. These are public-page observations, not an official product token specification. |
| [AnythingLLM customisation](https://docs.anythingllm.com/features/customization) | Official guidance separates personal theme/palette choices from instance branding and describes whole-app colour previews. | Theme coverage must include source panes, settings and failure states. DocLens keeps a controlled two-theme system instead of adding a premature palette editor. |
| [Obsidian](https://obsidian.md/) | Observed violet faceted symbol, dark neutral interface demonstration, system-sans typography, linked reading panes and a visible mobile representation. Its public help describes contextual backlinks and optional inline placement. [Backlink guide](https://obsidian.md/help/plugins/backlinks). | Preserve a readable document with supporting context beside or below it. The faceted identity shows that gradients can have a coherent brand role. Do not import graph views, a plugin hierarchy or Obsidian's purple identity into this focused assistant. |
| [Khoj](https://docs.khoj.dev/) | Public docs pair a small illustrated identifier with Source Sans 3, conventional section navigation and a chat demonstration. Official overview describes file search, source-based conversation, several clients and self-hosting. | Explain source scope and local operation clearly. Do not adopt its much broader assistant feature set or infer that complex navigation is necessary for DocLens. |

## Systems and standards

- **[WCAG 2.2](https://www.w3.org/TR/WCAG22/):** the normative AA target for this web implementation. **[WCAG 3.0](https://www.w3.org/TR/wcag-3.0/)** remains a Working Draft at review time; it is not substituted as a conformance standard.
- **[WAI-ARIA tabs](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/)** and **[modal dialogs](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/):** behavioural guidance for the two custom interaction patterns. Prefer native elements; use correct roles, state, focus and keyboard behaviour.
- **[GOV.UK error message](https://design-system.service.gov.uk/components/error-message/):** useful guidance for a nearby, descriptive error associated with its field. Adopt the error principle, not government branding or a multi-field error summary for a one-question form.
- **[Lucide design language](https://lucide.dev/contribute/icons/design-principles):** consistent standard icon geometry and familiar symbols. Adopt the licensed eight-icon subset rather than maintaining a custom settings metaphor.
- **[NN/g usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/):** a heuristic lens for visible status, recovery, consistency and reduced irrelevant information; recommendations rather than testable conformance criteria.

Apple HIG, Material, Fluent and Carbon were considered as possible platform/system references, but the current deliverable is a Flask web interface, not a native OS application. Adding multiple visual grammars would not improve it. W3C, GOV.UK's error guidance and a consistent icon subset cover the concrete changes made here. Carbon pages could not be retrieved reliably during this review and are not presented as studied evidence.

## Meaningful differentiation

DocLens's defensible distinction is an inspectable, version-pinned documentation workflow with explicit local-runtime limits. Cobalt versus purple or green is a secondary identity choice, not a competitive moat. The document/optic metaphor is relevant but common; no trademark uniqueness or global originality claim is made. The reading hierarchy, source provenance and truthful state vocabulary do more work than additional logo complexity.
