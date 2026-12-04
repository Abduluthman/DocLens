# Scripts

`download_corpus.py` downloads or verifies the pinned Flask source collection described in `docs/corpus/flask.json`. Run it with the project virtual environment from the repository root. `extract_passages.py` creates source-linked JSONL passages from the verified local collection. `search.py` rebuilds an in-memory keyword index and returns passages. `evaluate_retrieval.py` measures the seed retrieval baseline. Generated-answer evaluation is not implemented yet.

`validate_dataset.py` checks the expanded dataset without scoring. `evaluate_retrieval.py --split tuning` evaluates the development split (default); `--split seed` reproduces the historical run. Held-out evaluation is reserved for a later frozen comparison.

`download_model.py` fetches and hash-verifies the pinned model files. `search.py --retriever semantic` searches with local embeddings; its default remains keyword. `compare_retrieval.py` compares both retrievers on tuning only and caches passage-window vectors.

`search.py --retriever hybrid` applies the fixed RRF configuration. `compare_retrieval.py` now evaluates keyword, semantic, and hybrid and writes `hybrid-comparison-tuning.json`; historical two-way report files are retained.

`freeze_retrieval.py` recorded the original retrieval-v1 experiment and refuses to overwrite it. `evaluate_held_out.py` validates that freeze, evaluates the held-out split, and refuses to overwrite its existing report. The completed report is retained under `evaluation/reports/`. Changes to frozen source files or dependencies require a new experiment record.

Local generation: `install_ollama.py` installs the hash-verified project runtime; `serve_ollama.py` serves in a user terminal; `pull_local_model.py` obtains model weights without inference. `local_runtime.py pull|check|smoke|ask` manages an isolated server session. `ask.py` uses the service with an already-running runtime. Readiness and smoke reports are generated under ignored `evaluation/results/`. Real live-generation checks remain pending RAM readiness.
