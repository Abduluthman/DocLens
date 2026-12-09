# Flask question API

The API is implemented and has been exercised with real local generation. Quality acceptance remains open. This guide describes the current boundary; [historical results](../retrospective.md) distinguish integration from answer reliability.

## Routes and lifecycle

The factory registers `/`, `/collection`, `/health`, `POST /api/ask` and static assets. `/health` is liveness only. Pages and imports do not construct/load a language model. The lazy service slot builds the selected service on first question and uses a nonblocking lock to allow one request at a time per application instance. This is local single-user concurrency control, not a multi-process/global scheduling guarantee.

The default service uses the existing BM25 retriever and guarded local model. Controlled service/factory injection remains a test seam, not a production fake-answer route. The server owns DOCLENS_PROJECT_ROOT, DOCLENS_ANSWER_MODE and DOCLENS_PROMPT_PROFILE; request-body overrides are rejected.

## Run and request

Keep the verified runtime running separately with `scripts/serve_ollama.py`, then start Flask from the repository root:

```powershell
.\.venv\Scripts\python.exe -m flask --app doclens.web:create_app run --host 127.0.0.1 --port 5000
```

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/ask -ContentType application/json -Body '{"question":"How do application factories help testing?"}'
```

This requests real inference after readiness passes. It uses the unverified default; the example is not a quality guarantee. Flask's development server is for the scoped local workflow, not public deployment.

## Request contract

Send a JSON object containing exactly one question field. It must be a nonblank string of at most 1,000 characters; whitespace is trimmed. The total body limit defaults to 16 KiB. Other fields, non-JSON bodies and malformed/non-object JSON are rejected.

## Responses

Successful transport returns HTTP 200 with status answered or insufficient_evidence and fields answer, citations, evidence and error=null. Answered output requires text and citations; insufficient output uses null text and no citations. Evidence may be present for either outcome. Evidence IDs, original passage identity, source text, headings, release and URLs come from supplied sources, not model-authored metadata.

For non-generative modes, answer_kind=source_excerpt distinguishes copied text, and extraction identifies its quote/source and Unicode code-point offsets. The UI validates the slice before showing it. A selected excerpt is not proof that it answers the question; these modes have not passed quality acceptance. See [answer contracts](answer-contract.md).

| HTTP | Meaning |
| --- | --- |
| 400 | Invalid JSON, request shape or question |
| 415 | JSON content type required |
| 413 | Request body too large or selected context cannot fit (distinct error codes) |
| 503 | Runtime/config unavailable, memory below target or service busy |
| 504 | Runtime generation timeout |
| 502 | Invalid, truncated or inconsistent upstream model output |
| 500 | Unexpected internal service error; details stay in server logs |

Error envelopes use status=error, null answer, empty citations/evidence and an error object with code/message. Operational failure is not an insufficient-evidence judgment. The browser maps known errors to recovery messages while retaining the typed question.

## Browser waiting and verification limits

The browser's Stop waiting aborts its fetch; it does not guarantee backend/model cancellation or release the service lock. A subsequent request may correctly return service_busy. There is no automatic retry loop. See [the browser guide](browser-workspace.md).

Unit tests and controlled real HTTP/browser checks cover validation, lazy construction, statuses, literal rendering, source identity and request state. Separate live evaluations demonstrate runtime integration and semantic failures. Neither those controlled services nor an HTTP 200 establish source-grounded answers, prompt-injection resistance or full accessibility. Public hosting is deferred; remaining local release checks are in [the roadmap](../roadmap.md).
