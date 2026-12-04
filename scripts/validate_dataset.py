"""Check dataset integrity without inspecting retrieval performance."""
import json
from pathlib import Path
from doclens.rag.retrieval.dataset import validate_dataset

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    print(json.dumps(validate_dataset(ROOT / "evaluation/datasets", ROOT / "data/processed/flask-passages.jsonl"), indent=2))
