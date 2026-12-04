"""Run the verified project-local Ollama server in the foreground (Ctrl+C stops it)."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def runtime_environment():
    config = json.loads((ROOT / "docs/models/generation-local.json").read_text(encoding="utf-8"))
    env = os.environ.copy()
    env.update(config["server_environment"])
    env["OLLAMA_MODELS"] = str(ROOT / ".models/ollama")
    env["OLLAMA_CONTEXT_LENGTH"] = str(config["options"]["num_ctx"])
    return env


def verified_executable():
    manifest = json.loads((ROOT / "docs/models/ollama-runtime.json").read_text(encoding="utf-8"))
    directory = ROOT / manifest["installation"]
    for item in manifest["files"]:
        path = directory / item["path"]
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != item["sha256"]:
                raise ValueError(f"Runtime file checksum mismatch: {item['path']}")
    return directory / "ollama.exe"


if __name__ == "__main__":
    print("Serving only on 127.0.0.1:11434; cloud disabled; no model loaded until requested", flush=True)
    raise SystemExit(subprocess.call([str(verified_executable()), "serve"], env=runtime_environment()))
