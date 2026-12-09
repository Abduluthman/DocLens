"""Evaluation control checks; never request inference."""
from pathlib import Path
import runpy
from types import SimpleNamespace

import pytest


@pytest.fixture
def runner():
    return runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/evaluate_live_answers.py"))


@pytest.mark.parametrize("rows,skipped,expected", [
    ([{"outcome": "response_received", "status_matches_expectation": True}], 0, 0),
    ([{"outcome": "response_received", "status_matches_expectation": False}], 0, 2),
    ([{"outcome": "blocked"}], 0, 1),
    ([], 1, 1),
])
def test_collection_exit_separates_status_mismatch_from_operational_failure(runner, rows, skipped, expected):
    assert runner["collection_exit_code"]({"cases": rows, "skipped_cases": skipped}) == expected


def test_release_wait_requires_memory_and_no_loaded_model(runner, monkeypatch):
    fn = runner["wait_for_release"]
    scope = fn.__globals__
    memory = iter([4.5, 3.5, 4.2])
    loaded = iter([[{"name": "model"}], [], []])
    paths = []
    sleeps = []
    monkeypatch.setitem(scope, "available_memory_gib", lambda: next(memory))
    monkeypatch.setitem(scope, "sleep", lambda seconds: sleeps.append(seconds))
    def request(path):
        paths.append(path)
        return {"models": next(loaded)}
    client = SimpleNamespace(transport=SimpleNamespace(request=request))
    available, observations = fn(client, 4)
    assert available == 4.2
    assert len(observations) == 3
    assert paths == ["/api/ps"] * 3
    assert sleeps == [.5, .5]


def test_release_wait_times_out_without_inference_or_lowering_target(runner, monkeypatch):
    fn = runner["wait_for_release"]
    monkeypatch.setitem(fn.__globals__, "available_memory_gib", lambda: 2.5)
    paths = []
    def request(path):
        paths.append(path)
        return {"models": []}
    available, observations = fn(SimpleNamespace(transport=SimpleNamespace(request=request)), 4, seconds=0)
    assert available < 4
    assert len(observations) == 1
    assert paths == ["/api/ps"]


def test_resumed_status_failure_cannot_be_hidden_by_later_success(runner):
    assert runner["collection_exit_code"]({"cases": [], "skipped_cases": 0,
                                         "previous_status_mismatch_case_ids": ["prior"]}) == 2
