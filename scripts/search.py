"""Inspect ranked keyword, semantic, or hybrid passage search results."""
import argparse
import json
from pathlib import Path
from doclens.rag.retrieval.keyword import KeywordIndex

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--retriever", choices=["keyword", "semantic", "hybrid"], default="keyword")
    args = parser.parse_args()
    if args.top_k < 1:
        parser.error("--top-k must be positive")
    if args.retriever == "semantic":
        from doclens.rag.retrieval.semantic import load_semantic_index
        index = load_semantic_index(ROOT)
    elif args.retriever == "hybrid":
        from doclens.rag.retrieval.hybrid import load_hybrid_index
        index = load_hybrid_index(ROOT)
        if args.top_k > index.candidate_depth:
            parser.error("--top-k exceeds the configured hybrid candidate depth")
    else:
        index = KeywordIndex.from_jsonl(ROOT / "data/processed/flask-passages.jsonl")
    # JSON output is ASCII-safe on Windows terminals and preserves full evidence.
    print(json.dumps(index.search(args.query, args.top_k), indent=2))
