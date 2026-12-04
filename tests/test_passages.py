import hashlib
import json
import pytest
from doclens.rag.ingestion.passages import extract_corpus, split_rst


def test_code_stays_together_and_source_lines_match():
    source = "Title\n=====\n\nIntro.\n\nExample::\n\n    first()\n\n    second()\n\nAfter code.\n"
    passages = list(split_rst(source, target_chars=10))
    code = [p for p in passages if "first()" in p[3]]
    assert len(code) == 1
    assert "second()" in code[0][3]
    assert code[0][0] == ["Title"]
    for _, start, end, text in passages:
        assert text == "\n".join(source.splitlines()[start - 1:end])


def test_nested_headings_and_no_heading_inside_code():
    source = "Title\n=====\n\nSection\n-------\n\n.. code-block:: text\n\n    Fake\n    ----\n\nNext\n----\n\nBody"
    passages = list(split_rst(source))
    assert passages[0][0] == ["Title", "Section"]
    assert "    Fake\n    ----" in passages[0][3]
    assert passages[1][0] == ["Title", "Next"]


def test_reproducible_ids_license_exclusion_and_checksum_failure(tmp_path):
    raw = b"Title\n=====\n\nSome evidence.\n"
    (tmp_path / "source.rst").write_bytes(raw)
    manifest = {"commit": "abc", "release": "1", "files": [
        {"kind": "documentation", "id": "source", "filename": "source.rst", "sha256": hashlib.sha256(raw).hexdigest(), "source_url": "https://example.org/source"},
        {"kind": "license", "filename": "not-present"}]}
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    output = tmp_path / "passages.jsonl"
    first = extract_corpus(path, tmp_path, output)
    assert len(first) == 1
    assert first == extract_corpus(path, tmp_path, output)
    original = output.read_bytes()
    (tmp_path / "source.rst").write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum"):
        extract_corpus(path, tmp_path, output)
    assert output.read_bytes() == original
