# Component contracts

All shared styles are in `styles/base.css`; page composition belongs in kit/prototype CSS. Use real button, input, select, table, details and dialog elements before creating custom widgets. The table below is the implementation contract.

| Component | Anatomy / states | Interaction and access |
| --- | --- | --- |
| Button | label, optional icon; primary/secondary/danger; default, hover, active, focus, disabled, loading | 44px minimum height; native Enter/Space; one primary action per task; disabled while busy, visible loading text |
| Question field | visible label, textarea, help, error; empty, filled, focus, invalid, busy | max 1,000 chars, non-whitespace; preserve input on error; aria-describedby includes hint and inline error; aria-invalid; no silent submission on Enter |
| Select | label, value, inset chevron; default, focus, disabled | native keyboard navigation; never replace with a decorative pseudo-menu |
| Card | heading, body, optional footer | group related content; whole-card links only if no nested controls; borders aren't focus indicators |
| Navigation | named nav, labelled controls; current, hover, focus | aria-current=page on exactly one view; explicit navigation focuses the updated view heading; no invented routes |
| Tabs | tablist, tab, associated panel; selected, focus | Left/Right and Home/End move/activate; only selected tab in the tab-list Tab order; displayed panel is focusable; aria-controls/labelledby; hidden inactive panel |
| Dialog | title, explanation, close | native showModal, Escape, focus containment and return; no outside-click dismissal for destructive decisions; kit example is informational |
| Disclosure | summary, details | native Enter/Space; preserve visible focus; source provenance is supplementary |
| Notice | severity label, explanation, recovery | role=status for asynchronous updates; text with colour; persistent and dismissible; compact notices sit near their initiating controls |
| Badge | concise text, optional icon | informational spans, not controls; citation uses a real button; no all-green implication of correctness |
| Table | caption, column/row headers, body | scope attributes; horizontal overflow container only when necessary; never encode values in colour alone |
| Copy action | verb label, success/failure feedback | report success only after clipboard resolves; keep manual-select fallback; copy answer text, not rendered markup |
| Empty state | plain heading, scope explanation, next action | useful before first question; no invented past conversation or generic illustration dependency |
| Citation | S identifier and source title | moves focus to source inspector; never a tooltip-only passage; original opens a new tab with noopener |
| Source inspector | title, literal passage, release, lines, provenance, original link | wrap identifiers; mark the relevant span conservatively; do not hide contrary context |

Use error status and a text recovery instruction for unavailable runtime, memory, busy, timeout, context limit and malformed model output. Insufficient evidence is a successful service outcome with no answer; it must not look like a network failure. Do not show stale evidence alongside an error. The prototype hides the answer/source together when switching scenarios.

Production service states add a pending label during the actual HTTP request. Do not pretend to know whether retrieval or generation is active unless the backend emits those phases. No streaming API currently exists. Cancellation requires separate backend design.
