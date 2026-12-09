# Current design audit · 1.1.0

Reviewed 6 December 2026. The 1.0 audit is preserved inside the historical source archive; this page describes the refined kit.

Start with [the original disposition audit](original-audit.md), [research](research/ai-slop.md), [comparative review](research/comparative.md), [quality framework](quality-framework.md), [decision log](decision-log.md), [adversarial pass](devils-advocate.md) and [acceptance checklist](qa-acceptance.md).

## Executed design checks

- 28 behaviour assertions: keyboard tabs, source focus, associated validation, pending/cancel focus, cancellation on view changes, recovery states, real clipboard outcome, notice dismissal, modal focus and theme preferences.
- 67 layout/resize assertions: handbook, comparison sheet and four prototype views, both themes, 320/390/768/1024/1440px. Both reading pages tolerate 200% root sizing with an actual 32px computed body, and user text-spacing overrides at 390px. Local scroll in oversized identity specimens is intentional.
- 17 Axe scans, version 4.14.1: no violations in configured WCAG A/AA-related tags. Eight contexts have an incomplete select-field contrast check because of the drawn chevron. Stable field colours and semantic contrast calculations resolve the manual review; raw results are retained.
- 54 exact colour pairs: text, hover/active actions, tinted source/status fields, control/focus boundaries and chart marks meet their specified thresholds. Logotypes are not incorrectly treated as normal UI text.
- Visual review: before/after symbol, actual-size light/dark/neutral/brand matrix, nine requested PNG dimensions, large 512/1024px assets, desktop/mobile screens, forced-colour rendering and colour-vision simulations.
- Final targeted fixes: a numerically contained but awkwardly wrapped mobile heading, a remotely positioned compact notice, and a forced-colour logo selector conflict were corrected and rechecked. Transition completion is observed before recording exact colours.

## Verification boundaries

The review used Microsoft Edge through Playwright CLI. Local files were routed directly to the browser under a test origin after the temporary loopback preview proved unreliable; all served content came from the repository. The browser route is a QA transport only and is not shipped as application infrastructure.

No model/API inference occurred. Public reference pages were inspected without sign-in or external changes. No human panel, user preference study or full WCAG certification is claimed. Pending release checks are explicit in accessibility.md and qa-acceptance.md.

## Final application and asset verification

The current application suite passed **115 tests**; all **20 frozen retrieval files** verified unchanged. No inference was requested. All 15 delivered PNGs have their intended dimensions; non-social icon exports retain transparent outside corners. Production SVG regeneration is deterministic. The expanded checker validates three HTML documents, 27 SVG assets, local links/anchors, CSS variables, UTF-8 and 54 contrast pairs. See `application-regression.json` and `raster-checks.json`.
