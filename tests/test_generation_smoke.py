import pytest
from doclens.rag.generation.errors import ResourceNotReady, InvalidModelOutput
from doclens.rag.generation.smoke import run_smoke_cases

CASES = [("a", "question a", "answered"), ("b", "question b", "insufficient_evidence")]


class Service:
    last_context_summary = {}
    last_generation_metrics = {}
    def __init__(self, outputs): self.outputs = iter(outputs)
    def ask(self, question):
        result = next(self.outputs)
        if isinstance(result, Exception): raise result
        return {"status": result}


def test_memory_block_printed_before_report_and_stops_checks(capsys):
    report = run_smoke_cases(Service([ResourceNotReady("Free RAM first")]), CASES)
    output = capsys.readouterr().out
    assert "blocked [insufficient_memory]" in output
    assert "Smoke BLOCKED" in output
    assert report["summary"] == {"status":"blocked", "total_cases":2, "attempted_cases":1,
        "responses_received":0, "passed_cases":0, "failed_cases":0, "blocked_cases":1, "skipped_cases":1}
    assert "wall_seconds" in report["cases"][0]


def test_success_reports_only_actual_responses(capsys):
    report = run_smoke_cases(Service(["answered", "insufficient_evidence"]), CASES)
    assert report["summary"]["status"] == "passed"
    assert report["summary"]["responses_received"] == 2
    assert "Smoke PASSED" in capsys.readouterr().out


def test_invalid_output_is_failed_not_resource_blocked():
    report = run_smoke_cases(Service([InvalidModelOutput("invalid"), "insufficient_evidence"]), CASES)
    assert report["summary"]["status"] == "failed"
    assert report["summary"]["failed_cases"] == 1
    assert report["summary"]["skipped_cases"] == 0


def test_unexpected_response_status_fails_check():
    report = run_smoke_cases(Service(["insufficient_evidence", "insufficient_evidence"]), CASES)
    assert report["summary"]["status"] == "failed"
    assert report["summary"]["passed_cases"] == 1
