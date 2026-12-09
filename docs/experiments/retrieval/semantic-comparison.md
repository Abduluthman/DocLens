# Learning stage: semantic retrieval

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

Historical development-stage notes below. The frozen held-out comparison is now complete; see [the held-out report](frozen-held-out-review.md) and [current implementation status](../../implementation-status.md).

## From keywords to embeddings

An embedding is a numeric representation learned from text. Our model maps text to 384 numbers. Similar meanings can produce nearby vectors even when the wording differs. This is a hypothesis to test on our corpus, not a guarantee that semantic retrieval beats keyword search.

BM25 counts matching terms. The semantic baseline compares normalized vectors using cosine similarity. For unit-length vectors, a dot product equals cosine similarity. Similarity is not a probability that a passage answers a question.

## Selected model and settings

`docs/models/minilm.json` pins sentence-transformers/all-MiniLM-L6-v2 to an exact repository revision and records the settings. It runs on CPU with four PyTorch threads; no API key or paid inference service is used. Run `scripts/download_model.py` once with network access. It downloads only the required inference files, verifies upstream Git-blob or LFS hashes, and records SHA-256 hashes in `docs/models/minilm-files.json`. Model files live under `.models/`, which is ignored by Git. Runtime loading verifies those files and uses offline-only mode.

The upstream model card identifies 384-dimensional embeddings, an Apache-2.0 license, and a 256-token input limit. A token is a tokenizer unit, not necessarily a word or a character. A 1,600-character passage may still exceed this limit.

References:
- https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html

## Avoid silently truncating the evidence

The encoder combines headings and body, gets tokenizer character offsets, and creates windows of up to 220 tokens with 32-token overlap. Each window is checked against the model limit including special tokens before encoding. An overlong query fails explicitly rather than silently truncating. Original passage text and IDs are unchanged.

A passage gets the maximum similarity among its windows. This allows a match anywhere in the passage while returning a unique passage result with its original citation. It can favor passages with more windows and does not prove that all parts of a multi-part question are supported. Heading text appears in the combined input's first window; later windows retain passage metadata but do not repeat the heading text.

## Building and searching the index

`LocalEncoder` loads the pinned model and computes vectors. `SemanticIndex` normalizes them and compares them to the normalized query vector. Exact brute-force comparison is sufficient for 55 passages; we do not need an approximate vector database yet.

The cache at `data/index/minilm-windows.npz` stores passage-window vectors and a fingerprint of all passage records, model configuration, retriever version, and recorded library versions. It is loaded without pickle. Changed settings or passages rebuild the cache. Within one process, repeated identical questions reuse query embeddings.

## Installation

Semantic dependencies are an optional project extra, so keyword retrieval can still run without the ML stack. In the project virtual environment, install the CPU backend first, then the extra:

```powershell
.\.venv\Scripts\python.exe -m pip install --no-compile "torch>=2.6,<3" --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install --no-compile -e ".[dev,semantic]"
```

The local sandbox may need the TEMP/TMP workaround described in the earlier learning notes. The CPU backend and ML libraries are much larger dependencies than Flask.

## Commands

```powershell
.\.venv\Scripts\python.exe scripts/download_model.py
.\.venv\Scripts\python.exe scripts/search.py "How can I change several configuration settings at once?" --retriever semantic --top-k 3
.\.venv\Scripts\python.exe scripts/compare_retrieval.py
.\.venv\Scripts\python.exe -m pytest -q
```

The comparison command only evaluates tuning. It records both retrievers' parameters, input hashes, semantic library versions, model revision, window count, per-question ranks, and metrics in `evaluation/results/retrieval-comparison-tuning.json`.

## Comparison discipline

Use the unchanged 55 passages, unchanged BM25 parameters, and the same tuning labels and k values. Do not edit questions to improve a model's score. Unsupported queries may still return high-ranked passages for either retriever. There is no calibrated abstention or generated answer in this stage.

Keep held-out retrieval results unopened while making design choices. These small, agent-reviewed labels still need independent human review. Later, freeze configurations before comparing held-out performance.

## Dependency snapshot

`requirements-semantic.txt` records the exact installed versions on Windows/Python 3.12.1, including the CPU PyTorch build. It adds the official CPU wheel index for reproduction. It is a platform-specific version snapshot, not a universal or hash-verified package lock. Keep `requirements-dev.txt` for the smaller original environment.

The comparison command has since been extended to three retrievers and now writes `hybrid-comparison-tuning.json`; see [the hybrid stage](hybrid-comparison.md). The table below preserves the original two-way measurements.

## Measured tuning comparison

The real pinned model produced **97 windows for 55 passages**. These runs used the same questions, passage IDs, labels, and k values as the unchanged keyword baseline.

| k | BM25 mean recall | MiniLM mean recall | BM25 MRR | MiniLM MRR |
| --- | --- | --- | --- | --- |
| 1 | 0.700 | 0.600 | 0.733 | 0.600 |
| 3 | 0.933 | 0.733 | 0.833 | 0.656 |
| 5 | 0.933 | 0.800 | 0.833 | 0.672 |

BM25 performed better on the selected labels overall. MiniLM recovered q10's labeled configuration-update passage at rank 4, where BM25 missed it within five results. It also moved q04 and q16 from rank 2 to rank 1, but missed the labeled evidence for q01, q02, and q13 within five results. We did not change the question text, model settings, or relevance labels to improve these scores.

Both retrievers returned candidates for all five unsupported tuning questions. Semantic similarity does not establish that the requested fact is present.

The labels are small, agent-authored, and not exhaustive. Alternative valid evidence can be unlabeled, and independent human review is pending. These results measure retrieval against the current labels, not general answer accuracy or universal model quality. Held-out retrieval performance remains unmeasured.

## Verification

- 22 tests passed, including cosine ranking, unique passage pooling, empty queries, deterministic ties, invalid vectors, cache invalidation, window overlap/tail coverage, and explicit rejection of overlong input.
- Dependency checks found no broken requirements.
- A second real-model comparison reused the vector cache and reproduced the displayed metrics without the first-run warnings. Cache fingerprint and window count are recorded in the report; floating-point scores need not be byte-identical across platforms.
- All 11 downloaded model inference/support files were hash-verified. The local runtime uses the recorded snapshot in offline mode.

## What the result changes

Keep BM25 as the stronger measured baseline. The fact that MiniLM recovers some different evidence makes rank fusion a reasonable next experiment, not a guaranteed improvement. Compare a hybrid on tuning with both unchanged baselines; do not add raw BM25 and cosine scores, because they use different scales. Decide and freeze configurations before opening held-out results. Generated answers and a Flask query interface come after this retrieval work.
