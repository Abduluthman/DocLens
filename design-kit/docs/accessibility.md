# Accessibility assessment and implementation contract · 1.1

Target: WCAG 2.2 AA for the eventual web application. This is a bounded design/prototype assessment, not a conformance declaration. WCAG 3.0 is still a Working Draft at review time. Normative criteria, informative APG patterns, practical recommendations and aesthetic preferences are tracked separately. [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [WCAG 3.0 draft](https://www.w3.org/TR/wcag-3.0/).

## Applicable requirements and evidence

| Area | Criterion / target | Implementation / evidence |
| --- | --- | --- |
| Text contrast | 1.4.3: normal 4.5:1; large 3:1, with exceptions | Generated exact-role contrast checks plus browser scan; logo exception is not applied to UI text |
| UI contrast | 1.4.11: relevant boundaries/states 3:1 | Strong control token, visible outline and selected-tab border; decorative dividers are not boundaries |
| Reflow | 1.4.10: 320 CSS px for vertical reading, subject to exceptions | Test each view at 320px; wide identity specimens scroll within labelled review panels |
| Text size | 1.4.4: enlarge text without losing information/function | Body corrected from fixed 16px to 1rem; inspect computed body size at 200%, plus overflow/control checks |
| Text spacing | 1.4.12: tolerate user overrides | Test 1.5 line height, 2em paragraph spacing, .12em letter and .16em word spacing |
| Keyboard / focus | 2.1.1, 2.4.7, 2.4.11 | Skip target, keyboard tabs, native dialog, citation focus, view heading and visible unobscured controls |
| Name / role / value | 4.1.2 | Native controls, visible labels, associated tabs/panels and field errors |
| Status | 4.1.3 | Polite persistent status region; do not announce every keystroke |
| Errors | 3.3.1 / 3.3.2 | Visible instructions and text error in the field's accessible description; preserve question |
| Targets | 2.5.8: 24×24 CSS px or permitted exception/spacing | 44px product target for main controls is a stronger practical choice, not the AA minimum |

Specific references: [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), [text contrast / logo exception](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow), [text spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html), [focus not obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html).

## Implemented interaction decisions

- Field descriptions include both hint and error ID. Colour is supplemented by text. Question fields retain invalid state until corrected; completion is separate from runtime readiness.
- Answer/evidence tabs follow the APG horizontal automatic-activation pattern with roving tabindex, arrows, Home/End and labelled panels. A new displayed answer resets the answer tab, avoiding a hidden answer after a prior evidence selection. [APG tabs](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/).
- The native modal has labelled content, Escape, bidirectional Tab containment and focus return. It is an informational dialog, not a forced recovery flow. [APG dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/).
- Explicit view navigation updates the document title and focuses the view heading. Citation activation focuses the literal source inspector; mobile keeps it in document flow. Cancel returns focus to the available submit control.
- Example notices have a visible dismissal control. On narrow screens they become part of normal flow so they cannot mask a full-width form control. They never expire before the user can read them.
- Forced-colour rules preserve boundaries, selected tabs and invalid fields. Reduced motion removes animation and smooth scroll; text still describes pending work. No result uses colour alone, and no tooltip is required to discover evidence.

## What the checks do not establish

Axe results are machine findings, not proof of complete accessibility. Incomplete contrast cases need manual inspection and exact-role calculations. Forced-colour emulation is not a real Windows High Contrast user session. Viewport reflow and root-text enlargement are not a claim of testing every browser's chrome zoom. Colour-vision simulation is an inspection aid, not evidence from users with those conditions.

No NVDA/JAWS/VoiceOver usability session, real touch-device test, independent disabled-user study, authenticated competitor audit or live model evaluation has been conducted here. These remain release checks. Human comprehension of source labels, error recovery and the logo must be tested with intended users. Exact executed results and unresolved limits are recorded in `qa-acceptance.md` and the generated QA JSON files.
