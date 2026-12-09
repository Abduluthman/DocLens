# Local generation service and runtime

Local inference, the API and browser are implemented. Model-quality acceptance has failed; it is not merely awaiting installation or RAM. Read [current status](../implementation-status.md), [handoff](../handoff.md) and [the retrospective](../retrospective.md) before changing the selected model.

## Installed configuration

The recorded runtime is Ollama 0.40.21. The active model is qwen3:1.7b, Q4_K_M, at full installed digest `8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7`. Configuration is read from docs/models/generation-local.json, not .env overrides. Runtime binary checksums are recorded in docs/models/ollama-runtime.json. Weights/binaries remain under ignored .models.

Settings remain CPU-only, four threads, 4096 context, 384 output tokens, temperature zero, seed 42, keep_alive=0 and a 180-second timeout. A 4 GiB available-memory target is checked before generation; it is a conservative project guard, not a vendor guarantee. Model tags can change upstream; installed version/digest checks reject an unexpected identity.

## Fresh setup versus ordinary operation

For a fresh checkout, first install the Python environment and regenerate source passages as described in [README](../../README.md). The setup tools below download the configured runtime/model; inspect the manifests first and investigate changed identities instead of rewriting historical pins silently:

```powershell
.\.venv\Scripts\python.exe scripts/install_ollama.py
.\.venv\Scripts\python.exe scripts/local_runtime.py pull
```

The runtime installer downloads the pinned Windows archive in checked ranges, verifies its published hash and extracts the executable/common/CPU libraries. An early incomplete download was rejected before execution; resumable range verification was used. Optional GPU libraries/drivers are not required for this CPU setup. Ollama can create local identity files; do not publish them.

For ordinary browser/CLI use, keep a persistent verified runtime in its own terminal:

```powershell
.\.venv\Scripts\python.exe scripts/serve_ollama.py
```

In another terminal, inspect without inference, then optionally ask a real question:

```powershell
.\.venv\Scripts\python.exe scripts/check_local_generation.py
.\.venv\Scripts\python.exe scripts/ask.py "How do application factories help testing?"
```

The ordinary question uses the currently unverified default. If an instance is already active, verify and use it rather than starting another. The server binds to loopback and disables cloud operation; the HTTP client rejects remote origins/proxies/redirects. No firewall or startup-service configuration is needed.

`local_runtime.py pull|check|smoke|ask` is an alternative managed session: it starts an owned runtime, performs the action and stops that runtime. A successful temporary check does not leave a service running for the browser. `pull_local_model.py` with an active runtime records its result into the default model configuration; do not use it blindly to explore a replacement tag. The proposed 4B replacement has not been installed.

## Service boundaries and context

The default AnswerService validates a question, retrieves BM25 top five, includes complete passages that fit, assigns S IDs, calls the client and maps valid model citations back to source metadata. It has no Flask dependency. Experimental exact modes build bounded original-text candidates and copy a selected source slice. The fixed service registry keeps these implementations behind the same HTTP boundary; only one approach needs to ship.

The current Qwen adapter explicitly renders ChatML role boundaries plus an empty non-thinking assistant prefix, then calls /api/generate with raw=true, think=false and a schema. This avoids uncounted runtime template text. The prompt's UTF-8 byte length bounds byte-level BPE tokens conservatively; a 16-token margin and output budget are reserved. Question/evidence less-than characters are JSON-escaped to protect role boundaries. That structural measure does not prove semantic injection resistance.

The client checks actual prompt/output token counts, normal completion and absence of unexpected thinking output. Oversized context, output truncation and invalid JSON/references are errors. Whole-passage selection may omit decisive evidence; exact modes may select only part of a returned full source passage. Diagnostics record the actual included context/candidates for evaluation.

## Errors, readiness and release

Runtime unavailable, low RAM, busy, timeout and invalid model output remain distinct from missing evidence. keep_alive=0 requests release but unloading is asynchronous; bounded evaluation waits require readiness again before the next question. Do not force unload another process's model, bypass guards or treat a stale memory snapshot as readiness.

The [initial setup report](../../evaluation/reports/local-generation-setup.json) retains early low-memory observations and fake-client test counts. Real generation was later exercised extensively; [retained evaluations](../../evaluation/README.md) record semantic failures. The latest implementation checkpoint has 169 Python tests and seven Node contract tests passing. Those are mechanics, not release-quality acceptance. The next constrained model assessment is in [handoff](../handoff.md); no new resource budget, model or cloud fallback is active.
