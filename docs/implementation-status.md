# DocLens implementation status

Status reviewed against source files, runtime Flask routes, test output, and retrieval reports on 4 December 2026.

## Current position

DocLens has verified command-line retrieval, frozen retrieval experiments, and an implemented local-generation service/CLI. Ollama and the model are installed, but live generation acceptance is pending memory readiness. The Flask question API is implemented and tested with controlled services; a browser interface and live HTTP-to-model acceptance remain pending. The original portfolio scope is unchanged.

| Original workstream | Verified implementation | Remaining work |
| --- | --- | --- |
| Foundation | Python project, Flask factory, virtual environment, dependency snapshots, documentation | Maintain setup instructions as dependencies grow |
| Source collection | Five pinned Flask 3.1.2 documents, hashes, attribution, repeatable downloader | Broader sources only if justified; arbitrary uploads are outside the first release |
| Ingestion | 55 source-linked passages, code preserved, repeatable extraction | General Sphinx parsing is not implemented; inspect source artifacts when expanding |
| Retrieval | BM25, local MiniLM, equal-weight RRF, CLI search, 97 embedding windows, vector cache | BM25 remains provisional default; future changes need fresh independent evaluation |
| Retrieval evaluation | 30 questions, 20/10 split, tuning reports, frozen held-out comparison, 35 tests | Independent human label review; larger and more complete relevance judgments |
| Answer generation | Ollama 0.40.21/Qwen3 installed and identified; bounded evidence service, local client, citation mapping, CLI, and unit tests implemented | Obtain and review real local answers once memory is available; verify grounding and unsupported-question behavior |
| Evidence sufficiency | Unsupported questions are labeled and inspected | Implement insufficient-evidence behavior; evaluate incorrect answers and false refusals |
| Web application | Flask factory, GET /health, POST /api/ask, lazy service reuse, request validation, and structured error mapping | Browser form, evidence display, and live HTTP-to-model verification |
| End-to-end evaluation | Retrieval-level evidence only | Answer correctness, citation support, groundedness, abstention, latency, cost, and failure cases |
| Portfolio release | Scope, decisions, architecture and measured retrieval reports | Clean-install verification, demo recording, portfolio description, hosting and deployment; a local Git baseline is now established |

There is no defensible single percentage-complete figure: training a retrieval baseline and building a usable evaluated application carry different amounts of work. The retrieval workstream is substantially implemented; the user-facing RAG application and release work remain.

## How the current system runs

```mermaid
flowchart LR
    A[Pinned Flask sources] --> B[CLI passage extraction]
    B --> C[55 passages with source metadata]
    C --> D[BM25 / MiniLM / hybrid]
    Q[CLI question] --> D
    D --> E[Ranked passages and source URLs]
```

## Target flow still to complete

```mermaid
flowchart LR
    U[Browser question] --> F[Flask query route]
    F --> R[Existing retriever]
    R --> S[Evidence assembly and sufficiency handling]
    S --> G[Language model]
    G --> V[Answer and citation validation]
    V --> UI[Answer and inspectable evidence]
```

The sufficiency step must not equate a positive retrieval score with an answer. Exact behavior and calibration remain to be designed. Citation validation must check allowed source IDs; semantic support of an answer requires further evaluation beyond checking citation syntax.

## Completed experiment and what it means

On eight supported held-out questions, BM25 recall@5 was 0.875, MiniLM 1.000, and hybrid 1.000; hybrid MRR@5 was 0.917. Both unsupported questions returned candidates for all methods. The held-out split is now exposed, labels still need human review, and retrieval metrics do not establish generated-answer accuracy. See [the full report](held-out-evaluation.md).

## Next implementation sequence

1. **Answer contract and model choice.** Define the response fields (answer, evidence status, citations, and retrieved evidence) and choose a provider/model around budget and hardware. This prevents prompt and UI code from depending on an improvised response shape.
2. **Generation service independent from Flask.** Assemble a bounded evidence context with stable reference IDs, call the model through a configurable client, map citations back to passages, and handle missing evidence and provider failures. This keeps behavior testable outside HTTP.
3. **Flask query route and simple UI.** Add input validation, connect retrieval and generation, return structured responses, and display the answer alongside the cited passages. This is the first end-to-end user workflow.
4. **Evaluate answer behavior.** Review correctness, citation support, unsupported requests, false refusals, latency, and cost. Test retrieved instructions as untrusted content. Use fresh data for new final quality claims where earlier held-out results have influenced design.
5. **Portfolio release.** Verify clean setup, maintain version control, document limitations and measured results, record the demo, and select hosting. Deployment and publication remain future work.

Reranking remains optional and should be introduced only if evidence justifies it. A vector database is not required for the current 55-passage corpus; the implemented local NumPy cache is sufficient for exact comparison.

## Baseline checkpoint

A local Git repository on `main` and the `retrieval-v1-baseline` checkpoint preserve this implementation before generation work. See [version control](version-control.md). The project owner selected local answer generation; Ollama/qwen3:1.7b is now the initial selected candidate, with installation and live validation pending.

## Step 2 completed

See [local generation selection](local-generation-plan.md) and [answer contract](answer-contract.md). Hardware inspection and contract tests are complete; no runtime/model has been installed or live answer generated in this step.

## Step 3 progress: live checks deferred

See [local generation service](local-generation-service.md). Setup and service implementation are checkpointed; 88 tests pass. Actual runtime/model identity checks and memory-guard behavior were verified, but only about 1 GiB RAM was available. The owner chose to free memory later while setup continued. No live answer-quality claim is made.

## Memory-independent API integration

The HTTP boundary is now implemented while model loading remains deferred. See [the API walkthrough](flask-api.md) for request/response contracts and exactly what the tests prove.
