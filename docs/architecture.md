# Architecture

## Proposed data flow

```mermaid
flowchart LR
    D[Selected documentation] --> I[CLI ingestion]
    I --> P[Passages and metadata]
    P --> V[Search index]
    Q[User question] --> F[Flask route]
    F --> R[Retrieval service]
    V --> R
    R --> G[Answer generation]
    G --> C[Answer and source citations]
    C --> F
```

## Module boundaries

`web` owns HTTP input validation, status codes, and presentation. `rag` owns ingestion, retrieval, and generation without importing Flask. Provider clients will be configured explicitly rather than created at module import time.

Start with synchronous question handling. Run ingestion separately as a CLI job so document processing does not occupy web request workers. Consider a task queue if ingestion later becomes a user-facing feature.

Every passage should carry a stable ID, document ID, source URL, heading, snapshot/version, and text. Generated citation references must map back to retrieved passage IDs. Retrieved text is evidence, not application instructions.

## Implemented today

Implemented: pinned-source downloading, passage extraction, BM25/MiniLM/RRF retrieval, local embedding cache, CLI search, dataset validation, and frozen retrieval evaluation. The Flask layer exposes `/health`, `POST /api/ask`, and the standard static route. The local generation service is implemented; live model acceptance is pending RAM readiness, and the browser UI is not implemented. See [implementation status](implementation-status.md) for current and target flows.
