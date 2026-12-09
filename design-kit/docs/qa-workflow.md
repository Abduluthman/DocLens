# Reproducing the visual review

Serve the project locally with `python -m http.server 8765 --bind 127.0.0.1`. Use an installed Playwright CLI, or `npx --package @playwright/cli playwright-cli`. This is an optional authoring tool, not an application dependency.

1. Open `http://127.0.0.1:8765/design-kit/`, take a snapshot, then use current element references for interactions.
2. Inspect both themes at 1440, 768, 390 and 320px. Check all four prototype views and long provenance disclosures for whole-page overflow.
3. Exercise question whitespace rejection, pending/cancel, all scenario options, citation-to-source focus, copy success/failure, tab arrow/Home/End keys and persistent theme selection.
4. Open the handbook dialog: Tab and Shift+Tab stay inside, Escape closes, focus returns. Check the two notification specimens and the validation form.
5. Use reduced-motion emulation, enlarge root text to 200%, and inspect focus and selected states. Capture screenshots under `output/playwright/design-kit/`; copy only selected reviewed images to `previews/`.
6. Run `python design-kit/tools/check.py` and syntax-check the three scripts. Run the existing application suite only when application inputs change or a regression concern justifies it.

The executed machine records are refinement-behavior.json, refinement-layout.json, refinement-axe.json, refinement-final-visual.json, raster-checks.json and contrast.json. Broader release checks and limits remain in audit.md. Browser code used for this bounded review is retained locally under ignored output/playwright/design-kit, rather than introducing a permanent frontend test framework.
