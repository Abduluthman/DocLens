"""Ask using BM25 evidence and the installed local generator."""
import argparse
import json
from pathlib import Path
from doclens.rag.generation.errors import GenerationError
from doclens.rag.generation.service import load_answer_service

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    args = parser.parse_args()
    try:
        response = load_answer_service(ROOT).ask(args.question)
    except GenerationError as error:
        response = {"status": "error", "answer": None, "citations": [], "evidence": [],
                    "error": {"code": error.code, "message": str(error)}}
    except ValueError as error:
        response = {"status": "error", "answer": None, "citations": [], "evidence": [],
                    "error": {"code": "invalid_question", "message": str(error)}}
    print(json.dumps(response, indent=2))
    raise SystemExit(1 if response["status"] == "error" else 0)
