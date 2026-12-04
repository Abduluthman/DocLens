import math
import pytest
from doclens.rag.retrieval.keyword import KeywordIndex, tokenize
from doclens.rag.retrieval.evaluation import evaluate


def passage(pid, text, headings=None):
    return {"id": pid, "text": text, "headings": headings or [], "source_url": "https://example.org/" + pid}


def test_formula_and_length_normalization():
    index = KeywordIndex([passage("short", "factory"), passage("long", "factory unrelated filler")])
    results = index.search("factory")
    expected = math.log(1 + 0.5 / 2.5) * 2.2 / (1 + 1.2 * (0.25 + 0.75 * 1 / 2))
    assert results[0]["passage"]["id"] == "short"
    assert results[0]["score"] == pytest.approx(expected)


def test_identifiers_headings_and_duplicate_query_terms():
    assert tokenize(".venv CREATE_APP current_app()") == ["venv", "create_app", "current_app"]
    index = KeywordIndex([passage("one", "body", ["create_app"])])
    assert index.search("create_app") == index.search("create_app create_app")
    assert index.search("create_app")[0]["passage"]["id"] == "one"


def test_empty_unknown_and_deterministic_ties():
    assert KeywordIndex([]).search("anything") == []
    index = KeywordIndex([passage("z", "factory"), passage("a", "factory")])
    assert index.search("!?") == []
    assert index.search("unknown") == []
    assert [h["passage"]["id"] for h in index.search("factory")] == ["a", "z"]
    with pytest.raises(ValueError):
        index.search("factory", 0)
    with pytest.raises(ValueError):
        KeywordIndex([passage("a", "x"), passage("a", "y")])


def test_metrics_use_only_supported_questions_and_cutoff():
    index = KeywordIndex([passage("a", "factory"), passage("b", "factory")])
    questions = [
        {"id": "yes", "question": "factory", "answerable": True, "relevant_passage_ids": ["b"]},
        {"id": "no", "question": "factory secret", "answerable": False, "relevant_passage_ids": []},
    ]
    first = evaluate(index, questions, 1)
    assert first["mean_recall_at_k"] == 0
    assert first["mrr_at_k"] == 0
    assert first["unsupported_with_results"] == 1
    second = evaluate(index, questions, 2)
    assert second["mean_recall_at_k"] == 1
    assert second["mrr_at_k"] == 0.5
    questions[0]["relevant_passage_ids"] = ["missing"]
    with pytest.raises(ValueError, match="Stale"):
        evaluate(index, questions)
