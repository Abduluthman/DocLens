"""Compare unchanged BM25, MiniLM, and a fixed RRF configuration on tuning only."""
import hashlib
import json
from pathlib import Path
from doclens.rag.retrieval.dataset import read_jsonl, validate_dataset
from doclens.rag.retrieval.evaluation import evaluate
from doclens.rag.retrieval.keyword import KeywordIndex
from doclens.rag.retrieval.hybrid import load_hybrid_index
from doclens.rag.retrieval.semantic import load_semantic_index

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    passages = ROOT / "data/processed/flask-passages.jsonl"
    questions_path = ROOT / "evaluation/datasets/tuning.jsonl"
    validate_dataset(ROOT / "evaluation/datasets", passages)
    questions = read_jsonl(questions_path)
    keyword = KeywordIndex.from_jsonl(passages)
    print("Loading the pinned local model and passage-vector cache...", flush=True)
    semantic = load_semantic_index(ROOT)
    hybrid = load_hybrid_index(ROOT, keyword, semantic)
    report = {
        "hybrid_settings": json.loads((ROOT / "docs/models/hybrid.json").read_text()),
        "split": "tuning", "passages_sha256": hashlib.sha256(passages.read_bytes()).hexdigest(),
        "questions_sha256": hashlib.sha256(questions_path.read_bytes()).hexdigest(),
        "semantic_settings": semantic.encoder.signature,
        "semantic_fingerprint": semantic.fingerprint, "window_count": semantic.window_count,
        "keyword_settings": {"version": "bm25-v1", "k1": keyword.k1, "b": keyword.b},
        "results": {name: [evaluate(index, questions, k) for k in (1, 3, 5)]
                    for name, index in (("keyword", keyword), ("semantic", semantic), ("hybrid", hybrid))},
    }
    output = ROOT / "evaluation/results/hybrid-comparison-tuning.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Embedded windows: {semantic.window_count}; passage cache reused: {semantic.cache_hit}")
    for name, runs in report["results"].items():
        for run in runs:
            print(f"{name} k={run['top_k']}: recall={run['mean_recall_at_k']:.3f}, MRR={run['mrr_at_k']:.3f}; unsupported matches={run['unsupported_with_results']}/{run['unsupported_count']}")
    print(f"Saved {output}")
