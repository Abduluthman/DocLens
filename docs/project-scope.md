# Project scope

## User and problem

Developers need answers to questions about a selected library, with links to the exact documentation that supports each answer.

## First release

- One public documentation collection, with a recorded version or snapshot date.
- An ingestion command that preserves headings, code blocks, source URLs, and document identifiers.
- Questions answered using retrieved passages, with clickable citations.
- A view of the evidence used for an answer.
- An explicit insufficient-evidence response when support is missing.
- A reproducible evaluation report and a small Flask interface.

## Portfolio deliverables

A runnable repository, setup instructions, architecture diagram, evaluation results, documented limitations, and a short demo recording.

## Selected and pending choices

Selected: Python and Flask; five pinned Flask 3.1.2 documentation files; BM25 as the provisional default; pinned local all-MiniLM-L6-v2 and equal-weight RRF as comparison candidates; an in-memory keyword index and local NumPy embedding cache. No standalone vector database is required at the current corpus size.

Generation will run locally initially, as selected by the project owner. Ollama and qwen3:1.7b are selected as the initial local generation candidate, with CPU resource settings and a tested answer contract. The runtime/model are installed and identified, and the local generation service is implemented. Pending: memory readiness and live validation of generation/abstention, UI integration, broader answer evaluation, and hosting. Independent human review of evaluation labels is pending. See [implementation status](implementation-status.md) for the verified scope.

## Scope boundaries for the first release

Start with curated sources and a single user workflow. General web crawling, arbitrary uploads, multiple tenants, and autonomous agents can be considered after the first release is evaluated.
