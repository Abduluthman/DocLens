# 0005: Bound local generation and keep operational failure separate

Status: Implemented; live inference acceptance pending resource readiness.

## Decision

Keep generation orchestration outside Flask. Use BM25 as the predeclared default retriever, select whole passages within a conservative context budget, and map request-local S labels back to original citation metadata after validating model output.

For the selected Qwen3 adapter, render its non-thinking ChatML prefix explicitly and use Ollama's raw generate endpoint with a schema. Counting rendered UTF-8 bytes plus a boundary allowance gives a conservative byte-BPE token upper bound without downloading/loading another tokenizer or relying on a hidden server template. It sacrifices context utilization; omitted evidence is recorded and never silently truncated. This refines the generic chat-endpoint plan while preserving the message/schema client interface.

Require the installed runtime version/model digest, loopback-only transport without redirects/proxies, a memory-readiness check before inference, and normal non-truncated completion. Missing evidence, invalid output, timeout, unavailable runtime, and insufficient RAM have distinct behavior.

Install the official pinned standalone runtime under ignored project storage. In isolated automation, run its server and client action in a single managed session, with cleanup of only the server process created by that session. No firewall changes, public binding, or application termination are required.

## Limits

The 4 GiB available-memory target is a project readiness target, not a model-fit guarantee. The owner deferred freeing memory while setup proceeds. Unit tests do not establish model grounding, abstention accuracy, or injection resistance. The historical retrieval-v1 experiment remains unchanged; exposed examples may be used for regression, not a new independent quality claim.

See [the service walkthrough](../guides/local-generation-service.md) for operation and remaining acceptance checks.
