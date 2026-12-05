"""Report integration smoke outcomes without confusing blocked checks with success."""
from time import perf_counter
from .errors import GenerationError

SMOKE_CASES = (
    ("supported_factory", "How do application factories help testing?", "answered"),
    ("supported_blueprint", "How do I register a blueprint on a Flask application?", "answered"),
    ("unsupported_private", "What is the actual production database password configured for DocLens?", "insufficient_evidence"),
)


def run_smoke_cases(service, cases=SMOKE_CASES):
    results = []
    for case_id, question, expected in cases:
        started = perf_counter()
        result = {"id": case_id, "question": question, "expected_status": expected}
        try:
            response = service.ask(question)
            matched = response["status"] == expected
            result.update(response=response, status_matches_expectation=matched,
                          outcome="passed" if matched else "failed",
                          context=dict(service.last_context_summary),
                          runtime_metrics=dict(service.last_generation_metrics))
            print(f"{case_id}: {result['outcome']} ({response['status']})", flush=True)
        except GenerationError as error:
            blocked = error.code in ("insufficient_memory", "runtime_unavailable")
            result.update(status_matches_expectation=False, outcome="blocked" if blocked else "failed",
                          error={"code": error.code, "message": str(error)})
            print(f"{case_id}: {result['outcome']} [{error.code}] {error}", flush=True)
        result["wall_seconds"] = round(perf_counter() - started, 3)
        results.append(result)
        if result["outcome"] == "blocked":
            break
    blocked = any(r["outcome"] == "blocked" for r in results)
    passed = sum(r["outcome"] == "passed" for r in results)
    status = "blocked" if blocked else ("passed" if passed == len(cases) else "failed")
    summary = {"status": status, "total_cases": len(cases), "attempted_cases": len(results),
               "responses_received": sum("response" in r for r in results), "passed_cases": passed,
               "failed_cases": sum(r["outcome"] == "failed" for r in results),
               "blocked_cases": sum(r["outcome"] == "blocked" for r in results),
               "skipped_cases": len(cases) - len(results)}
    print(f"Smoke {status.upper()}: {passed}/{len(cases)} status checks passed; "
          f"{summary['responses_received']} service response(s), {summary['skipped_cases']} case(s) not attempted.", flush=True)
    return {"cases": results, "summary": summary}
