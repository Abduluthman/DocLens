# Evaluation

Current question set: 30 questions in `datasets/tuning.jsonl` (20) and `datasets/held_out.jsonl` (10). There are 23 supported and seven unsupported questions overall. Independent human label review is pending; evidence was source-reviewed by the coding assistant.

`datasets/manifest.json` pins dataset and passage hashes. `datasets/starter-questions.jsonl` is the historical seven-question seed subset, already included in tuning. Do not count it again.

Read [dataset design and results](../docs/evaluation-dataset.md) for split rules, limitations, commands, and metric definitions.

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset.py
.\.venv\Scripts\python.exe scripts/evaluate_retrieval.py --split tuning
```

Generated reports go to `results/` and are ignored by Git. The historical report can be reproduced with `--split seed`. The held-out option must be selected explicitly and is reserved for comparing frozen retrieval configurations; its frozen retrieval performance has now been measured; see the report below.

A high retrieval score does not prove that an answer is correct or that unsupported questions are handled safely. Answer generation and abstention evaluation remain separate future work.

## Semantic comparison

After installing semantic dependencies and downloading the pinned model, run `scripts/compare_retrieval.py`. It now compares BM25, local MiniLM, and fixed equal-weight RRF on tuning only, writing `results/hybrid-comparison-tuning.json`. The earlier two-way results remain in `results/retrieval-comparison-tuning.json`. See [the walkthrough](../docs/semantic-retrieval.md).

Read [hybrid results](../docs/hybrid-retrieval.md) for the three-way experiment. BM25 remains the stronger provisional baseline; the frozen held-out comparison is complete; see below.

## Frozen held-out evaluation completed

The pre-evaluation snapshot is `frozen/retrieval-v1.json`. The retained report is `reports/retrieval-v1-held-out.json`. Read [procedure, results, and limits](../docs/held-out-evaluation.md). The split is now exposed; do not describe future changes as newly held-out-validated on the same questions. `evaluate_held_out.py` refuses to overwrite an existing generated report. `freeze_retrieval.py` refuses to replace the original freeze. Source or package changes invalidate verification of this historical snapshot.
