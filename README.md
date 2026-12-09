# DocLens

A local Python/Flask documentation assistant for one developer and the existing five pinned Flask 3.1.2 documents. Ask one question, inspect the returned evidence and follow citations to the original source.

**Current status:** the browser, API, retrieval and local inference work. Answer quality and refusal acceptance have not passed. Two bounded answering candidates completed their development screen; neither was promoted. The proposed local model replacement has not been installed. This is a working research prototype, not a quality-accepted release.

Start with [the continuation handoff](docs/handoff.md), [scope](docs/project-scope.md), [current status](docs/implementation-status.md) and [remaining roadmap](docs/roadmap.md). The [retrospective](docs/retrospective.md) records what worked, failures, decisions and lessons. Use [the documentation index](docs/README.md) for detailed guides and experiments.

## Local setup

Run commands from the repository root in PowerShell. Python 3.11+ is required; development observations were made with Python 3.12. The environment, downloaded sources, passages and model weights are not stored in Git.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe scripts/download_corpus.py
.\.venv\Scripts\python.exe scripts/extract_passages.py
.\.venv\Scripts\python.exe -m pytest -q
```

Source and dependency downloads require connectivity during setup. Model installation is a separate step: follow [local runtime setup](docs/guides/local-generation-service.md). Preserve the recorded runtime/model identities; stop and investigate a changed digest rather than replacing historical pins silently. Optional semantic-retrieval dependencies and weights are unnecessary for the default BM25 workflow; see [the retained semantic experiment](docs/experiments/retrieval/semantic-comparison.md) when reproducing it.

For an existing setup with verified runtime/model files, keep these commands running in **two separate terminals**:

```powershell
# Terminal 1: skip this if the verified runtime is already running.
.\.venv\Scripts\python.exe scripts/serve_ollama.py
```

```powershell
# Terminal 2
.\.venv\Scripts\python.exe -m flask --app doclens.web:create_app run --host 127.0.0.1 --port 5000
```

Open [the workspace](http://127.0.0.1:5000/) or [the collection](http://127.0.0.1:5000/collection). Pages can load without a model; submitting a question needs retrieval assets, the verified active local runtime and sufficient RAM. The current readiness target is 4 GiB available, checked before inference. This is a local development server.

Check readiness without generation:

```powershell
.\.venv\Scripts\python.exe scripts/check_local_generation.py
```

`local_runtime.py check` is a different managed workflow: its owned runtime stops when the command finishes. It does not keep the web application's runtime running. `/health` reports application liveness, not model readiness or answer quality.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --test tests/browser/answer-contract.test.mjs
```

Node is optional development tooling, not a Flask runtime dependency. The latest implementation checkpoint has 169 Python tests and seven Node contract tests passing. These test implementation mechanics; semantic results and limitations are recorded in [the retrospective](docs/retrospective.md) and [retained evaluation reports](evaluation/README.md). Live evaluation scripts request real inference and should not be run as ordinary unit checks.

## Repository map

| Directory | Purpose |
| --- | --- |
| `src/doclens/` | Flask interface and ingestion/retrieval/answering services |
| `tests/` | Python checks and browser response-contract tests |
| `scripts/` | Source setup, runtime operation and evaluation commands; see [script index](scripts/README.md) |
| `docs/` | Current scope/status/handoff, guides, experiments, decisions and pinned manifests |
| `evaluation/` | Datasets, immutable experiment freeze and retained reports; scratch outputs are ignored |
| `design-kit/` | Versioned design source, licences, prototype and historical QA evidence |
| `data/` | Local downloaded/processed sources and indexes; generated content is ignored |

The runtime subset in `src/doclens/web/static/design/` is intentionally copied from the design kit for packaging. Use `scripts/sync_design_assets.py` after an approved design change. It is not a second design source.

## Release boundary

One user, one computer, one pinned collection and one question-to-evidence workflow. Uploads, chat history, broader collections, accounts, hosting and new infrastructure are deferred. A release needs supported responses, correct refusal, clean local setup and a short demonstration; exact citations or exact copying alone do not meet that finish line. See [scope and acceptance criteria](docs/project-scope.md).
