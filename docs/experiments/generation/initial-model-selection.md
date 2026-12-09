# Step 2: local generation selection and answer contract

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

Historical selection notes. Installation and service implementation have progressed in [Step 3](../../guides/local-generation-service.md); live integration has since been demonstrated and semantic acceptance has failed. The following selection-stage observations are historical.

## Hardware evidence

Inspection on 4 December 2026 found an 11th-generation Intel Core i7-1165G7, eight logical CPUs, 15.65 GiB physical RAM, about 2.26 GiB available RAM, and about 68.79 GiB free disk. The display registry reports Intel Iris Xe plus a virtual display adapter. Dedicated GPU memory was not confirmed. CIM was unavailable; CPU and display names were read from registry and memory from the Windows memory API. See [the dated hardware observation](../../reference/hardware-profile-2026-12-04.json) for observations and limitations.

Neither an Ollama executable nor a responding local Ollama service was found. No runtime or model was installed by this step.

## Selected initial candidate

Use **Ollama with qwen3:1.7b**, initially on CPU, through its local chat API. The model registry advertises a roughly 1.4 GB Q4_K_M download with Apache-2.0 licensing. Download size is not the total memory required for inference. This is a resource-conscious initial choice, not a measured quality winner.

The selected tag can change upstream. Its short registry digest observed during selection was `8f68893c685c`; it is not a full immutable installed digest. Step 3 must record the actual full model digest, quantization, runtime version, and successful runtime capabilities before model-quality evaluation. These installed values are deliberately null in `models/generation-local.json` until then.

Ollama supplies a native Windows runtime and supports schema-constrained responses. The application can use a standard-library HTTP client behind the generation Protocol without adding another Python ML framework. The existing MiniLM embedding model is separate from this generative model.

## Resource settings and why

The selected settings are recorded in `models/generation-local.json`; they are a plan, not an active service configuration:

- CPU baseline (`num_gpu=0`) with four threads; no assumed integrated-GPU acceleration.
- A 4,096-token context and up to 384 output tokens to bound resource use.
- One parallel request and one loaded model initially.
- `think=false` and `stream=false` so the client processes only one final structured answer. Runtime support must be confirmed during installation.
- Temperature 0 and a fixed seed to reduce variability; these do not guarantee identical results across runtime versions or machines.
- `keep_alive=0` to release model memory after a response, accepting reload latency while available RAM is limited.
- A 180-second client timeout as an initial CPU-development setting, not a latency target.
- Loopback API binding and local-only mode (`OLLAMA_NO_CLOUD=1`). Model downloads still require internet access; local inference does not require a cloud model.

Before loading, recheck available RAM. Our initial readiness target is **4 GiB available**, a conservative project target rather than a vendor fit guarantee. The 2.26 GiB observation does not meet it. Do not close applications automatically; free resources deliberately and then measure actual load. The runtime must not silently switch to a hosted model if local loading fails.

Use the stronger measured BM25 baseline initially, avoiding concurrent MiniLM loading during this memory-constrained generation experiment. Store Ollama weights beneath ignored `.models/ollama` and record installed runtime details. No model weights belong in Git.

## Contract and separation of responsibilities

Read [answer-contract.md](../../guides/answer-contract.md). The model returns status, text, and request-local evidence IDs. The parser rejects invented references and contradictory output. The application maps IDs to known source metadata; Flask will handle HTTP status and presentation.

Checking that S1 exists does not prove that S1 supports the answer. Independent evaluation of claim support, false refusals, unsupported requests, and untrusted document instructions remains necessary.

## Step 2 deliverables

- Hardware observations recorded.
- Runtime/model choice and provisional resource settings recorded.
- Provider-independent generation Protocol, JSON schema, and strict model-answer parser implemented.
- Contract tests cover successful answers, insufficient evidence, unknown/duplicate citations, missing or extra fields, malformed/duplicate-key JSON, and size limits.
- Frozen retrieval-v1 inputs remain unchanged.

## Step 3 acceptance criteria

Install the local runtime, obtain and identify the selected model, verify memory readiness, and run a genuine local structured-response smoke test. Then build evidence assembly and the generation service, including context budgeting, truncation handling, source-ID mapping, provider failures, and unsupported-question checks. Unit tests with fake clients remain useful but do not count as proof of successful live generation.

Do not claim that abstention, factual correctness, live inference latency, or prompt handling is solved by the contract tests. No new final quality claim may reuse the exposed retrieval holdout as if it were unseen.

## Primary references consulted

- Model and advertised artifact: https://ollama.com/library/qwen3:1.7b
- Windows runtime: https://docs.ollama.com/windows
- JSON-schema output: https://docs.ollama.com/capabilities/structured-outputs
- Thinking controls: https://docs.ollama.com/capabilities/thinking
- Local-only mode, memory/concurrency options: https://docs.ollama.com/faq
- CPU/thread request options: https://github.com/ollama/ollama-python/blob/main/ollama/_types.py
