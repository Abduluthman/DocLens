# Learning stage: hybrid retrieval with reciprocal rank fusion

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

Historical development-stage notes below. The frozen held-out comparison is now complete; see [the held-out report](frozen-held-out-review.md) and [current implementation status](../../implementation-status.md).

## Why combine ranks

Our tuning comparison showed that BM25 was stronger overall, but MiniLM recovered some different evidence. Their raw scores have different scales: a BM25 score and a cosine similarity cannot be meaningfully added without an explicit calibration method. Reciprocal rank fusion (RRF) combines result positions instead.

Reference: https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion

## Formula and initial settings

For each passage, add `1 / (rank_constant + rank)` from every child list containing it. Ranks start at 1. A missing passage contributes zero from that list. We use equal child weights, rank_constant=60, and candidate_depth=10, recorded in `docs/models/hybrid.json` before measuring hybrid results. This is one initial experiment, not a parameter sweep or an optimized setting.

For example, a passage at rank 1 in only one list scores 1/61 (about 0.0164). A passage at rank 2 in both lists scores 2/62 (about 0.0323). Consensus can promote the second passage. It can also demote evidence uniquely found by one retriever, so fusion is not guaranteed to improve results.

The rank constant controls how quickly the contribution falls with rank. The candidate depth limits how far into each child result list fusion looks. We keep that depth at 10 for all final cutoffs: asking for one result does not secretly change the fusion pool compared with asking for five. Requests beyond the configured candidate depth fail explicitly.

## Code responsibilities

- `HybridIndex` checks that both indexes use the same passage snapshot, requests each child's first ten results, joins by passage ID, sums rank contributions, and sorts the fused results.
- Source IDs and citation metadata come from the shared original passages. A passage appears only once in the final output.
- `component_ranks` explains each fused result. Missing child names mean that child supplied no candidate contribution.
- Ties are broken deterministically by passage ID.
- Empty query handling matches our existing retrievers. Child duplicates, unknown IDs, mismatched snapshots, and invalid settings fail explicitly.

No model, dependency, source document, question, passage boundary, BM25 setting, or MiniLM setting was changed for this experiment.

## Try it

From the project root, using the existing semantic environment and downloaded model:

```powershell
.\.venv\Scripts\python.exe scripts/search.py "How can I change several configuration settings at once?" --retriever hybrid --top-k 3
.\.venv\Scripts\python.exe scripts/compare_retrieval.py
.\.venv\Scripts\python.exe -m pytest -q
```

The search command still defaults to keyword retrieval. The comparison now evaluates keyword, semantic, and hybrid retrieval on tuning only and writes `evaluation/results/hybrid-comparison-tuning.json`. The previous two-way report remains in `retrieval-comparison-tuning.json` rather than being overwritten.

The report records settings, input hashes, model revision and library versions, semantic cache fingerprint, window count, per-question metrics, and hybrid component ranks. Generated reports remain ignored by Git; the command reproduces them.

## Interpretation boundaries

A fused score is a ranking score, not answer confidence. Both children can agree on irrelevant evidence. Unsupported questions still need a separate evidence/answerability assessment. The tuning set is small, its labels were checked by the coding assistant, and independent human review is pending. Alternative valid evidence may be unlabeled. Held-out retrieval results remain unopened during this experiment.

## Measured tuning results

| k | BM25 recall | MiniLM recall | Hybrid recall | BM25 MRR | MiniLM MRR | Hybrid MRR |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.700 | 0.600 | 0.700 | 0.733 | 0.600 | 0.733 |
| 3 | 0.933 | 0.733 | 0.800 | 0.833 | 0.656 | 0.767 |
| 5 | 0.933 | 0.800 | 0.867 | 0.833 | 0.672 | 0.780 |

The equal-weight hybrid did not improve over BM25 on the selected tuning labels. At k=5, mean recall was 0.867 for hybrid versus 0.933 for BM25; MiniLM alone scored 0.800. At k=1 the hybrid matched BM25's aggregate metrics, but matching an aggregate does not mean every question has the same result.

Per-question inspection showed q04 improving from rank 2 to rank 1, q13 dropping from rank 2 to rank 5, and q01 losing its labeled passage from the first five results despite BM25 ranking it first. q10 remained outside the hybrid first five, even though MiniLM alone found it at rank 4. This is a concrete failure of the initial consensus-based configuration, not evidence that all hybrid methods fail.

All five unsupported tuning queries returned candidates for every retriever. No method here has demonstrated abstention.

We did not sweep weights, increase candidate depth, edit questions, or change labels after seeing this result. Keyword remains the CLI default and our provisional retrieval choice. The hybrid remains available as a measured experiment, rather than silently replacing a stronger baseline.

## Verification and next step

All 31 tests passed. New checks cover the fusion formula, consensus promotion, deduplication, candidate-depth consistency across cutoffs, independence from raw score scales, deterministic ties, empty child results, input validation, and mismatched passage snapshots. Real-model comparison reused the existing vector cache. The keyword and semantic per-question results and both input hashes matched the previous two-way report exactly.

Before the final comparison, freeze the retriever configurations and dataset snapshot. Then evaluate the candidates on held-out questions without adapting them to those results. Independent human label review remains pending and must be disclosed if we report results before that review. Once retrieval is selected, add answer generation with citations and an explicit insufficient-evidence workflow.
