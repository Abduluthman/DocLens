# Flask query API: memory-independent integration

## What is implemented

`POST /api/ask` accepts exactly one JSON field, `question`, and delegates to the existing answer service. The Flask application factory accepts an injected service or factory for tests. Creating the app or requesting `/health` does not initialize the answer service, start Ollama, or load model weights.

The default service is built lazily on the first valid question, with local configuration and BM25 passages from `DOCLENS_PROJECT_ROOT`. It is then reused within that app process. The editable repository root is the default; a relocated installation must supply the correct root through application configuration. Restart the app after changing generation configuration or model identity, since a successfully initialized service retains that configuration.

A nonblocking process-local lock covers initialization and the full question operation. A concurrent question gets `503 service_busy` instead of launching another operation. The lock is released on failure. This is not a distributed limiter across multiple web-worker processes; the separate Ollama server also remains configured for one parallel generation request.

## Try the HTTP boundary

Start Flask from the project directory:

```powershell
.\.venv\Scripts\python.exe -m flask --app doclens.web:create_app run --host 127.0.0.1 --port 5000
```

In another ordinary terminal:

```powershell
$body = @{question = "How do application factories help testing?"} | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/ask -Method Post -ContentType application/json -Body $body
```

For a genuine answer, the verified local Ollama runtime must also be running and the memory-readiness check must pass. Without that, the API returns a structured operational error. The unit/integration tests described below deliberately inject controlled services; there is no fake-answer switch exposed through HTTP.

The server start command above is the Flask development server, not a production deployment. No public hosting or browser UI is introduced in this step.

## Request contract

```json
{"question":"How do application factories help testing?"}
```

Requirements: JSON content type; a JSON object containing exactly `question`; nonblank text; at most 1,000 characters. Leading/trailing spaces are removed before calling the service. The total request body limit defaults to 16 KiB and is separate from the character limit. Model, host, memory, and retriever overrides are not accepted from the request body.

## Response semantics

The application response contains `status`, `answer`, `citations`, `evidence`, and `error`, as defined by [the answer contract](answer-contract.md).

| HTTP status | Meaning |
| --- | --- |
| 200 | Answered, or an honest insufficient-evidence decision |
| 400 | Malformed JSON, invalid fields, or invalid question |
| 413 | Oversized HTTP body or exhausted generation context budget; distinct error codes |
| 415 | Non-JSON content type |
| 503 | Runtime/model unavailable, insufficient RAM, missing setup assets, or another active question |
| 504 | Generation timeout |
| 502 | Invalid or abnormal model output |
| 500 | Unexpected internal service failure; generic public message |

API routing errors also return JSON, while preserving HTTP headers such as `Allow` on 405 responses. Unknown internal details are logged locally rather than echoed in the API response. `/health` remains process liveness only; it does not assert that Ollama or the model is ready.

## What verification proves

The Flask tests exercise validation, error mapping, lazy initialization, reuse, lock release, concurrent rejection, and JSON routing errors. One integration test uses real BM25 retrieval, context construction, contract parsing, and citation mapping with a controlled generator, so the HTTP path is exercised without loading a model.

A controlled generator returning a test string is not proof of live local generation, grounded answers, abstention quality, or prompt-injection resistance. That acceptance work remains pending RAM readiness. The frozen retrieval-v1 inputs and recorded model resource settings are unchanged.

## Next memory-independent work

A small browser form can call this API and show answer status, source citations, and evidence using escaped text. It can present runtime/memory errors clearly while live model acceptance is still pending. Independent label review and additional documentation/examples are also possible without model loading.
