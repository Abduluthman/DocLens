import json
import pytest
from doclens.rag.generation.contracts import AnswerContractError, model_response_schema, parse_model_answer


def test_answered_and_request_local_references():
    answer = parse_model_answer(json.dumps({"status": "answered", "answer": " A sourced answer. ", "citation_ids": ["S1"]}), ["S1"])
    assert answer.answer == "A sourced answer."
    assert answer.citation_ids == ("S1",)


def test_insufficient_evidence_is_explicit_and_allows_empty_context():
    answer = parse_model_answer('{"status":"insufficient_evidence","answer":null,"citation_ids":[]}', [])
    assert answer.status == "insufficient_evidence"
    assert answer.answer is None


@pytest.mark.parametrize("payload", [
    {"status":"answered","answer":"text"},
    {"status":"answered","answer":"text","citation_ids":["S2"]},
    {"status":"answered","answer":"text","citation_ids":[]},
    {"status":"answered","answer":" ","citation_ids":["S1"]},
    {"status":"answered","answer":False,"citation_ids":["S1"]},
    {"status":"answered","answer":"text","citation_ids":["S1","S1"]},
    {"status":"answered","answer":"text","citation_ids":[1]},
    {"status":"answered","answer":"text","citation_ids":["S1"],"source_url":"invented"},
    {"status":"insufficient_evidence","answer":"guess","citation_ids":[]},
    {"status":"insufficient_evidence","answer":None,"citation_ids":["S1"]},
    {"status":"error","answer":None,"citation_ids":[]},
])
def test_invalid_or_contradictory_outputs_rejected(payload):
    with pytest.raises(AnswerContractError):
        parse_model_answer(json.dumps(payload), ["S1"])


@pytest.mark.parametrize("raw", ['{"status":', '```json {} ```', '{"status":"answered","status":"insufficient_evidence","answer":null,"citation_ids":[]}', '[]'])
def test_bad_json_or_duplicate_keys_rejected(raw):
    with pytest.raises(AnswerContractError):
        parse_model_answer(raw, ["S1"])


def test_request_specific_schema_and_no_model_without_evidence():
    first = model_response_schema(["S1"])
    second = model_response_schema(["S2"])
    assert first["properties"]["citation_ids"]["items"]["enum"] == ["S1"]
    assert second["properties"]["citation_ids"]["items"]["enum"] == ["S2"]
    with pytest.raises(AnswerContractError):
        model_response_schema([])


def test_overlong_answer_and_response_rejected():
    with pytest.raises(AnswerContractError):
        parse_model_answer(json.dumps({"status":"answered","answer":"a"*1601,"citation_ids":["S1"]}), ["S1"])
    with pytest.raises(AnswerContractError):
        parse_model_answer("a"*16385, ["S1"])
