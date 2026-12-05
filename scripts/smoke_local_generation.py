"""Small live integration check, not a held-out quality benchmark."""
import hashlib
import json
from pathlib import Path
from doclens.rag.generation.service import load_answer_service
from doclens.rag.generation.smoke import run_smoke_cases

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    report = {
        "scope": "Live integration smoke cases; exposed examples, not an independent benchmark. Citation identity and response status do not prove factual support.",
        "config_sha256": hashlib.sha256((ROOT / "docs/models/generation-local.json").read_bytes()).hexdigest(),
        **run_smoke_cases(load_answer_service(ROOT)),
    }
    output = ROOT / "evaluation/results/local-generation-smoke.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Saved diagnostic report: {output}")
    raise SystemExit(0 if report["summary"]["status"] == "passed" else 1)
