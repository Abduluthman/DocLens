import pytest
from doclens.rag.retrieval.hybrid import HybridIndex


class StubIndex:
    def __init__(self, order, passages=None, scores=None):
        self.order = order
        self.passages = passages if passages is not None else [{"id": p, "text": p} for p in "abc"]
        self.scores = scores or {}
        self.depths = []
    def search(self, query, top_k):
        self.depths.append(top_k)
        return [{"passage": {"id": p}, "score": self.scores.get(p, 1)} for p in self.order[:top_k]]


def test_formula_consensus_unique_results_and_fixed_candidate_depth():
    lexical, semantic = StubIndex(["a", "b"]), StubIndex(["c", "b"])
    index = HybridIndex(lexical, semantic, rank_constant=60, candidate_depth=2)
    result = index.search("query", 2)
    assert result[0]["passage"]["id"] == "b"
    assert result[0]["score"] == pytest.approx(2 / 62)
    assert result[0]["component_ranks"] == {"keyword": 2, "semantic": 2}
    assert result[1]["passage"]["id"] == "a"
    index.search("query", 1)
    assert lexical.depths == semantic.depths == [2, 2]


def test_raw_child_score_scales_do_not_change_fusion():
    first = HybridIndex(StubIndex(["a", "b"]), StubIndex(["b", "a"])).search("query")
    second = HybridIndex(StubIndex(["a", "b"], scores={"a": 1e9, "b": 1e8}), StubIndex(["b", "a"], scores={"a": -1e9})).search("query")
    assert first == second


def test_empty_child_and_empty_query():
    index = HybridIndex(StubIndex([]), StubIndex(["b"]))
    assert index.search("query")[0]["score"] == pytest.approx(1 / 61)
    assert index.search(" ") == []
    assert HybridIndex(StubIndex([]), StubIndex([])).search("query") == []


def test_mismatched_snapshots_rejected():
    with pytest.raises(ValueError, match="snapshot"):
        HybridIndex(StubIndex([]), StubIndex([], passages=[{"id": "a", "text": "changed"}]))


@pytest.mark.parametrize("constant,depth", [(0, 10), (60, 0), (True, 10), (1.5, 10)])
def test_invalid_settings(constant, depth):
    with pytest.raises(ValueError):
        HybridIndex(StubIndex([]), StubIndex([]), constant, depth)


def test_invalid_cutoff_and_duplicate_child_results():
    index = HybridIndex(StubIndex(["a", "a"]), StubIndex([]), candidate_depth=2)
    with pytest.raises(ValueError, match="top_k"):
        index.search("query", 3)
    with pytest.raises(ValueError, match="Duplicate"):
        index.search("query", 2)
