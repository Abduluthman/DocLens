# Architecture

## Implemented flow

```mermaid
flowchart LR
    D[Pinned Flask sources] --> I[Separate ingestion commands]
    I --> P[55 passages with provenance]
    P --> R[BM25 retrieval]
    Q[Browser question] --> F[Flask validation and lazy service slot]
    F --> R
    R --> C[Bounded evidence or quote assembly]
    C --> G[Guarded local model]
    G --> V[Strict output and source identity checks]
    V --> U[Literal response and inspectable source]
```

Evidence sufficiency is an unpassed quality gate. Neither the diagram nor the existence of reference validation guarantees that an answer or excerpt is appropriate for the question. See [current status](implementation-status.md).

## Responsibilities

| Component | Responsibility |
| --- | --- |
| `web` | Flask factory, request validation, lazy single-request service slot, status envelopes and presentation |
| `rag/ingestion` | Repeatable source-preserving extraction outside HTTP request handling |
| `rag/retrieval` | Inspectable BM25 default; optional semantic/hybrid experiments |
| `rag/generation/service.py` | Default whole-passage assembly, model output validation and source resolution |
| `rag/generation/extractive.py` | Bounded exact-quote assembly and server-side copying |
| `rag/generation/answerability.py` | Two fixed failed development strategies; not release-approved logic |
| `rag/generation/client.py`, `transport.py` | Pinned local identity, memory/context/output limits, loopback transport and errors |
| Browser modules | Request state, literal text, citation identity, Unicode slice validation and evidence inspection |

Services have no Flask dependency. Clients are constructed explicitly and lazily rather than loading a model during import or page viewing. Ingestion remains a separate command. The app is synchronous and scoped to one user/one active question; no task queue, standalone vector database or multi-user architecture is required.

## Contracts and modes

`POST /api/ask` accepts only the current question. The server owns source IDs, URLs, settings and mode selection. Generated output resolves S IDs against supplied evidence; extractive strategies select a quote and Python copies the corresponding original substring. Invalid output is an operational error, not a fabricated evidence refusal.

The default is `generative` with `grounded-v1`. The experimental modes and profiles are preserved for reproducibility, not as features that all need to ship. A local model replacement belongs behind these existing boundaries; it does not require new pages, collection features or a service rewrite. [API details](guides/flask-api.md) and [answer contracts](guides/answer-contract.md) explain the current shapes.

## Source and design ownership

Pinned manifests/configuration stay under docs/corpus and docs/models at stable paths used by code and historical records. Datasets, retained observations and the immutable freeze stay under evaluation. The design kit is the authoring source; the approved runtime asset subset is deliberately copied into Flask for packaging. Application behavior/styles are maintained outside that copied subset.

See [the retrospective](retrospective.md) for decisions and limitations, and [handoff](handoff.md) for the next constrained model assessment.
