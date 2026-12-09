# Browser workspace: from design kit to Flask

Implemented 7 December 2026. The workspace is an actual browser client of `POST /api/ask`, not the design prototype. Loading a page does not load the model. Submitting a question uses the configured answer service and its existing readiness checks.

## Run it locally

From the DocLens project directory, run these in **two separate PowerShell terminals**. Keep both terminals running while asking questions.

Terminal 1 starts the verified project-local Ollama runtime, using the installed model store and cloud-disabled configuration:

```powershell
.\.venv\Scripts\python.exe scripts/serve_ollama.py
```

Terminal 2 starts the web application:

```powershell
.\.venv\Scripts\python.exe -m flask --app doclens.web:create_app run --host 127.0.0.1 --port 5000
```

If the runtime is already listening, use that verified instance instead of starting a second copy. To check readiness without inference while the runtime stays running:

```powershell
.\.venv\Scripts\python.exe scripts/check_local_generation.py
```

`scripts/local_runtime.py check` is a different, temporary workflow: it starts an owned runtime for the check and stops it when the command finishes. It does not leave a runtime running for Flask. Starting the server or checking its identity does not load the language model; a submitted question can request inference after the memory guard passes.

Open `http://127.0.0.1:5000/`. The collection is at `/collection`. This remains a local development server, not a production deployment. The Ollama runtime, retrieval files and sufficient RAM are still needed for an actual answer; operational problems are shown in the workspace. Do not treat the page or `/health` as a generation-readiness check.

## Why the implementation is structured this way

**Jinja owns the page shell.** `web/pages.py` renders shared `base.html`, then the workspace or collection template. The collection page reads the pinned manifest rather than repeating five illustrative file names. Jinja escapes manifest text, and source addresses are restricted to credential-free HTTPS. Missing metadata produces an explanatory page rather than loading the model or showing invented collection information.

**The existing API owns question processing.** A new `pages` blueprint is separate from the JSON API blueprint. The factory registers both and keeps the existing lazy answer-service slot. No route loads a generator during import. The HTTP contract, resource guard and process-local single-request lock remain in the existing service boundary.

**The browser owns request state and presentation.** `workspace.js` moves through idle, pending, answered, insufficient evidence or an operational error. It submits exactly `{question}` to a server-generated endpoint URL, so a mounted application can keep its URL prefix. It preserves input, disables duplicate requests, clears stale answers/sources, and associates the displayed response with its submitted question. No conversation or retriever setting is sent.

**Validation happens before rendering.** `answer-contract.mjs` checks response shape, source IDs, citation-to-passage identity and matching source addresses. An answered response needs a nonempty answer and supplied citations. Every string is rendered with textContent; model Markdown/HTML is displayed literally. Unsafe source URLs are withheld, while literal evidence remains inspectable. Validation checks source identity, not semantic support of the answer.

**Evidence has two meanings.** Citation buttons include only references actually returned by the service. The evidence tab includes all returned context, with “Cited” versus “Retrieved” labels. Selecting a passage updates the source inspector and moves focus to it. The inspector shows the exact passage, release, passage ID and original address; no line range, document ID or excerpt highlight is invented when the API does not supply one.

**Stopping a wait is not cancelling generation.** AbortController ends the browser fetch. It does not release the server's model lock or guarantee termination in Ollama. The UI says “Stop waiting”, keeps the question, and explains that the server may continue. A subsequent question can correctly receive `service_busy`. The browser wait limit is four minutes, longer than the current 180-second runtime timeout, allowing setup overhead. There is no automatic retry loop.

## Design adoption and packaging

The app consumes the approved 1.1 brand, fonts, semantic tokens and layout primitives. `scripts/sync_design_assets.py` copies only the runtime subset from `design-kit/` into `web/static/design/`. Application behaviour and overrides stay outside that copied folder. Run the sync script after an approved design change, then review the actual application; do not edit copied files as a competing design source.

No frontend framework or build step was introduced. Browser JavaScript modules load directly from Flask. Node is used only for optional client-contract verification. `MANIFEST.in` includes nested CSS, scripts, module files, SVGs, fonts and OFL notices in the Python wheel. The original pyproject.toml bytes are preserved because they belong to the retrieval freeze; the new manifest uses setuptools’ package-data inclusion rather than changing that experiment input. A wheel built from a clean staging copy has its inventory checked, but this does not replace a future clean-machine install. A relocated installation still needs the existing `DOCLENS_PROJECT_ROOT` configuration pointing to retrieval/configuration files.

## What was verified

- 119 Python tests passed, including lazy GET pages, static files/module MIME type, mounted endpoint URLs, real manifest rendering, missing setup, escaping and unsafe metadata addresses.
- Six Node client-contract tests passed, covering mismatched or duplicate citations, malformed responses, unsafe URLs and literal markup.
- 48 browser assertions passed against real Flask HTTP requests with a controlled injected answer service. These cover answers, all retrieved evidence, source focus, validation, runtime failures, evidence gaps, malformed transport, hostile strings, duplicate prevention, stopping a wait and the actual server-busy response while work continues.
- Workspace and collection reflow were checked at 320, 390, 768 and 1440px in both themes. Automated accessibility scans covered the empty and answered workspace; exact results are recorded in [the browser verification record](../verification/workspace-browser-checks.json).
- Nested runtime files were verified in the built wheel. All 20 frozen retrieval inputs remain unchanged.

Run the checks without a model:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --test tests/browser/answer-contract.test.mjs
```

Node is optional development tooling for these client checks; it is not required to run Flask.

The controlled service exists only in an ignored local QA harness, using the factory's established injection seam. There is no fake-answer mode, scenario selector or testing endpoint in production routes. Clipboard success/denial was injected inside the isolated browser document, leaving the system clipboard untouched. Network/HTML failures were browser fault injections; normal/error business flows used the real HTTP endpoint.

These checks validate browser/API integration, not local-model answer quality or full accessibility conformance. Real HTTP-to-model inference was subsequently exercised on 9 December 2026; [answer quality acceptance failed](../experiments/generation/initial-live-review.md). A complete real browser-to-model walkthrough, NVDA/VoiceOver, real-device touch, other browser engines and release deployment checks remain pending. Browser artifacts stay under ignored `output/playwright/workspace/`; the concise verification record is retained under docs/verification.

## Next stage and why

The [initial live API-to-model review](../experiments/generation/initial-live-review.md) is complete and failed the reliability gate. Next, improve and compare generation behavior under unchanged retrieval/resource settings, with fresh cases and source review. A working client does not establish grounded answers. Complete a real browser-to-model walkthrough, human accessibility and clean-install checks before preparing a portfolio release.
