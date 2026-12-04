"""Reciprocal rank fusion over the unchanged lexical and semantic indexes."""
import json
from pathlib import Path


def positive_integer(value):
    return type(value) is int and value > 0


class HybridIndex:
    def __init__(self, keyword, semantic, rank_constant=60, candidate_depth=10):
        if not positive_integer(rank_constant) or not positive_integer(candidate_depth):
            raise ValueError("rank_constant and candidate_depth must be positive integers")
        self.indexes = {"keyword": keyword, "semantic": semantic}
        self.passages = list(keyword.passages)
        canonical = {p["id"]: p for p in self.passages}
        if len(canonical) != len(self.passages):
            raise ValueError("Duplicate passage IDs")
        other = {p["id"]: p for p in semantic.passages}
        if len(other) != len(semantic.passages) or canonical != other:
            raise ValueError("Both retrievers must use the same passage snapshot")
        self.by_id = canonical
        self.rank_constant, self.candidate_depth = rank_constant, candidate_depth

    def search(self, query, top_k=5):
        if not positive_integer(top_k) or top_k > self.candidate_depth:
            raise ValueError("Require 1 <= top_k <= candidate_depth")
        if not query.strip() or not self.passages:
            return []
        scores, ranks = {}, {}
        for name, index in self.indexes.items():
            seen = set()
            hits = index.search(query, self.candidate_depth)
            if len(hits) > self.candidate_depth:
                raise ValueError("Child returned more than candidate_depth hits")
            for rank, hit in enumerate(hits, 1):
                pid = hit["passage"]["id"]
                if pid in seen or pid not in self.by_id:
                    raise ValueError("Duplicate or unknown child result ID")
                seen.add(pid)
                scores[pid] = scores.get(pid, 0.0) + 1.0 / (self.rank_constant + rank)
                ranks.setdefault(pid, {})[name] = rank
        ordered = sorted(scores, key=lambda pid: (-scores[pid], pid))[:top_k]
        return [{"score": scores[pid], "passage": self.by_id[pid], "component_ranks": ranks[pid]} for pid in ordered]


def load_hybrid_index(root, keyword=None, semantic=None):
    from .keyword import KeywordIndex
    from .semantic import load_semantic_index
    root = Path(root)
    config = json.loads((root / "docs/models/hybrid.json").read_text(encoding="utf-8"))
    if config["version"] != "rrf-v1" or config["weights"] != "equal":
        raise ValueError("Unsupported hybrid configuration")
    keyword = keyword if keyword is not None else KeywordIndex.from_jsonl(root / "data/processed/flask-passages.jsonl")
    semantic = semantic if semantic is not None else load_semantic_index(root)
    return HybridIndex(keyword, semantic, config["rank_constant"], config["candidate_depth"])
