"""Download the pinned corpus and verify each file before saving it."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs" / "corpus" / "flask.json"


def download_corpus():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    destination = ROOT / "data" / "raw" / "flask"
    destination.mkdir(parents=True, exist_ok=True)
    for item in manifest["files"]:
        target = destination / item["filename"]
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == item["sha256"]:
            print(f"Verified existing {item['filename']}")
            continue
        request = Request(item["download_url"], headers={"User-Agent": "DocLens-learning-project"})
        with urlopen(request, timeout=30) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != item["sha256"]:
            raise ValueError(f"Checksum mismatch: {item['filename']}; nothing saved")
        content.decode("utf-8")
        target.write_bytes(content)
        print(f"Downloaded and verified {item['filename']}")


if __name__ == "__main__":
    download_corpus()
