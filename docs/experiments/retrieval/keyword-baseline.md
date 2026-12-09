# Learning stage: keyword retrieval baseline

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

Historical seed-stage report. The default evaluator now uses the expanded tuning split; see [dataset design](dataset-design.md) for current results.

## Implemented components

- `src/doclens/rag/retrieval/keyword.py`: an in-memory BM25 index and search method.
- `src/doclens/rag/retrieval/evaluation.py`: passage-level retrieval metrics with relevance-label validation.
- `scripts/search.py`: inspect ranked source passages from the terminal.
- `scripts/evaluate_retrieval.py`: evaluate the seed set and save a reproducible JSON report.

This is lexical search, not semantic search or answer generation. No model, API key, new dependency, persistent database, or Flask endpoint was added. Each CLI invocation rebuilds a small in-memory index from the JSONL passage file. This is cheap for 55 passages; a larger corpus may require a persistent search engine.

## Try it

From the project root:

```powershell
.\.venv\Scripts\python.exe scripts/search.py "Which application factory names does the flask command detect automatically?" --top-k 3
.\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --split seed
.\.venv\Scripts\python.exe -m pytest -q
```

Search prints scores and full source passage records as JSON. The score is a ranking signal, not a probability or an answer-confidence value. No overlapping tokens gives an empty result list; overlapping tokens do not prove answerability.

## How the index works

1. Combine each passage's headings and body into one searchable field, without a special heading boost.
2. Lowercase and extract ASCII letters, digits, and underscores. For example, `.venv` becomes `venv`, while `create_app` stays one token. No stemming, synonym expansion, or stopword removal is used.
3. Count term occurrences and passage lengths. Build postings: each token maps to the passages containing it and its frequency in each.
4. Tokenize the question identically, count each query term once, and score only passages containing matching terms.
5. Sort by decreasing score, breaking ties by passage ID, and return up to k matches with their original metadata intact.

## Why BM25

BM25 discounts words appearing in many passages, rewards repeated matching terms with diminishing returns, and adjusts for passage length. It gives us a small inspectable baseline before introducing embeddings.

For each distinct query term t and passage d:

```text
IDF(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))
contribution = IDF(t) * tf(t,d) * (k1 + 1)
               / (tf(t,d) + k1 * (1 - b + b * length(d) / average_length))
score = sum of contributions for matching query terms
```

N is the number of passages; df counts passages containing the term; tf counts its occurrences within a passage. Our initial settings are k1=1.2 and b=0.75, with no tuning sweep. This implementation uses exact token counts and is not intended to reproduce all Lucene analyzer or scoring details.

Reference: https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables

## What evaluation measures

Recall@k is the fraction of labeled relevant passages retrieved in the first k results, averaged over answerable questions. Each seed question currently has one labeled passage, so recall here is equivalent to the proportion of questions with that passage in the first k results.

MRR@k averages the reciprocal rank of the first labeled relevant passage (rank 1 contributes 1, rank 2 contributes 0.5, no hit within k contributes 0). It rewards putting useful evidence near the top.

Unsupported questions are excluded from these relevance metrics. Their result lists are inspected separately. They are not counted as successful abstentions: this retriever does not implement an answerability detector.

The evaluator rejects missing or stale passage labels, conflicting answerability labels, and duplicate question IDs rather than silently reporting misleading scores.

## Observed seed results

| Cutoff | Mean recall | MRR |
| --- | --- | --- |
| 1 | 0.80 | 0.80 |
| 3 | 1.00 | 0.90 |
| 5 | 1.00 | 0.90 |

The labeled evidence ranked first for q01, q02, q03, and q05, and second for q04. For q04, the related Nesting Blueprints section ranked above My First Blueprint. We have not changed the question wording or added scoring rules to force this example to rank first.

Both unsupported questions returned keyword matches. For example, a private deployment API-key question retrieved public configuration documentation. Retrieval supplies candidates, not proof that an answer exists. A universal score threshold would need separate calibration; none is claimed here.

## Reproduction metadata

- Retriever: `bm25-v1`; passages: 55
- Passage JSONL SHA-256: `e72e93928e209821bdcedf0ea7e6aa6b9e6687b9d200e07ad9b4f8c5e2e05707`
- Question JSONL SHA-256: `9de55d0264ad5f5b92508a02553870418895574dc461cdc10d686fb3bb061def`

Full per-question ranks, scores, sources, settings, and hashes are in `evaluation/results/keyword-baseline.json` (generated and ignored by Git). Running the evaluation script recreates it.

## Verification and limits

Eight tests passed: the existing application/extraction checks plus tests of the BM25 formula, length normalization, identifier tokenization, heading search, empty/unknown queries, tie ordering, cutoff-sensitive metrics, and stale labels. A second evaluation run produced byte-identical report content.

These are seven tuning examples, with only five supported questions and one labeled passage each. Relevant alternative passages may be unlabeled. There is no held-out result, generated-answer correctness score, calibrated abstention, latency benchmark, or evidence of production readiness. Keyword matching can miss paraphrases and morphological variants; retained Sphinx markup can also affect scores.

## Next step and why

Expand and review the question set before tuning search or comparing embedding models. Include paraphrases, exact API names, multiple relevant passages, and unsupported questions across the collection's topics. Reserve a held-out subset that does not drive design decisions. Then compare semantic retrieval with this unchanged baseline on the same passages and metrics. This will tell us whether a new model improves evidence retrieval rather than merely adding complexity.
