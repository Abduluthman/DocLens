# 0004: Start local generation with Ollama, qwen3:1.7b, and a strict answer contract

Status: Selected for implementation; live model validation pending.

## Context

The owner selected local generation. Hardware inspection found 15.65 GiB RAM but only about 2.26 GiB available at that moment, an eight-thread i7 CPU, and Intel Iris Xe graphics. There is no installed/responding Ollama runtime. Retrieval is implemented and its historical evaluation remains frozen.

## Decision

Select Ollama plus qwen3:1.7b as the initial CPU generation candidate. Use bounded context/output, no thinking output, one request at a time, and model unloading after each response initially. Recheck memory before loading; the project readiness target is 4 GiB available and is not a fit guarantee. Record actual installed runtime and full model digest in the next phase.

Define generation independently of Flask using a Protocol and a strict final-answer JSON contract. The model returns only status, answer text, and request-local source labels; the application resolves labels into stored citations. Operational failures are distinct from insufficient evidence.

## Tradeoffs

The small quantized model reduces resource needs but may fail instruction-following or factual grounding checks. CPU latency and repeated load time are unmeasured. Schema validity and reference identity do not prove citation entailment. Use live checks and new evaluation evidence before making quality claims.

See [the local generation plan](../experiments/generation/initial-model-selection.md) and [answer contract](../guides/answer-contract.md) for sources, configuration, and acceptance criteria. This decision does not install a runtime or assert that live generation works.
