# Continuation handoff

Updated 9 December 2026. Read this before changing the answering pipeline. This handoff records project state, not permission to treat failed quality gates as passed.

## Mission and scope

Deliver one usable local question-to-evidence workflow for one user on the existing Windows computer, using the five pinned Flask 3.1.2 documents. Return supported text with inspectable sources or explicitly refuse when evidence is missing. Broader sources, uploads, history, accounts, hosting and new infrastructure are deferred. [Scope](project-scope.md) is authoritative; [roadmap](roadmap.md) lists release tasks.

## Read in this order

1. [Current status](implementation-status.md) and [retrospective](retrospective.md).
2. [Bounded answering comparison](experiments/generation/bounded-answering-decision-v1.md) and [retained review](../evaluation/reports/bounded-answering-decision-v1.json).
3. [Proposed model-constraint decision 0007](decisions/0007-local-model-constraint-review.md).
4. [Runtime guide](guides/local-generation-service.md), [API guide](guides/flask-api.md) and [browser guide](guides/browser-workspace.md) if touching those boundaries.

## Current facts that must not be lost

- The browser/API/retrieval/local-model path is implemented and real inference has run. This is not a missing-runtime implementation task.
- No approach has passed release-quality acceptance and no new candidate was promoted. The UI must remain unverified.
- The active default is server mode `generative` with prompt profile `grounded-v1`. Experimental modes are `extractive-v1`, `answerability-v1` and `quote-gate-v1`; `evidence-decision-v2` is a separate generative prompt profile. There is no browser mode selector.
- The active model is qwen3:1.7b, Q4_K_M, on Ollama 0.40.21. Exact installed identity is in `models/generation-local.json` and runtime checksums in `models/ollama-runtime.json`.
- The source corpus has 55 passages. BM25 remains the default. MiniLM and RRF experiments do not all need to ship.
- The scoped two-candidate cycle is exhausted: answerability-v1 got 2/4 supported and 4/4 unsupported correct; quote-gate-v1 got 3/4 supported and 4/4 unsupported correct. Decisive support was present for every supported screen question. No third strategy was tried.
- The owner delegated the eight development label judgments to the assistant. Do not ask for that same development approval again or call it independent human review. The final set still needs the review specified by scope, or an explicitly recorded change/delegation of that requirement.
- The 19-case follow-on regression stage was not run because neither screen passed. The fresh final 40-question acceptance set is untouched.
- qwen3:4b-instruct is only a proposed registry option. It has not been downloaded, installed, pinned or tested. There is no measured fit/quality winner for that replacement.

## Next work, in order

1. **Resolve the model constraint deliberately.** Keep the current product scope. Assess one local instruction-oriented replacement on the existing computer rather than start another prompt loop. Decision 0007 records qwen3:4b-instruct as a concrete option and the observed registry information; verify that information again before using a mutable tag. Record the decision/comparison procedure before any new trial.
2. **Check resources and compatibility before inference.** Recheck current RAM/disk, inspect the candidate's template and pin its full installed digest/quantization. Registry download size is not runtime memory. Retain CPU-only operation, current context/output/concurrency limits and resource guards; do not lower a guard to force loading. Do not assume the current raw ChatML/non-thinking adapter is correct for another model merely because its name starts with qwen3.
3. **Isolate the comparison.** Preserve `models/generation-local.json` and all historical reports. The current loader and evaluator read that config directly. Add a controlled experiment-config path or equivalent isolated configuration if needed, with strict identity checks; do not overwrite the default pin simply to run a comparison. `pull_local_model.py` records into the default configuration, so do not use it blindly for an alternative tag.
4. **Predeclare a single bounded model comparison.** Reuse exposed development cases; freeze the selected strategy, expected outcomes, actual source context, adapter/config changes and stop conditions. Measure correct supported responses, unsupported refusal, false refusals, latency and memory. A model replacement is a separate constraint decision, not a silently added third strategy in the exhausted cycle.
5. **Nominate only after evidence supports it.** A failed comparison requires an explicit scope/resource decision. Do not relabel source browsing as a completed assistant or tune indefinitely. A successful development comparison nominates a candidate, not a release.
6. **Then prepare the final gate.** Use the untouched 40-question set and review process in scope, with fixed criteria and recorded primary outcomes. After quality acceptance, complete the actual browser-to-model walkthrough, human core accessibility/usability review, clean local setup and demo/release checkpoint.

No download, model replacement or new inference is part of the documentation/publishing checkpoint that created this handoff.

## Safe restart checks

Run from the repository root; inspect changes before touching files. Do not reset or clean a user's worktree.

```powershell
git status --short
git log -1 --oneline
.\.venv\Scripts\python.exe -m pytest -q
node --test tests/browser/answer-contract.test.mjs
.\.venv\Scripts\python.exe scripts/check_docs.py
.\.venv\Scripts\python.exe scripts/check_local_generation.py
```

Node is optional development tooling. The readiness check requests no inference; a runtime-unavailable result means start the verified runtime with `scripts/serve_ollama.py` in a separate terminal, then check again. Do not spawn a second runtime over an active instance. `local_runtime.py check` starts/stops an owned temporary runtime and does not serve the browser afterwards. See [README setup](../README.md) for a fresh clone.

Latest recorded implementation results are 169 Python and seven Node tests passing. Recheck after actual changes, not by running expensive live evaluations as a substitute for unit checks. The 4 GiB readiness target and observed free-memory snapshots are not universal fit guarantees. Runtime state may have changed since the last session.

## Files and boundaries to inspect

| Responsibility | Location |
| --- | --- |
| Lazy Flask factory and service slot | `src/doclens/web/__init__.py`, `services.py` |
| Request validation and status envelopes | `src/doclens/web/routes.py` |
| Workspace/collection and literal rendering | `src/doclens/web/pages.py`, `templates/`, `static/workspace.js`, `static/answer-contract.mjs` |
| Default generated-answer assembly | `src/doclens/rag/generation/service.py`, `context.py`, `contracts.py` |
| Exact copying and bounded candidates | `src/doclens/rag/generation/extractive.py` |
| Two failed sufficiency strategies | `src/doclens/rag/generation/answerability.py` |
| Model identity, memory and local transport | `src/doclens/rag/generation/client.py`, `transport.py` |
| Live evaluation and matching-identity resumption | `scripts/evaluate_live_answers.py` |
| Fixed instruction controls | `scripts/check_instruction_following.py` |
| Source configuration and immutable retrieval freeze | `docs/corpus/`, `docs/models/`, `evaluation/frozen/retrieval-v1.json` |

## Preserve and interpret the evidence correctly

All 20 retrieval-freeze inputs must retain their recorded bytes, including pyproject.toml. `.gitattributes` intentionally disables text normalization. Never replace the original freeze to make a verification error disappear. A future experiment needs a new record, not a rewritten historical snapshot.

Retained reports under `evaluation/reports/` embed structured observations and original-run hashes. Some recorded raw paths refer to ignored local `evaluation/results/` files that will not exist in a fresh clone. Read the retained report rather than assuming those scratch files are required. Earlier implementation hashes describe the code at those historical runs; they are not expected to match every later implementation. The latest bounded plan pins its own generation code.

Old tuning/held-out, development and model-screen questions are exposed. Do not call another run on them new held-out validation. Do not silently retry quality failures. Original reports, datasets and configuration pins were preserved during documentation reorganisation. Local `.venv`, `.models`, caches, source downloads, generated passages, QA output and scratch reports stay ignored.

## Finish line

The remaining milestones are a viable candidate, final quality acceptance, local workflow/setup acceptance, and a documented repository checkpoint/demo. Only one approach needs to ship. Refer to scope for the exact acceptance criteria; a working page, correct citation identity or exact quotation does not by itself satisfy them.
