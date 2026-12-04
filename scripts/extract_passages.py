"""Extract source-linked passages from the pinned local corpus."""
from pathlib import Path
from doclens.rag.ingestion.passages import extract_corpus

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    output = ROOT / "data/processed/flask-passages.jsonl"
    passages = extract_corpus(ROOT / "docs/corpus/flask.json", ROOT / "data/raw/flask", output)
    print(f"Extracted {len(passages)} passages to {output}")
    print(f"Oversized passages (>1600 characters): {sum(len(p['text']) > 1600 for p in passages)}")
