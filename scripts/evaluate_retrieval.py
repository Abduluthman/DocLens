"""Evaluate keyword retrieval on an explicitly selected question split."""
import argparse
import hashlib
import json
from pathlib import Path
from doclens.rag.retrieval.keyword import KeywordIndex, RETRIEVER_VERSION
from doclens.rag.retrieval.evaluation import evaluate
from doclens.rag.retrieval.dataset import validate_dataset

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate a selected split; held_out is for a frozen final comparison")
    parser.add_argument("--split", choices=["seed", "tuning", "held_out"], default="tuning")
    args = parser.parse_args()
    passage_path = ROOT / "data/processed/flask-passages.jsonl"
    filename = "starter-questions.jsonl" if args.split == "seed" else f"{args.split}.jsonl"
    question_path = ROOT / "evaluation/datasets" / filename
    if args.split != "seed":
        validate_dataset(ROOT / "evaluation/datasets", passage_path)
    index = KeywordIndex.from_jsonl(passage_path)
    questions = [json.loads(line) for line in question_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    report = {
        "retriever": RETRIEVER_VERSION, "k1": index.k1, "b": index.b,
        "fields": ["headings", "text"], "tokenizer": "lowercase ASCII alphanumeric and underscores; unique query terms; no stemming or stopwords",
        "passage_count": len(index.passages),
        "passages_sha256": hashlib.sha256(passage_path.read_bytes()).hexdigest(),
        "questions_sha256": hashlib.sha256(question_path.read_bytes()).hexdigest(),
        "scope": f"{args.split} split; selected supporting labels, not exhaustive relevance judgments",
        "dataset_file": filename,
        "evaluations": [evaluate(index, questions, k) for k in (1, 3, 5)],
    }
    output_name = "keyword-baseline.json" if args.split == "seed" else f"keyword-{args.split}.json"
    output = ROOT / "evaluation/results" / output_name
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for run in report["evaluations"]:
        print(f"k={run['top_k']}: recall={run['mean_recall_at_k']:.3f}, MRR={run['mrr_at_k']:.3f}; unsupported with results={run['unsupported_with_results']}/{run['unsupported_count']}")
    print(f"Saved report: {output}")
