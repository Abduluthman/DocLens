# Learning stage: a broader evaluation dataset

Historical experiment/development record. Stage-specific observations below are preserved; use [current status](../../implementation-status.md) and [handoff](../../handoff.md) for today's state.

Historical development-stage notes below. The frozen held-out comparison is now complete; see [the held-out report](frozen-held-out-review.md) and [current implementation status](../../implementation-status.md).

## Why this stage matters

The original five supported questions were useful for checking the pipeline, but too narrow for judging retrieval quality. We have now authored 30 questions with reference answers and source-linked support. Labels were reviewed by the coding assistant against the pinned source text; independent human review is still pending. Automated checks confirm evidence consistency, not that every reference answer is semantically correct.

## The split

| Split | Total | Supported | Unsupported |
| --- | --- | --- | --- |
| Tuning | 20 | 15 | 5 |
| Held-out | 10 | 8 | 2 |

The seven previously measured seed questions are included in tuning, not added as another seven questions. `starter-questions.jsonl` is retained as historical input for reproducing the previous report. Do not concatenate it with the new files.

The new questions cover exact API names, paraphrased requests, behaviors, and unsupported requests. One tuning question needs both fixture construction and the explanation that a test client needs no live server; it has two supporting passage labels.

Held-out questions were selected before examining their retrieval results and use labeled support passages absent from the tuning labels. Both splits still search the same five documents. This is a question/support-passage split, not a document-level holdout or a statistical guarantee of independence. The original seed performance was already known when we designed this expansion. The new held-out scores have not been computed during this stage.

## How evidence was attached

For each supported question, read the original source and its extracted passage, write a reference answer, and record passage IDs, immutable source URLs, and short evidence anchors. For unsupported questions, record why the required information is absent and leave the reference answer and evidence empty. Framework defaults cannot establish the private configuration of a DocLens deployment.

Anchors are matched with whitespace normalization so source line wrapping does not create false failures. Labels are selected evidence, not exhaustive judgments of every possibly relevant passage. A future human review may add other valid labels. Keep a versioned change record if labels change.

## Integrity checks without scoring

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset.py
```

The validator checks dataset and passage fingerprints, unique question IDs and exact normalized question text, source URLs, support IDs, evidence anchors, split fields, and consistent answerability labels. It rejects overlapping labeled support passages across splits. These checks cannot detect every semantic paraphrase leak or prove the correctness of an answer.

The manifest pins the two dataset file hashes and the passage snapshot. If extraction or labels change, review the affected evidence before deliberately updating the manifest; do not update hashes just to bypass a failure.

## Evaluate tuning by default

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_retrieval.py
# Equivalent: --split tuning
# Reproduce the historical seven-question run: --split seed
```

The default now selects tuning, validates dataset integrity, and writes `evaluation/results/keyword-tuning.json`. It never combines tuning and held-out results. The CLI permits an explicit `--split held_out` for the later frozen comparison, but we have not run it now. Reading held-out source labels to validate them is different from examining search ranks and changing the retriever in response.

## Observed tuning results

| k | Mean recall@k | MRR@k |
| --- | --- | --- |
| 1 | 0.700 | 0.733 |
| 3 | 0.933 | 0.833 |
| 5 | 0.933 | 0.833 |

Recall averages the fraction of labeled passages retrieved for each supported question. MRR scores only the rank of the first relevant passage. They can now differ even at k=1 because one question has two labels. For that question, retrieving only one label gives recall 0.5, even if it is first.

The labeled evidence for q10 (changing several configuration settings in one operation) was absent from the first five results. The implementation and question were left unchanged; this is a useful paraphrase case for the semantic comparison.

All five unsupported tuning questions retrieved keyword matches. This is not successful abstention; an answerability or generation layer remains to be built. These results are a tuning diagnostic, not held-out accuracy, and are not directly comparable with the older five-supported-question average.

## What remains

Independent human review of the labels is pending. The set is still small and authored around a narrow documentation collection, so broad quality claims would be premature. Keep the BM25 implementation and these question wordings fixed for the upcoming semantic comparison rather than editing questions to improve scores.

Next, choose an embedding model and build a semantic retriever over the same 55 passages. Use tuning results for decisions, record model/version and parameters, freeze the compared configurations, then run each on the held-out split once for a report. Any changes driven by those results make that split part of development; a fresh holdout would then be needed for a new final claim.
