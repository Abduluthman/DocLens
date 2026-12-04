"""Run the frozen held-out comparison once; never overwrite its report."""
import hashlib
import json
from pathlib import Path
from doclens.rag.retrieval.dataset import read_jsonl, validate_dataset
from doclens.rag.retrieval.evaluation import evaluate
from doclens.rag.retrieval.freeze import verify_freeze
from doclens.rag.retrieval.keyword import KeywordIndex
from doclens.rag.retrieval.semantic import load_semantic_index
from doclens.rag.retrieval.hybrid import load_hybrid_index

ROOT = Path(__file__).resolve().parents[1]
FREEZE = ROOT / "evaluation/frozen/retrieval-v1.json"
OUTPUT = ROOT / "evaluation/results/held-out-retrieval-v1.json"

if __name__ == "__main__":
    if OUTPUT.exists():
        raise SystemExit("Held-out report already exists; inspect it rather than overwrite it. This holdout is now exposed.")
    frozen = verify_freeze(ROOT, FREEZE)
    validate_dataset(ROOT / "evaluation/datasets", ROOT / "data/processed/flask-passages.jsonl")
    questions = read_jsonl(ROOT / "evaluation/datasets/held_out.jsonl")
    keyword = KeywordIndex.from_jsonl(ROOT / "data/processed/flask-passages.jsonl")
    print("Verified freeze. Loading pinned local embeddings for the held-out comparison...", flush=True)
    semantic = load_semantic_index(ROOT)
    hybrid = load_hybrid_index(ROOT, keyword, semantic)
    report = {
        "freeze_id": frozen["id"], "freeze_sha256": hashlib.sha256(FREEZE.read_bytes()).hexdigest(),
        "split": "held_out", "selection_before_evaluation": frozen["selection_before_evaluation"],
        "label_review": frozen["label_review"], "question_count": len(questions),
        "semantic_fingerprint": semantic.fingerprint, "window_count": semantic.window_count,
        "results": {name: [evaluate(index, questions, k) for k in frozen["cutoffs"]]
                    for name, index in (("keyword", keyword), ("semantic", semantic), ("hybrid", hybrid))},
        "interpretation": "One exposed holdout from a small agent-reviewed dataset. Further changes driven by these results require new independent evaluation data for a new final claim.",
    }
    # Check again after scoring so a concurrent file/config edit cannot pass unnoticed.
    verify_freeze(ROOT, FREEZE)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    for name, runs in report["results"].items():
        for run in runs:
            print(f"{name} k={run['top_k']}: recall={run['mean_recall_at_k']:.3f}, MRR={run['mrr_at_k']:.3f}; unsupported with matches={run['unsupported_with_results']}/{run['unsupported_count']}")
    print(f"Saved {OUTPUT}")
