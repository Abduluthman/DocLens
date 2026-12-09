# Flask adoption guide

## Why this architecture

The application already uses a Flask factory. Buildless HTML, CSS custom properties and small JavaScript modules fit Jinja templates without adding a frontend toolchain. Keeping the prototype under `design-kit/` lets you review the interaction before changing the service. Tokens make one role change propagate across both themes; native controls reduce custom accessibility code.

## Integrate in small steps

1. Move shared token/base CSS, bundled fonts and approved brand assets into `src/doclens/web/static/design/`. Preserve relative font paths or update them through Flask's static URL generation.
2. Create a Jinja base template with lang, viewport, skip link, theme boot and asset links via `url_for('static', filename=...)`. Add a workspace template and a GET route on the existing blueprint. Do not run network/model work at import time.
3. Extract the question/answer/source structure from prototype.html. Remove scenario controls, demo banner, authored response, fake delay, read-only fixture views and prototype wording before connecting production data. Until live validation passes, display the true verification limit.
4. Submit `fetch('/api/ask', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({question})})`. Validate trimmed nonblank input ≤1,000 chars in the UI and keep server validation authoritative. Never send theme or retriever fields: the endpoint accepts only question.
5. Maintain a request state machine: idle, pending, answered, insufficient_evidence or error. Disable duplicate submits. Preserve question on every error. Render values with textContent/Jinja escaping; never concatenate evidence or answers into innerHTML. Check the response shape before rendering.
6. Build citation buttons from response.citations and evidence records by exact supplied identifier. Link only validated credential-free HTTPS source URLs; the source collection should use the pinned GitHub repository. Add target blank with noopener noreferrer. Never build a source URL from model prose.
7. Use a polite status region for completion/recovery. Keep source in normal flow on small screens. Add meaningful browser journey tests after integration, then manually test keyboard, screen reader and real model behaviour.

## Existing API mapping

| Response | Interface treatment |
| --- | --- |
| status=answered | escaped answer + supplied citations + evidence |
| status=insufficient_evidence | no invented answer; explain collection limit |
| 400 | field/request error; preserve input |
| 413 | body/context budget exceeded; explain the specific safe message |
| 415 | unsupported request media type; integration error |
| 503 insufficient_memory | memory recovery, not evidence gap |
| 503 runtime_unavailable | start/check local runtime |
| 503 service_busy | wait and retry; no automatic request loop |
| 504 generation_timeout | retry guidance; backend work might continue |
| 502 invalid_model_output | contract failure; do not show partial answer |
| 500 / unexpected response | generic safe failure, no stack trace |

Success keys are status, answer, citations, evidence and error; error responses retain the same outer shape. `/health` proves liveness only. No streaming, conversation history, document-import, settings or readiness endpoint exists. Runtime/version/model identity verification does not validate answer quality. See [Flask API](../../docs/guides/flask-api.md) and [answer contracts](../../docs/guides/answer-contract.md) for authoritative server details. The connected workspace is implemented; see [its current guide](../../docs/guides/browser-workspace.md).

## Delivery boundaries

No new Python package or build pipeline is required to consume the final assets. Bundle font notices and keep paths relative. The design-kit development tools require only stdlib; font outlining was performed once with optional fontTools/Brotli outside the application environment. Self-hosting avoids external requests, but a final production deployment still needs its own CSP, cache headers, security and operational review.
