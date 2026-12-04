import re
from types import SimpleNamespace
import pytest
np = pytest.importorskip("numpy")
from doclens.rag.retrieval.semantic import SemanticIndex, LocalEncoder, unit_vectors


class FakeEncoder:
    signature = {"test_model": "v1"}
    def __init__(self):
        self.calls = 0
    def windows(self, text):
        return text.strip().split("|")
    def encode(self, texts):
        self.calls += 1
        vectors = {"first": [2, 0], "second": [0, 3], "third": [0.8, 0.6], "query": [0, 2]}
        return [vectors[text] for text in texts]


def passages():
    return [{"id": "a", "headings": [], "text": "first|second"},
            {"id": "b", "headings": [], "text": "third"}]


def test_cosine_max_pooling_keeps_unique_passage_ids():
    index = SemanticIndex(passages(), FakeEncoder())
    hits = index.search("query")
    assert [h["passage"]["id"] for h in hits] == ["a", "b"]
    assert hits[0]["score"] == pytest.approx(1)
    assert hits[1]["score"] == pytest.approx(0.6)
    assert index.window_count == 3


def test_cache_reuse_and_source_invalidation(tmp_path):
    path = tmp_path / "vectors.npz"
    first = SemanticIndex(passages(), FakeEncoder(), path)
    encoder = FakeEncoder()
    reused = SemanticIndex(passages(), encoder, path)
    assert reused.cache_hit
    assert encoder.calls == 0
    assert reused.search("query")[0]["score"] == pytest.approx(first.search("query")[0]["score"])
    changed = passages()
    changed[0]["text"] = "first"
    rebuilt = SemanticIndex(changed, encoder, path)
    assert not rebuilt.cache_hit
    assert rebuilt.window_count == 2


def test_empty_queries_ties_and_invalid_input():
    encoder = FakeEncoder()
    assert SemanticIndex([], encoder).search("query") == []
    data = [{"id": pid, "headings": [], "text": "first"} for pid in ["z", "a"]]
    index = SemanticIndex(data, encoder)
    assert index.search("  ") == []
    assert [h["passage"]["id"] for h in index.search("query")] == ["a", "z"]
    with pytest.raises(ValueError):
        index.search("query", 0)
    with pytest.raises(ValueError, match="Duplicate"):
        SemanticIndex([data[0], data[0]], encoder)


@pytest.mark.parametrize("vectors", [[[0, 0]], [[float("nan"), 1]], [1, 2]])
def test_reject_invalid_vectors(vectors):
    with pytest.raises(ValueError):
        unit_vectors(vectors)


def test_token_windows_cover_tail_and_overlap():
    encoder = object.__new__(LocalEncoder)
    encoder.config = {"window_tokens": 3, "window_overlap": 1}
    def tokenizer(text, **kwargs):
        return {"offset_mapping": [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]}
    encoder.model = SimpleNamespace(tokenizer=tokenizer)
    assert encoder.windows("a b c d e f g") == ["a b c", "c d e", "e f g"]


def test_overlong_query_is_rejected_before_model_truncation():
    encoder = object.__new__(LocalEncoder)
    tokenizer = SimpleNamespace(encode=lambda text, **kwargs: [0] * 8)
    encoder.model = SimpleNamespace(tokenizer=tokenizer, max_seq_length=5)
    with pytest.raises(ValueError, match="token limit"):
        encoder.encode(["overlong query"])
