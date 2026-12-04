"""Record the current retrieval experiment before held-out evaluation."""
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
from doclens.rag.retrieval.dataset import validate_dataset

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evaluation/frozen/retrieval-v1.json"

if __name__ == "__main__":
    if OUTPUT.exists() or (ROOT / "evaluation/results/held-out-retrieval-v1.json").exists():
        raise SystemExit("Freeze or held-out report already exists; refusing to replace experiment history")
    validate_dataset(ROOT / "evaluation/datasets", ROOT / "data/processed/flask-passages.jsonl")
    paths = list((ROOT / "src/doclens/rag/retrieval").glob("*.py"))
    paths += [ROOT / name for name in [
        "scripts/freeze_retrieval.py", "scripts/evaluate_held_out.py", "scripts/compare_retrieval.py",
        "docs/models/minilm.json", "docs/models/minilm-files.json", "docs/models/hybrid.json",
        "docs/corpus/flask.json", "data/processed/flask-passages.jsonl",
        "evaluation/datasets/manifest.json", "evaluation/datasets/tuning.jsonl",
        "evaluation/datasets/held_out.jsonl", "pyproject.toml", "requirements-semantic.txt",
    ]]
    snapshot = {
        "id": "retrieval-v1", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "selection_before_evaluation": {"retriever": "keyword", "top_k": 5,
            "reason": "BM25 had strongest selected-label tuning recall@5; semantic and equal-weight hybrid were retained as comparison candidates."},
        "cutoffs": [1, 3, 5], "primary_metric": "mean passage recall@5 on supported questions",
        "label_review": "Agent source review completed; independent human review pending. Labels are not exhaustive.",
        "policy": "Do not retune candidates on held-out results. New development driven by these results needs fresh independent evaluation data for a new final claim.",
        "files": {str(path.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(path.read_bytes()).hexdigest()
                  for path in sorted(paths)},
        "packages": {name: version(name) for name in ("sentence-transformers", "transformers", "torch", "numpy", "scikit-learn", "scipy")},
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(snapshot, indent=2) + "\n")
    print(f"Recorded pre-evaluation freeze: {OUTPUT}")
