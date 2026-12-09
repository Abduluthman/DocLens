# Experiment index

These walkthroughs preserve the development sequence, including failures. They are historical evidence rather than a list of features that all need to ship. Current decisions are in [status](../implementation-status.md), [scope](../project-scope.md) and [handoff](../handoff.md).

## Retrieval

| Experiment | Finding / purpose |
| --- | --- |
| [Keyword baseline](retrieval/keyword-baseline.md) | Inspectable BM25 retrieval and initial evidence questions |
| [Dataset design](retrieval/dataset-design.md) | 30 source-reviewed questions, tuning/held-out split and label limits |
| [Semantic comparison](retrieval/semantic-comparison.md) | MiniLM windows/cache and tuning comparison |
| [Hybrid comparison](retrieval/hybrid-comparison.md) | Equal-weight reciprocal rank fusion did not beat BM25 on tuning |
| [Frozen held-out review](retrieval/frozen-held-out-review.md) | Small frozen comparison; now exposed, not a future unopened holdout |

## Local answering

| Experiment | Finding / purpose |
| --- | --- |
| [Initial model selection](generation/initial-model-selection.md) | Historical hardware/setup decision; installed state has since changed |
| [Initial live review](generation/initial-live-review.md) | Seven real requests; structural success did not establish factual support |
| [Prompt candidate v2](generation/prompt-candidate-v2.md) | One refusal improved, contradictions/unsupported answers persisted |
| [Extractive selection v1](generation/extractive-selection-v1.md) | Exact copying passed, unsupported-question refusal failed |
| [Development label review](generation/development-label-review-v1.md) | Eight exposed cases; assistant judgments under owner delegation |
| [Bounded answering decision](generation/bounded-answering-decision-v1.md) | Both remaining strategies screened; false refusals prevented nomination |

The [evaluation index](../../evaluation/README.md) identifies the corresponding data, frozen inputs and self-contained JSON reports. Those files have not been renamed or rewritten by documentation cleanup.
