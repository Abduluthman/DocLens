import hashlib
import json
import pytest
from doclens.rag.retrieval.dataset import validate_dataset


def write_fixture(tmp_path, change=None):
    passages = [{"id": "a", "text": "one source", "source_url": "https://example.org/a"},
                {"id": "b", "text": "other source", "source_url": "https://example.org/b"}]
    path = tmp_path / "passages.jsonl"
    path.write_text("".join(json.dumps(p) + "\n" for p in passages))
    files = {}
    for split, p in zip(("tuning", "held_out"), passages):
        q = {"id": split, "question": "question " + split, "split": split,
             "answerable": True, "reference_answer": "answer", "review_note": "checked",
             "relevant_passage_ids": [p["id"]], "source_urls": [p["source_url"]],
             "evidence": [{"passage_id": p["id"], "anchor": p["text"]}]}
        if change:
            change(split, q)
        file = tmp_path / f"{split}.jsonl"
        file.write_text(json.dumps(q) + "\n")
        files[file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
    (tmp_path / "manifest.json").write_text(json.dumps({"passages_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "files": files}))
    return path


def test_valid_dataset(tmp_path):
    path = write_fixture(tmp_path)
    assert validate_dataset(tmp_path, path)["held_out"] == {"count": 1, "supported": 1}


def test_invalid_evidence_anchor(tmp_path):
    def change(split, q):
        q["evidence"][0]["anchor"] = "invented evidence"
    path = write_fixture(tmp_path, change)
    with pytest.raises(ValueError, match="anchor"):
        validate_dataset(tmp_path, path)


def test_cross_split_question_leakage(tmp_path):
    def change(split, q):
        q["question"] = "Same question"
    path = write_fixture(tmp_path, change)
    with pytest.raises(ValueError, match="duplicate"):
        validate_dataset(tmp_path, path)


def test_changed_snapshot_is_rejected(tmp_path):
    path = write_fixture(tmp_path)
    path.write_text("changed")
    with pytest.raises(ValueError, match="snapshot"):
        validate_dataset(tmp_path, path)


def test_support_passage_leakage(tmp_path):
    def change(split, q):
        if split == "held_out":
            q["relevant_passage_ids"] = ["a"]
            q["source_urls"] = ["https://example.org/a"]
            q["evidence"] = [{"passage_id": "a", "anchor": "one source"}]
    path = write_fixture(tmp_path, change)
    with pytest.raises(ValueError, match="overlap"):
        validate_dataset(tmp_path, path)


def test_unsupported_question_cannot_have_answer(tmp_path):
    def change(split, q):
        q["answerable"] = False
    path = write_fixture(tmp_path, change)
    with pytest.raises(ValueError, match="Unsupported"):
        validate_dataset(tmp_path, path)
