"""Windowed local embeddings and exact cosine search for a small corpus."""
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import numpy as np

RETRIEVER_VERSION = "minilm-windows-v1"


def unit_vectors(values):
    values = np.asarray(values, dtype=np.float32)
    if values.ndim != 2 or not np.isfinite(values).all():
        raise ValueError("Embeddings must be a finite matrix")
    norms = np.linalg.norm(values, axis=1, keepdims=True)
    if not np.isfinite(norms).all() or (norms <= 0).any():
        raise ValueError("Zero embedding vector")
    return values / norms


class LocalEncoder:
    def __init__(self, config, model_dir, file_manifest):
        os.environ["HF_HOME"] = str(model_dir)
        os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        import torch
        torch.set_num_threads(config["torch_num_threads"])
        from sentence_transformers import SentenceTransformer
        self.config = config
        if file_manifest["model_id"] != config["model_id"] or file_manifest["revision"] != config["revision"]:
            raise ValueError("Model file manifest does not match configured revision")
        snapshot = Path(model_dir) / "minilm" / config["revision"]
        for item in file_manifest["files"]:
            if hashlib.sha256((snapshot / item["path"]).read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError(f"Model file checksum mismatch: {item['path']}")
        self.model = SentenceTransformer(str(snapshot), device="cpu", trust_remote_code=False, local_files_only=True)
        self.model.max_seq_length = config["max_seq_length"]
        dimension = getattr(self.model, "get_embedding_dimension", None) or self.model.get_sentence_embedding_dimension
        if dimension() != config["dimensions"]:
            raise ValueError("Unexpected model embedding dimension")
        self.signature = {"retriever": RETRIEVER_VERSION, "config": config,
                          "packages": {name: version(name) for name in ("sentence-transformers", "transformers", "torch", "numpy")}}

    def windows(self, text):
        tokenizer = self.model.tokenizer
        offsets = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True, truncation=False, verbose=False)["offset_mapping"]
        size, overlap = self.config["window_tokens"], self.config["window_overlap"]
        if not 0 <= overlap < size:
            raise ValueError("Invalid token window configuration")
        windows = []
        for start in range(0, len(offsets), size - overlap):
            stop = min(start + size, len(offsets))
            windows.append(text[offsets[start][0]:offsets[stop - 1][1]])
            if stop == len(offsets):
                break
        return windows

    def encode(self, texts):
        # Fail explicitly instead of allowing the library to truncate input.
        limit = self.model.max_seq_length
        for text in texts:
            if len(self.model.tokenizer.encode(text, add_special_tokens=True, truncation=False, verbose=False)) > limit:
                raise ValueError("Input exceeds model token limit; use windows or shorten query")
        return self.model.encode(texts, batch_size=16, normalize_embeddings=True,
                                 convert_to_numpy=True, show_progress_bar=False)


class SemanticIndex:
    def __init__(self, passages, encoder, cache_path=None):
        self.passages, self.encoder = list(passages), encoder
        ids = [p["id"] for p in self.passages]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate passage IDs")
        signature = json.dumps({"encoder": encoder.signature, "passages": self.passages}, sort_keys=True)
        self.fingerprint = hashlib.sha256(signature.encode("utf-8")).hexdigest()
        windows, owners = [], []
        for i, p in enumerate(self.passages):
            parts = encoder.windows(" ".join(p["headings"]) + "\n" + p["text"])
            if not parts:
                raise ValueError("Empty passage cannot be embedded")
            windows.extend(parts)
            owners.extend([i] * len(parts))
        self.owners = np.asarray(owners, dtype=np.int64)
        self.window_count = len(windows)
        self.cache_hit = False
        cache = Path(cache_path) if cache_path else None
        if cache and cache.exists():
            with np.load(cache, allow_pickle=False) as saved:
                if str(saved["fingerprint"].item()) == self.fingerprint:
                    self.vectors = unit_vectors(saved["vectors"])
                    if self.vectors.shape[0] != len(windows):
                        raise ValueError("Cache row count mismatch")
                    self.cache_hit = True
        if not self.cache_hit:
            self.vectors = unit_vectors(encoder.encode(windows)) if windows else np.empty((0, 0), dtype=np.float32)
            if len(self.vectors) != len(windows):
                raise ValueError("Encoder returned wrong number of vectors")
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                temporary = cache.with_suffix(".tmp")
                with temporary.open("wb") as stream:
                    np.savez_compressed(stream, fingerprint=self.fingerprint, vectors=self.vectors)
                temporary.replace(cache)
        self.query_cache = {}

    def search(self, query, top_k=5):
        if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
            raise ValueError("top_k must be a positive integer")
        if not query.strip() or not self.passages:
            return []
        if query not in self.query_cache:
            vectors = unit_vectors(self.encoder.encode([query]))
            if vectors.shape != (1, self.vectors.shape[1]):
                raise ValueError("Query embedding dimension mismatch")
            self.query_cache[query] = vectors[0]
        similarities = self.vectors @ self.query_cache[query]
        scores = np.full(len(self.passages), -np.inf)
        np.maximum.at(scores, self.owners, similarities)
        ranked = sorted(range(len(scores)), key=lambda i: (-scores[i], self.passages[i]["id"]))[:top_k]
        return [{"score": float(scores[i]), "passage": self.passages[i]} for i in ranked]


def load_semantic_index(root):
    from .dataset import read_jsonl
    root = Path(root)
    config = json.loads((root / "docs/models/minilm.json").read_text(encoding="utf-8"))
    file_manifest = json.loads((root / "docs/models/minilm-files.json").read_text(encoding="utf-8"))
    encoder = LocalEncoder(config, root / ".models", file_manifest)
    return SemanticIndex(read_jsonl(root / "data/processed/flask-passages.jsonl"), encoder,
                         root / "data/index/minilm-windows.npz")
