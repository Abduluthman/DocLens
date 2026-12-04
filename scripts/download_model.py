"""Download only the pinned MiniLM inference files; verify upstream hashes."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
FILES = ["1_Pooling/config.json", "README.md", "config.json", "config_sentence_transformers.json",
         "model.safetensors", "modules.json", "sentence_bert_config.json", "special_tokens_map.json",
         "tokenizer.json", "tokenizer_config.json", "vocab.txt"]


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "DocLens"}), timeout=60) as response:
        return response.read()


if __name__ == "__main__":
    config = json.loads((ROOT / "docs/models/minilm.json").read_text())
    model, revision = config["model_id"], config["revision"]
    metadata = json.loads(fetch(f"https://huggingface.co/api/models/{model}/revision/{revision}?blobs=true"))
    upstream = {item["rfilename"]: item for item in metadata["siblings"]}
    destination = ROOT / ".models" / "minilm" / revision
    for name in FILES:
        (destination / name).parent.mkdir(parents=True, exist_ok=True)
    def download(name):
        item = upstream[name]
        target = destination / name
        data = target.read_bytes() if target.exists() else fetch(f"https://huggingface.co/{model}/resolve/{revision}/{name}")
        sha = hashlib.sha256(data).hexdigest()
        if "lfs" in item:
            valid = sha == item["lfs"]["sha256"]
        else:
            valid = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == item["blobId"]
        if not valid:
            raise ValueError(f"Upstream hash mismatch: {name}")
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_bytes(data)
        temporary.replace(target)
        print(f"Verified {name}: {len(data)} bytes", flush=True)
        return {"path": name, "sha256": sha, "bytes": len(data)}
    with ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(download, FILES))
    manifest = {"model_id": model, "revision": revision, "files": records}
    (ROOT / "docs/models/minilm-files.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Saved pinned model files in {destination}")
