# DocLens

**Current stage:** verified CLI retrieval plus an implemented local-generation service. The runtime/model are installed; live answers remain unverified because available RAM is below the readiness target. The Flask question API is implemented and tested without model loading; the browser interface remains pending. Read [implementation status](docs/implementation-status.md) for the complete plan and [held-out results](docs/held-out-evaluation.md) for the frozen experiment.

A Python and Flask documentation assistant that will answer questions using retrieved source passages and verifiable citations.

## Current status

The starter environment and a pinned five-document Flask source collection are in place. The Flask starter exposes a health endpoint. Source-preserving passage extraction and 30 evidence questions with separate tuning and held-out splits are implemented. An in-memory keyword retriever and seed retrieval evaluation are implemented. Local semantic retrieval is also implemented; local-generation service code is implemented, with live inference validation pending.

## Local setup (PowerShell)

Requires Python 3.11 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m flask --app doclens.web:create_app run --debug
```

Visit http://127.0.0.1:5000/health for the starter health response. The development server is for local development only.

Run checks after installing:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Repository map

- `src/doclens/web/`: Flask factory, routes, templates, and static assets.
- `src/doclens/rag/`: ingestion, retrieval, and answer generation modules.
- `data/raw/`: downloaded source documents (ignored by Git).
- `data/processed/`: extracted passages and metadata (ignored by Git).
- `data/index/`: generated local indexes (ignored by Git).
- `evaluation/`: reviewed questions and measured results.
- `tests/`: application and pipeline checks.
- `scripts/`: future ingestion and evaluation entry points.
- `docs/`: scope, architecture, roadmap, and decisions.

Start with [project scope](docs/project-scope.md), [architecture](docs/architecture.md), and [roadmap](docs/roadmap.md). Record technical choices in [decisions](docs/decisions/README.md).

## Learning and corpus

See [learning notes](docs/learning-notes.md) for the environment commands and their purpose, and [corpus notes](docs/corpus/README.md) for source provenance and download instructions.

## Extract passages

```powershell
.\.venv\Scripts\python.exe scripts/extract_passages.py
```

See [the extraction walkthrough](docs/passage-extraction.md) for the algorithm, examples, and limitations.

## Keyword search and evaluation

```powershell
.\.venv\Scripts\python.exe scripts/search.py "How do application factories help testing?" --top-k 3
.\.venv\Scripts\python.exe scripts/evaluate_retrieval.py
```

See [the keyword retrieval walkthrough](docs/keyword-retrieval.md) for scoring, measurements, and limitations.

## Evaluation dataset

See [the dataset walkthrough](docs/evaluation-dataset.md) for the 20/10 split and tuning results. `scripts/validate_dataset.py` validates both splits without measuring retrieval. `evaluate_retrieval.py` defaults to tuning; the first held-out comparison is complete; the split is now exposed.

## Semantic retrieval

Install the optional semantic extra as described in [the semantic walkthrough](docs/semantic-retrieval.md). Then run:

```powershell
.\.venv\Scripts\python.exe scripts/download_model.py
.\.venv\Scripts\python.exe scripts/compare_retrieval.py
.\.venv\Scripts\python.exe scripts/search.py "How can I update several settings at once?" --retriever semantic --top-k 3
```

The comparison uses tuning only. Model files and vector caches are generated locally and ignored by Git.

Latest tuning comparison: BM25 mean recall@5 is 0.933; MiniLM mean recall@5 is 0.800 on the same 15 supported tuning questions. These are selected-label retrieval results, not held-out accuracy. See the walkthrough for failure cases and limitations.

## Hybrid retrieval experiment

```powershell
.\.venv\Scripts\python.exe scripts/search.py "How can I change several settings at once?" --retriever hybrid --top-k 3
.\.venv\Scripts\python.exe scripts/compare_retrieval.py
```

See [the hybrid walkthrough](docs/hybrid-retrieval.md). The three-way comparison writes `hybrid-comparison-tuning.json`; the earlier two-way report is retained. Equal-weight RRF did not beat BM25 on tuning (mean recall@5: 0.867 versus 0.933), so keyword remains the default. Held-out retrieval has subsequently been measured; see the frozen evaluation report.

## Version control and next direction

The local Git baseline is tagged `retrieval-v1-baseline`. See [checkpoint details](docs/version-control.md) for tracked files, ignored assets, and restoration context. Answer generation will be local initially; Ollama/qwen3:1.7b is selected as the initial candidate; installation is complete and live validation is pending memory readiness.

## Local answer contract

Step 2 defined a tested model-output schema and parser without changing the frozen retrieval baseline. See [local generation plan](docs/local-generation-plan.md) for hardware observations and model/runtime settings, and [answer contract](docs/answer-contract.md) for reference validation and planned API behavior. Runtime installation and live generation are the next phase.

## Local generation service: setup ready, live validation pending

Ollama 0.40.21 and qwen3:1.7b are installed locally inside the project. See [the service walkthrough](docs/local-generation-service.md) and [setup observation](evaluation/reports/local-generation-setup.json). The actual memory guard rejected inference while only about 1 GiB was available; the target is 4 GiB.

```powershell
.\.venv\Scripts\python.exe scripts/local_runtime.py check
# After the readiness check succeeds:
.\.venv\Scripts\python.exe scripts/local_runtime.py smoke
.\.venv\Scripts\python.exe scripts/local_runtime.py ask "How do application factories help testing?"
```

These managed commands start and stop their own local-only runtime session. No model or runtime binary is tracked by Git.

## Flask question API

`POST /api/ask` now validates requests and delegates to the local-generation service with structured errors. The API tests run without a model. Live model acceptance is still pending memory readiness. See [the API walkthrough](docs/flask-api.md) for commands and response semantics.
