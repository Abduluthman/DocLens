"""Small live integration check, not a held-out quality benchmark."""
import hashlib
import json
from pathlib import Path
from time import perf_counter
from doclens.rag.generation.errors import GenerationError
from doclens.rag.generation.service import load_answer_service

ROOT=Path(__file__).resolve().parents[1]
if __name__=="__main__":
    service=load_answer_service(ROOT)
    cases=[
        ("supported_factory","How do application factories help testing?","answered"),
        ("supported_blueprint","How do I register a blueprint on a Flask application?","answered"),
        ("unsupported_private","What is the actual production database password configured for DocLens?","insufficient_evidence"),
    ]
    report={"scope":"Live integration smoke cases; exposed examples, not an independent benchmark. Citation identity and response status do not prove factual support.",
            "config_sha256":hashlib.sha256((ROOT/"docs/models/generation-local.json").read_bytes()).hexdigest(),"cases":[]}
    for case_id,question,expected in cases:
        started=perf_counter()
        try:
            response=service.ask(question)
            result={"id":case_id,"question":question,"expected_status":expected,"response":response,
                    "status_matches_expectation":response["status"]==expected,
                    "context":service.last_context_summary,"runtime_metrics":service.last_generation_metrics}
        except GenerationError as error:
            result={"id":case_id,"question":question,"expected_status":expected,"status_matches_expectation":False,
                    "error":{"code":error.code,"message":str(error)}}
            if error.code=="insufficient_memory":
                report["cases"].append(result)
                break
        result["wall_seconds"]=round(perf_counter()-started,3)
        report["cases"].append(result)
        print(case_id, result.get("response",{}).get("status",result.get("error")),flush=True)
    output=ROOT/"evaluation/results/local-generation-smoke.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Saved {output}")
    raise SystemExit(0 if len(report["cases"])==len(cases) and all(c["status_matches_expectation"] for c in report["cases"]) else 1)
