# Script index

Run from the repository root with `.\.venv\Scripts\python.exe`. Scripts are operational/development tools, not extra product features. [Handoff](../docs/handoff.md) explains the next task; [scope](../docs/project-scope.md) defines the boundary.

| Task | Scripts | Notes |
| --- | --- | --- |
| Source setup | `download_corpus.py`, `extract_passages.py` | Pinned collection and 55 source-linked passages; generated files stay local |
| Retrieval | `search.py`, `validate_dataset.py`, `evaluate_retrieval.py` | Default BM25; tuning is the ordinary evaluation split |
| Optional retrieval experiments | `download_model.py`, `compare_retrieval.py` | MiniLM embeddings and fixed RRF; not required for the default app |
| Historical freeze | `freeze_retrieval.py`, `evaluate_held_out.py` | Original freeze must not be replaced; held-out split is now exposed |
| Runtime setup | `install_ollama.py`, `pull_local_model.py` | Downloads/records the configured runtime/model; model pull can update default pins |
| Persistent local runtime | `serve_ollama.py` | Keep running while the ordinary browser or ask CLI uses it |
| Managed session | `local_runtime.py` | pull/check/smoke/ask runs in an owned temporary server session and then stops it |
| Readiness | `check_local_generation.py` | Checks identity/RAM/loaded state without inference |
| Direct question | `ask.py` | Uses an already-running runtime; requests real inference |
| Live smoke | `smoke_local_generation.py` | Integration observations, not a final quality benchmark |
| Live answering evaluation | `evaluate_live_answers.py` | Real HTTP/model calls, named modes, raw reports, identity-checked resume and no overwrite |
| Instruction controls | `check_instruction_following.py` | Two fixed local inference controls, not an answer-quality candidate |
| Runtime design assets | `sync_design_assets.py` | Copies the approved runtime subset from design-kit; review adoption changes |
| Documentation links | `check_docs.py` | Offline local-link/anchor checks; no model or network |

Live evaluation modes are generative, extractive-v1, answerability-v1 and quote-gate-v1. Only generative uses the named generative prompt profiles. Experimental sufficiency modes have fixed instruction identities; neither passed the latest development screen. See [bounded comparison](../docs/experiments/generation/bounded-answering-decision-v1.md).

Generated evaluation outputs go under ignored `evaluation/results/`. Reviewed, self-contained records belong under `evaluation/reports/`. Preserve original outputs, do not replace the freeze, and do not run inference scripts as part of ordinary unit verification. Use `--help` for arguments before an operational run.
