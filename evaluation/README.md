# Evaluation records

This directory preserves separate evidence for retrieval, model integration, source copying and semantic answerability. Read [the consolidated retrospective](../docs/retrospective.md) and [current handoff](../docs/handoff.md) before starting another experiment.

## Directory roles

- `datasets/`: versioned questions/expectations and the original retrieval split manifest. Historical sets are exposed.
- `frozen/retrieval-v1.json`: immutable 20-file/package snapshot of the original retrieval comparison.
- `reports/`: retained JSON records with procedures, expectations, observations, hashes and review limits. These are preserved evidence, including failures.
- `results/`: ignored scratch/live output. Referenced original raw paths may not exist in a fresh clone; retained reports embed the important structured observations.

## Retained rounds

| Round | Dataset / report | Interpretation |
| --- | --- | --- |
| Retrieval development and frozen review | `datasets/tuning.jsonl`, `held_out.jsonl`, `manifest.json`; [retrieval-v1-held-out.json](reports/retrieval-v1-held-out.json) | 30 questions: 20 tuning, 10 held-out. Labels assistant-reviewed; holdout now exposed |
| Local setup | [local-generation-setup.json](reports/local-generation-setup.json) | Identity/resource setup observations, not answer quality |
| Initial live answering | [generation-acceptance-v1.json](reports/generation-acceptance-v1.json) | 7 real HTTP responses; semantic gate failed |
| Prompt candidate | [generation-candidate-v2-plan.json](reports/generation-candidate-v2-plan.json), [generation-candidate-v2.json](reports/generation-candidate-v2.json) | 19 new real requests; no promotion |
| Extractive selection | [extractive-v1-plan.json](reports/extractive-v1-plan.json), [extractive-v1.json](reports/extractive-v1.json) | 19 exact copies; 0/9 unsupported refusals |
| Instruction controls | [instruction-following-audit-v1.json](reports/instruction-following-audit-v1.json) | 2 direct control calls passed; no semantic guarantee |
| Bounded sufficiency decision | [bounded-answering-decision-v1-plan.json](reports/bounded-answering-decision-v1-plan.json), [bounded-answering-decision-v1.json](reports/bounded-answering-decision-v1.json) | 16 real HTTP responses; both candidates failed supported-case screen |

The `starter-questions.jsonl` seed is included in tuning and must not be counted again. The later generation/transfer/extractive datasets and `answering-decision-development-v1.json` support the corresponding plans above. The eight development judgments were delegated to the assistant; this is not independent human review. The final fresh 40-question release set remains untouched.

## Interpretation rules

A high retrieval score does not prove answerability. Correct source identity does not prove claim support. Exact copying does not prove relevance. Report supported correctness, unsupported refusal, false refusal, source relevance, context coverage, errors and timing separately. These small selected sets do not establish general accuracy or significance.

Plans precede generation; outputs are not automatically retried until passing. Preserve original reports and the original freeze. A quality-influenced final set becomes exposed regression data; use fresh data for a new final claim. Never relabel a code/config drift as the historical experiment having passed.

## Commands

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset.py
.\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --split tuning
```

These measure/check retrieval, not generated answers. `evaluate_held_out.py` reproduces an already-exposed frozen comparison and refuses to overwrite its generated output. See [retrieval procedure](../docs/experiments/retrieval/frozen-held-out-review.md).

`scripts/evaluate_live_answers.py` makes real HTTP/local-model requests. Use a new output path for each run. Resume requires matching dataset, corpus, config, mode/prompt and implementation identities, and carries earlier status failures forward. Exit 1 means incomplete/operational failure; exit 2 means expected-status mismatch; exit 0 still requires semantic source review. Current run/config files were not changed during the documentation cleanup. See [the script index](../scripts/README.md) and [answering procedures](../docs/experiments/README.md).
