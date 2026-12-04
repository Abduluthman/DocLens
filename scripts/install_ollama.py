"""Install a verified, pinned, project-local CPU Ollama runtime on Windows."""
import hashlib
import json
from pathlib import Path
import shutil
from urllib.request import Request, urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "v0.40.21"
EXPECTED_SHA256 = "fa72024c5efea1161a595d09838e045f2a100feb8ab0c01f4d5b3c9d92c64130"
URL = f"https://github.com/ollama/ollama/releases/download/{VERSION}/ollama-windows-amd64.zip"

if __name__ == "__main__":
    archive = ROOT / ".models/runtime-downloads" / f"ollama-{VERSION}.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    expected_size = 1742541101
    temporary = archive.with_suffix(".download")
    if archive.exists() and archive.stat().st_size < expected_size:
        if temporary.exists():
            raise ValueError("Two partial archives exist; inspect before resuming")
        archive.replace(temporary)
    if not archive.exists():
        if temporary.exists() and temporary.stat().st_size:
            count = min(2**20, temporary.stat().st_size)
            with urlopen(Request(URL, headers={"User-Agent": "DocLens", "Range": f"bytes=0-{count-1}"}), timeout=60) as response:
                prefix = response.read()
            with temporary.open("rb") as stream:
                if prefix != stream.read(count):
                    raise ValueError("Partial archive prefix mismatch")
        while (temporary.stat().st_size if temporary.exists() else 0) < expected_size:
            offset = temporary.stat().st_size if temporary.exists() else 0
            stop = min(offset + 32 * 2**20, expected_size) - 1
            request = Request(URL, headers={"User-Agent": "DocLens", "Range": f"bytes={offset}-{stop}"})
            with urlopen(request, timeout=60) as response:
                if response.status != 206 or response.headers.get("Content-Range") != f"bytes {offset}-{stop}/{expected_size}":
                    raise ValueError("Unexpected range response; refusing to append")
                data = response.read()
            if len(data) != stop - offset + 1:
                raise ValueError("Incomplete archive range; rerun to resume")
            with temporary.open("ab") as output:
                output.write(data)
            print(f"Runtime archive: {temporary.stat().st_size / 2**20:.0f}/{expected_size / 2**20:.0f} MiB", flush=True)
        temporary.replace(archive)
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("Runtime archive checksum mismatch; do not execute it")
    destination = ROOT / ".models/runtime/ollama" / VERSION
    destination.mkdir(parents=True, exist_ok=True)
    records = []
    with zipfile.ZipFile(archive) as bundle:
        for item in bundle.infolist():
            name = item.filename.replace("\\", "/")
            if item.is_dir():
                continue
            # Retain the executable and common/CPU libraries, excluding optional GPU subtrees.
            if not (name == "ollama.exe" or (name.startswith("lib/ollama/") and name.count("/") == 2)
                    or name.startswith("lib/ollama/cpu")):
                continue
            path = (destination / name).resolve()
            if not path.is_relative_to(destination.resolve()):
                raise ValueError("Unsafe archive path")
            path.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(item) as source, path.open("wb") as output:
                shutil.copyfileobj(source, output, length=2**20)
            with path.open("rb") as stream:
                sha = hashlib.file_digest(stream, "sha256").hexdigest()
            records.append({"path": name, "sha256": sha, "bytes": path.stat().st_size})
            print(f"Installed {name}", flush=True)
    if not (destination / "ollama.exe").is_file():
        raise ValueError("Runtime executable missing")
    manifest = {"release": VERSION, "source_url": URL, "archive_sha256": digest,
                "installation": str(destination.relative_to(ROOT)).replace("\\", "/"),
                "scope": "CPU runtime; optional GPU library subtrees excluded", "files": records}
    (ROOT / "docs/models/ollama-runtime.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Runtime installed and verified; model is not loaded")
