# Learning notes: environment and source collection

This guide follows the learning sequence; completed stage walkthroughs are historical. Read [the retrospective](../retrospective.md) for consolidated findings and [handoff](../handoff.md) for the next task.

## 1. Isolate Python dependencies

`python -m venv .venv` creates a project-specific interpreter environment. Using `.\.venv\Scripts\python.exe` explicitly avoids depending on shell activation or changing PowerShell execution policy.

`python -m pip install -e ".[dev]"` installs DocLens in editable mode and includes the `dev` extra from `pyproject.toml`. Editable means Python imports our source files directly, so source edits take effect without reinstalling the package.

`requirements-dev.txt` records exact installed application and test dependency versions from this Windows/Python 3.12 environment. It is a version snapshot, not a cross-platform, hash-verified lockfile. Recreate the environment with:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
.\.venv\Scripts\python.exe -m pytest -q
```

## 2. Preserve evidence before transforming it

A corpus is the document collection the application is allowed to search. Our manifest pins a small Flask source collection to one Git commit. A SHA-256 checksum acts as a content fingerprint: a changed file produces a different digest. It checks byte identity, not factual correctness or relevance.

We retain the original sources and their license. Later we can compare extracted passages with these originals and trace citations back to exact source versions.

## 3. Questions and passage extraction

First write a few questions and locate their supporting text manually. Then parse the source structure into passages while preserving code, headings, and document IDs. Inspect the output before introducing embeddings. This allows us to distinguish extraction failures from retrieval or model failures.

Try: Why create the Flask application inside a function? Find the supporting section in the downloaded application factories document. Also try a question outside the selected corpus, such as how to configure Kubernetes autoscaling. Our eventual assistant should recognize that its documents do not provide that evidence.

## Sandbox installation note

The first editable install failed because setuptools interpreted braces in the sandbox temporary path as variable substitution. A retry uses `.build-tmp/` inside the project for TEMP and TMP in that shell process. This is an environment workaround, not a dependency change. If the same error occurs:

```powershell
New-Item -ItemType Directory -Force .build-tmp | Out-Null
$env:TEMP = (Resolve-Path .build-tmp).Path
$env:TMP = $env:TEMP
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Passage extraction

Continue with [the extraction walkthrough](passage-extraction.md), which explains the implemented splitter, evidence questions, checks, and limitations.

## Keyword retrieval

Continue with [the keyword retrieval walkthrough](../experiments/retrieval/keyword-baseline.md) for BM25 scoring and interpretation of the seed evaluation results.

## Expanded evaluation dataset

Continue with [dataset design](../experiments/retrieval/dataset-design.md) for source labels, split integrity, and the difference between tuning and held-out evaluation.

## Semantic retrieval

Continue with [the semantic retrieval walkthrough](../experiments/retrieval/semantic-comparison.md) for embeddings, cosine similarity, token windows, local caching, and comparison discipline.

## Hybrid retrieval

Continue with [reciprocal rank fusion](../experiments/retrieval/hybrid-comparison.md) for rank-based combination, score explanations, and the measured outcome.

## Frozen evaluation and overall progress

Read [the held-out experiment](../experiments/retrieval/frozen-held-out-review.md) for the freeze procedure and its findings, then [implementation status](../implementation-status.md) for the complete plan and remaining application work.

## Local generation selection and contracts

Read [the hardware-based selection](../experiments/generation/initial-model-selection.md) and [answer contract](answer-contract.md). Notice the separation between model output, reference validation, application-owned citations, and HTTP handling.

## Local service implementation

Read [the generation-service walkthrough](local-generation-service.md) for bounded raw prompts, whole-passage selection, source mapping, operational failures, runtime setup, and the difference between unit tests and live acceptance.

## Flask boundary and dependency injection

Read [the API walkthrough](flask-api.md) to understand lazy service construction, injected tests, input limits, process-local concurrency control, and business outcomes versus operational errors.

## Connected browser workspace

Read [the workspace walkthrough](browser-workspace.md) for Jinja templates, shared design assets, request state, plain-text rendering, citation validation, cancellation limits, and controlled browser acceptance without inference.
