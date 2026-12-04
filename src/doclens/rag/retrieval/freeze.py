"""Verify a pre-evaluation snapshot before computing held-out metrics."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path


def verify_freeze(root, manifest_path):
    root = Path(root).resolve()
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    for relative, expected in manifest["files"].items():
        path = (root / relative).resolve()
        if not path.is_relative_to(root):
            raise ValueError("Frozen path escapes the project")
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen file changed or missing: {relative}")
    for name, expected in manifest["packages"].items():
        if version(name) != expected:
            raise ValueError(f"Frozen package version changed: {name}")
    return manifest
