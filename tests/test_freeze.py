import hashlib
import json
import pytest
from doclens.rag.retrieval.freeze import verify_freeze


def test_frozen_content_verified_and_change_rejected(tmp_path):
    source = tmp_path / "source.txt"
    source.write_text("original")
    freeze = tmp_path / "freeze.json"
    freeze.write_text(json.dumps({"files": {"source.txt": hashlib.sha256(source.read_bytes()).hexdigest()}, "packages": {}}))
    assert verify_freeze(tmp_path, freeze)["files"]
    source.write_text("edited")
    with pytest.raises(ValueError, match="changed"):
        verify_freeze(tmp_path, freeze)


def test_missing_file_rejected(tmp_path):
    freeze = tmp_path / "freeze.json"
    freeze.write_text(json.dumps({"files": {"missing": "hash"}, "packages": {}}))
    with pytest.raises(ValueError, match="missing"):
        verify_freeze(tmp_path, freeze)


def test_package_drift_rejected(tmp_path):
    freeze = tmp_path / "freeze.json"
    freeze.write_text(json.dumps({"files": {}, "packages": {"pytest": "0.0.0"}}))
    with pytest.raises(ValueError, match="version changed"):
        verify_freeze(tmp_path, freeze)


def test_path_escape_rejected(tmp_path):
    freeze = tmp_path / "freeze.json"
    freeze.write_text(json.dumps({"files": {"../outside.txt": "hash"}, "packages": {}}))
    with pytest.raises(ValueError, match="escapes"):
        verify_freeze(tmp_path, freeze)
