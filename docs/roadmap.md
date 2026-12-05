# Roadmap

Current status: retrieval prototype evaluated; generated answers, query UI, end-to-end evaluation, and release remain. See [implementation status](implementation-status.md) and [frozen evaluation](held-out-evaluation.md).

## 1. Foundation

- [x] Create the repository structure and initial documents.
- [x] Initialize local Git version control and checkpoint the retrieval baseline.
- [x] Select Python and Flask.
- [x] Add a minimal application factory and process health endpoint.
- [x] Install dependencies in a local virtual environment.
- [x] Choose one documentation collection and record source usage terms and snapshot details.

## 2. Evidence and ingestion

- [x] Prepare seven seed questions (five supported, two insufficient-evidence cases).
- [x] Extract source-linked passages from the five pinned documents.

- [x] Author 30 questions and source-review them with the coding assistant.
- [ ] Independently review the questions and labels with the project owner.
- [x] Record expected supporting passages for answerable questions.
- [x] Split questions into tuning and held-out evaluation sets.
- [x] Implement loading, passage splitting, metadata preservation, and repeatable indexing.

## 3. Working RAG pipeline

- [x] Implement an inspectable in-memory BM25 keyword baseline.
- [x] Measure seed retrieval at k=1, 3, and 5 and inspect unsupported queries.

- [x] Implement a pinned local semantic retrieval baseline and compare it on tuning.
- [x] Inspect hardware and select Ollama/qwen3:1.7b as the initial local generation candidate.
- [x] Define and test the model-answer contract and generation client interface.
- [x] Install and identify the local runtime/model and record exact versions/digests.
- [x] Implement bounded context, local transport, citation resolution, operational errors, and answer CLI.
- [ ] Verify live local inference, grounded answers, and unsupported-question behavior after memory readiness.
- [ ] Generate answers with passage-linked citations.
- [ ] Implement insufficient-evidence behavior and inspect failure cases.
- [x] Implement and test POST /api/ask without loading the model.
- [ ] Add a browser question-and-answer interface with evidence display.
- [ ] Verify the HTTP-to-local-model path after memory readiness.

## 4. Measurement and improvements

- [x] Measure passage recall and MRR on tuning and the frozen held-out split.
- [ ] Measure generated-answer correctness, citation support, abstention, latency, and request cost.
- [x] Compare keyword and semantic retrieval on the same tuning questions.
- [x] Add and compare hybrid retrieval on tuning before freezing configurations.
- [x] Freeze configurations and dataset snapshot for the held-out comparison.
- [ ] Add reranking only if measurements support the change.
- [x] Report frozen held-out retrieval results and inspect per-question failure cases with the assistant.

## 5. Portfolio release

- [ ] Validate setup from a clean environment.
- [ ] Document failure cases, limitations, and reproducible evaluation commands.
- [ ] Prepare a demo recording and portfolio description.
- [ ] Select hosting and deploy the reviewed application.
