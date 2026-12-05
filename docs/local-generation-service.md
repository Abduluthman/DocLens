# Step 3: local generation service

## Implemented flow

`AnswerService` validates a question, retrieves up to five BM25 passages, selects whole passages within the context budget, assigns request-local S IDs, builds evidence-only messages, calls the model client, validates the answer contract, and resolves citations to original source metadata. It has no Flask dependency. `scripts/ask.py` exposes this workflow on the command line.

The Ollama adapter checks the recorded runtime version and model digest. It uses proxy-free loopback HTTP, rejects redirects, bounds response size, and distinguishes timeouts/unavailability from invalid model output. No cloud fallback is provided.

## Context budgeting implementation

For this Qwen3-only adapter, messages are rendered into its documented ChatML non-thinking form. The client uses `/api/generate` with `raw=true`, `think=false`, and a JSON schema. This refines the earlier generic chat-endpoint plan: raw mode removes an uncounted server-side chat template from the context budget. The provider-independent client interface still accepts messages plus a schema.

For byte-level BPE, UTF-8 byte count provides a conservative input-token upper bound. The rendered prompt includes trusted role boundaries and the non-thinking assistant prefix; 16 additional boundary tokens and the configured output-token budget are reserved. This deliberately uses less of the advertised context than an exact tokenizer could. It may omit useful evidence; omitted passage IDs are recorded in the service diagnostics.

The service includes complete passages, never slices one to fit. If no candidates exist, it returns insufficient evidence without inference. If candidates exist but none fit, it reports a context-budget error rather than pretending the sources lack an answer. The adapter rejects abnormal completion, output-limit truncation, unexpected thinking output, and inconsistent runtime token counts.

Question and evidence JSON escape raw '<' characters, preventing their strings from inserting ChatML role markers. This is a structural measure, not proof of resistance to semantic prompt injection; live behavior remains to be evaluated.

## Local installation and operation

`scripts/install_ollama.py` downloads the pinned official Windows archive in checked ranges, verifies its published SHA-256, and extracts the executable plus common/CPU libraries into ignored `.models/runtime/`. Optional GPU library subtrees are excluded. The initial large download ended early and was rejected; range-based resumption verifies the prefix and each byte range before the complete archive hash check. No unverified archive was executed.

`serve_ollama.py` verifies installed file hashes, sets local-only/loopback configuration and project-local model storage, and serves in the foreground for ordinary terminal use. Ollama may create identity files under the owner's `.ollama` directory. This setup does not register a system-wide startup app or install GPU drivers.

`pull_local_model.py` downloads the selected model via the local runtime without requesting generation, verifies its family, and records the full local digest and runtime version. Model registry tags can move; the generation client checks the recorded installed identity before requests.

```powershell
.\.venv\Scripts\python.exe scripts/install_ollama.py
# In a separate terminal, keep this process running:
.\.venv\Scripts\python.exe scripts/serve_ollama.py
# In the first terminal:
.\.venv\Scripts\python.exe scripts/pull_local_model.py
.\.venv\Scripts\python.exe scripts/check_local_generation.py
.\.venv\Scripts\python.exe scripts/ask.py "How do application factories help testing?"
```

For isolated automation sessions, `scripts/local_runtime.py pull`, `check`, `smoke`, or `ask "question"` starts the verified runtime, performs that action in the same session, and stops only the server process it owns. This avoids Windows sandbox loopback isolation between separate command sessions. Ordinary terminal use can keep `serve_ollama.py` running as shown above. No firewall configuration or public network binding is changed.

No model is loaded by the readiness command. `OllamaClient.generate` checks available RAM before requesting inference. The project target remains 4 GiB free; it is not a vendor guarantee. The owner chose to free resources later while setup continues. Applications are not closed automatically and this guard is not bypassed to obtain a passing smoke test.

## Tests versus live validation

Unit tests cover citation mapping, abstention structure, invalid references, context omission, malformed output, loopback restrictions, redirect refusal, identity drift, memory gating, timeouts, and abnormal completion. They use controlled clients/transports and do not establish real model quality.

`smoke_local_generation.py` is prepared for two supported questions and one unsupported private-configuration question. It records responses, status checks, citation metadata, context diagnostics, and observed runtime counts/timings under ignored `evaluation/results/`. These are integration cases, not a new held-out benchmark; human review is needed for factual grounding. Live generation remains pending until readiness and actual model calls are verified.

## Remaining work

Finish runtime/model setup, verify readiness and run real structured-response checks, then inspect groundedness and unsupported-question behavior. The Flask question endpoint, browser UI, independent answer-quality evaluation, and portfolio release remain later work. The historical retrieval-v1 files remain untouched.

Primary references: https://docs.ollama.com/api/generate ; https://docs.ollama.com/capabilities/structured-outputs ; https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/tokenizer_config.json

## Verified setup outcome

The verified standalone runtime is Ollama **0.40.21**. The selected `qwen3:1.7b` model is installed at full digest `8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7`, quantization `Q4_K_M`. Its download reported successful SHA-256 verification. The curated setup observation is in `evaluation/reports/local-generation-setup.json`.

The actual local API confirmed runtime/model identity and zero loaded models. Available RAM at readiness inspection was approximately **0.97 GiB**, below the 4 GiB target. A real `local_runtime.py ask` invocation returned `status: error` with code `insufficient_memory`, not an answer or an insufficient-evidence claim. Owned server logs contained no generate call. No live model answer has been obtained or judged in this phase yet.

All **88 tests** pass, and the historical 20-file retrieval freeze still verifies. These tests include fakes for model responses; they are not a replacement for live inference acceptance.

After freeing resources, use:

```powershell
.\.venv\Scripts\python.exe scripts/local_runtime.py check
# Only once ready:
.\.venv\Scripts\python.exe scripts/local_runtime.py smoke
.\.venv\Scripts\python.exe scripts/local_runtime.py ask "How do application factories help testing?"
```

Repeated readiness checks write an ignored observation under `evaluation/results/`; they do not continuously dirty the curated tracked report. The managed wrapper stops its own server after the action, including when readiness fails. For a persistent server in your own terminal, use `serve_ollama.py` and stop it with Ctrl+C.

**Step 3 is not fully complete:** model loading, structured live answers, source grounding, and real unsupported-question behavior remain to be verified after memory is available. The UI/query endpoint remains Step 4.

## Reading smoke output

The smoke command now prints a BLOCKED, FAILED, or PASSED summary before the diagnostic report path. Saving a JSON report is not success. A memory block stops remaining cases, reports zero model responses when appropriate, and exits nonzero. Older reports without a summary should be read through their per-case error fields.

Virtual-environment activation is optional when using `.\.venv\Scripts\python.exe` directly. In PowerShell, a quoted path alone prints a string; invoke the activation script with `& ".\.venv\Scripts\Activate.ps1"` if activation is desired.
